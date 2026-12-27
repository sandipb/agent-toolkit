#!/usr/bin/env python3
"""Check shared plugin directories against both catalogs and host manifests."""

import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import yaml


ROOT = Path(__file__).resolve().parents[1]
CODEX = Path.home() / ".codex/skills/.system"
CATALOGS = {
    "codex": ROOT / ".agents/plugins/marketplace.json",
    "claude": ROOT / ".claude-plugin/marketplace.json",
}


def require(condition: object, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def run_validator(script: str, directory: Path) -> None:
    validator = CODEX / script
    if validator.is_file():
        subprocess.run([sys.executable, str(validator), str(directory)], check=True)


def validate_skill(skill: Path, plugin_name: str) -> None:
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill.name), f"Invalid skill name: {skill.name}")
    path = skill / "SKILL.md"
    require(path.is_file(), f"Missing {path}")
    text = path.read_text()
    header, marker, body = text[4:].partition("\n---\n")
    require(text.startswith("---\n") and marker, f"Invalid frontmatter: {path}")
    data = yaml.safe_load(header)
    require(isinstance(data, dict) and data.get("name") == skill.name and data.get("description"),
            f"Expected name {skill.name} and a description in {path}")
    if plugin_name == "writing":
        require((skill / "README.md").is_file(), f"Missing README.md in {skill}")
        require("disable-model-invocation" not in data and data.get("user-invocable", True),
                f"Keep model and explicit invocation enabled for {skill}")
        metadata = yaml.safe_load((skill / "agents/openai.yaml").read_text())
        require("default_prompt" not in metadata.get("interface", {}), f"Remove standalone-only prompt from {skill}")
        require("allow_implicit_invocation" not in metadata.get("policy", {}),
                f"Keep the default Codex invocation policy for {skill}")
    disabled = data.get("disable-model-invocation", False)
    require(isinstance(disabled, bool), f"Expected boolean disable-model-invocation in {path}")
    if skill.name == "session-review":
        require(disabled, f"Keep {skill.name} explicit-only in Claude Code")
    if disabled:
        metadata = yaml.safe_load((skill / "agents/openai.yaml").read_text())
        require(metadata.get("policy", {}).get("allow_implicit_invocation") is False,
                f"Disable implicit invocation in agents/openai.yaml for {skill.name}")

    validator = "skill-creator/scripts/quick_validate.py"
    if "disable-model-invocation" in data and (CODEX / validator).is_file():
        # OpenAI's quick validator rejects Claude's invocation flag. Validate the remaining fields and body.
        del data["disable-model-invocation"]
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "SKILL.md").write_text(f"---\n{yaml.safe_dump(data)}---\n{body}")
            run_validator(validator, Path(tmp))
    else:
        run_validator(validator, skill)


def main() -> None:
    plugins = {p.name: p for p in (ROOT / "plugins").iterdir() if p.is_dir()}
    require(plugins, "No plugin directories found")
    versions = set()
    identities = {}
    for host, catalog in CATALOGS.items():
        market = json.loads(catalog.read_text())
        require(market["name"] == "sandipb-agent-toolkit", f"Wrong marketplace name: {catalog}")
        entries = market["plugins"]
        require(sorted(e["name"] for e in entries) == sorted(plugins),
                f"List every plugin exactly once in {catalog}")
        for entry in entries:
            name = entry["name"]
            source = entry["source"]
            if host == "codex":
                require(source["source"] == "local", f"Expected a local Codex source for {name}")
                source = source["path"]
            require(source == f"./plugins/{name}", f"Incorrect {host} source for {name}")
            path = plugins[name] / f".{host}-plugin/plugin.json"
            require(path.is_file(), f"Missing {path}")
            manifest = json.loads(path.read_text())
            require(manifest["name"] == name, f"Incorrect name in {path}")
            identity = (manifest["author"], manifest["description"], manifest["license"])
            require(identities.setdefault(name, identity) == identity, f"Host metadata disagrees for {name}")
            version = manifest["version"]
            require(re.fullmatch(r"\d+\.\d+\.\d+", version), f"Invalid version in {path}")
            versions.add(version)
            if "version" in entry:
                require(entry["version"] == version, f"Stale version for {name} in {catalog}")
            if host == "codex":
                require(manifest["skills"] == "./skills/", f"Wrong skills path in {path}")
                require(manifest["interface"].get("defaultPrompt"), f"Missing defaultPrompt in {path}")
                run_validator("plugin-creator/scripts/validate_plugin.py", plugins[name])
    require(len(versions) == 1, f"Plugin versions disagree: {sorted(versions)}")

    names = set()
    for plugin in plugins.values():
        require(not plugin.is_symlink() and not any(p.is_symlink() for p in plugin.rglob("*")),
                f"Plugin must be self-contained without symlinks: {plugin}")
        skills = [p for p in (plugin / "skills").iterdir() if p.is_dir()]
        require(skills, f"No skills in {plugin}")
        for skill in skills:
            require(skill.name not in names, f"Ambiguous standalone skill name: {skill.name}")
            names.add(skill.name)
            validate_skill(skill, plugin.name)


if __name__ == "__main__":
    main()
