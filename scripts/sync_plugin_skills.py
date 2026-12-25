#!/usr/bin/env python3
"""Generate or verify host-specific plugin skill trees from canonical skills."""

from __future__ import annotations

import argparse
import filecmp
import json
import re
import shutil
import stat
import sys
import tempfile
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "skills"
MARKETS = {
    "codex": Path(".agents/plugins/marketplace.json"),
    "claude": Path(".claude-plugin/marketplace.json"),
}
CLAUDE_MANUAL_ONLY_SKILLS: frozenset[str] = frozenset()
CLAUDE_MANUAL_FIELD = "disable-model-invocation: true"
FORBIDDEN_NAMES = {"__pycache__", ".DS_Store", ".pytest_cache", ".ruff_cache"}


def fail(message: str) -> None:
    raise SystemExit(message)


def validate_source() -> list[Path]:
    if SOURCE.is_symlink() or not SOURCE.is_dir():
        fail(f"canonical source must be a real directory: {SOURCE}")
    skills = sorted(path for path in SOURCE.iterdir() if path.is_dir())
    if not skills:
        fail("no canonical skills found")
    for skill in skills:
        for required in ("SKILL.md", "CHANGELOG.md"):
            if not (skill / required).is_file():
                fail(f"missing canonical file: {skill / required}")
    for path in SOURCE.rglob("*"):
        if path.is_symlink():
            fail(f"skill packages cannot contain symlinks: {path}")
        if path.name in FORBIDDEN_NAMES or path.suffix in {".pyc", ".pyo"}:
            fail(f"canonical skills contain a generated artifact: {path}")
    return skills


def add_claude_manual_field(path: Path) -> None:
    text = path.read_text()
    if not text.startswith("---\n"):
        fail(f"missing YAML frontmatter: {path}")
    closing = text.find("\n---\n", 4)
    if closing == -1:
        fail(f"unterminated YAML frontmatter: {path}")
    frontmatter = text[4:closing]
    if "disable-model-invocation:" in frontmatter:
        fail(f"canonical frontmatter must remain host-neutral: {path}")
    path.write_text(
        text[:closing] + f"\n{CLAUDE_MANUAL_FIELD}" + text[closing:]
    )


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def generate(root: Path, host: str, config: dict) -> None:
    entries = []
    market = {"name": "sandipb-agent-toolkit", "plugins": entries}
    if host == "codex":
        market["interface"] = {"displayName": "Sandip's Agent Toolkit"}
    else:
        market["owner"] = {"name": "sandipb"}
        market["description"] = "Sandip's Agent Toolkit: writing, log queries, billing and incident investigation."

    for name, group in config["plugins"].items():
        relative = f"./plugins/{host}/{name}"
        package = root / relative
        description = group["description"]
        manifest = {
            "name": name,
            "version": config["version"],
            "description": description,
            "author": {"name": "sandipb"},
            "license": "Apache-2.0",
        }
        if host == "codex":
            entries.append({
                "name": name,
                "source": {"source": "local", "path": relative},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Productivity",
            })
            manifest["skills"] = "./skills/"
            manifest["interface"] = {
                "displayName": group["displayName"],
                "shortDescription": description,
                "longDescription": description,
                "developerName": "sandipb",
                "category": "Productivity",
                "capabilities": ["Write", "Other"],
                "defaultPrompt": group["defaultPrompt"],
            }
        else:
            entries.append({"name": name, "source": relative, "description": description})

        write_json(package / f".{host}-plugin/plugin.json", manifest)
        for skill in group["skills"]:
            destination = package / "skills" / skill
            shutil.copytree(SOURCE / skill, destination)
            metadata = destination / "agents/openai.yaml"
            if host == "codex" and metadata.is_file():
                prompt = metadata.read_text().replace(f"${skill} ", f"${name}:{skill} ")
                metadata.write_text(prompt)
            if host == "claude" and skill in CLAUDE_MANUAL_ONLY_SKILLS:
                add_claude_manual_field(destination / "SKILL.md")

    write_json(root / MARKETS[host], market)


def compare(expected: Path, actual: Path) -> list[str]:
    differences: list[str] = []
    if not actual.is_dir() or actual.is_symlink():
        return [f"missing or invalid generated directory: {actual}"]
    comparison = filecmp.dircmp(expected, actual, ignore=[])
    for name in comparison.common:
        if (actual / name).is_symlink():
            differences.append(f"unexpected symlink: {actual / name}")
    for name in comparison.left_only:
        differences.append(f"missing: {actual / name}")
    for name in comparison.right_only:
        differences.append(f"extra: {actual / name}")
    for name in comparison.funny_files:
        differences.append(f"type mismatch: {actual / name}")
    for name in comparison.common_funny:
        differences.append(f"type mismatch: {actual / name}")
    for name in comparison.common_files:
        expected_file = expected / name
        actual_file = actual / name
        if actual_file.is_symlink():
            continue
        if expected_file.read_bytes() != actual_file.read_bytes():
            differences.append(f"content differs: {actual_file}")
        expected_mode = stat.S_IMODE(expected_file.stat().st_mode)
        actual_mode = stat.S_IMODE(actual_file.stat().st_mode)
        if expected_mode != actual_mode:
            differences.append(f"mode differs: {actual_file}")
    for name in comparison.common_dirs:
        differences.extend(compare(expected / name, actual / name))
    return differences


def validate_groups(config: dict, available: set[str]) -> None:
    assigned = set()
    for name, group in config["plugins"].items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            fail(f"invalid plugin name: {name}")
        skills = group["skills"]
        if not isinstance(skills, list) or not skills or len(skills) != len(set(skills)):
            fail(f"{name} requires a nonempty list of distinct skills")
        assigned.update(skills)
    unknown = (assigned | CLAUDE_MANUAL_ONLY_SKILLS) - available
    if unknown:
        fail(f"unknown skills: {sorted(unknown)}")
    if available - assigned:
        fail(f"unassigned skills: {sorted(available - assigned)}")


def check_output_paths(host: str, names: set[str]) -> None:
    target = REPO / "plugins" / host
    catalog = REPO / MARKETS[host]
    if target.resolve() != target or catalog.resolve() != catalog:
        fail(f"unexpected symlink in {host} output path")
    if target.exists():
        for package in target.iterdir():
            if package.is_symlink() or not package.is_dir():
                fail(f"refusing to replace unrecognized output: {package}")
            metadata = package / f".{host}-plugin"
            if package.name not in names and not (metadata / "plugin.json").is_file():
                fail(f"refusing to replace unrecognized package: {package}")
            for child in package.iterdir():
                if child not in (metadata, package / "skills") or child.is_symlink():
                    fail(f"refusing to replace unrecognized output: {child}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("write", "check"))
    args = parser.parse_args()
    config = json.loads((REPO / "plugins.json").read_text())
    validate_groups(config, {skill.name for skill in validate_source()})

    with tempfile.TemporaryDirectory(prefix="skill-packages-") as temp:
        temp_root = Path(temp)
        differences: list[str] = []
        for host in MARKETS:
            check_output_paths(host, set(config["plugins"]))
            generate(temp_root, host, config)
        for host, market in MARKETS.items():
            target = REPO / "plugins" / host
            generated = temp_root / "plugins" / host
            catalog = REPO / market
            if args.mode == "write":
                target.mkdir(parents=True, exist_ok=True)
                for package in target.iterdir():
                    shutil.rmtree(package)
                shutil.copytree(generated, target, dirs_exist_ok=True)
                catalog.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(temp_root / market, catalog)
            else:
                differences.extend(compare(generated, target))
                if not catalog.is_file() or catalog.read_bytes() != (temp_root / market).read_bytes():
                    differences.append(f"missing or stale: {catalog}")
        if differences:
            print("Generated packages are out of sync:", file=sys.stderr)
            print("\n".join(f"- {item}" for item in differences), file=sys.stderr)
            fail("Run: task package")


if __name__ == "__main__":
    main()
