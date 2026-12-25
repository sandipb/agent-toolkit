#!/usr/bin/env python3
"""Validate shared package identity and invocation metadata."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from sync_plugin_skills import MARKETS


REPO = Path(__file__).resolve().parents[1]
CODEX_WRITING_ROOT = REPO / "plugins/codex/writing"
CLAUDE_WRITING_ROOT = REPO / "plugins/claude/writing"


def frontmatter(path: Path) -> dict:
    text = path.read_text()
    return yaml.safe_load(text.split("\n---\n", 1)[0][4:])


config = json.loads((REPO / "plugins.json").read_text())
for host, catalog in MARKETS.items():
    market = json.loads((REPO / catalog).read_text())
    entries = market["plugins"]
    if sorted(entry["name"] for entry in entries) != sorted(config["plugins"]):
        raise SystemExit(f"{host} marketplace does not list each plugin exactly once")
    for entry in entries:
        name = entry["name"]
        source = entry["source"]["path"] if host == "codex" else entry["source"]
        if source != f"./plugins/{host}/{name}":
            raise SystemExit(f"incorrect {host} marketplace path for {name}")
        package = REPO / source
        manifest = json.loads((package / f".{host}-plugin/plugin.json").read_text())
        if manifest["name"] != name or manifest["version"] != config["version"]:
            raise SystemExit(f"incorrect {host} manifest identity for {name}")
        group = config["plugins"][name]
        if manifest["description"] != group["description"] or manifest["license"] != "Apache-2.0":
            raise SystemExit(f"incorrect {host} metadata for {name}")
        installed = [frontmatter(path)["name"] for path in package.glob("skills/*/SKILL.md")]
        if sorted(installed) != sorted(group["skills"]):
            raise SystemExit(f"incorrect {host} skills for {name}: {installed}")

writing_skills = ("technical-writing", "technical-docs", "tech-blog")
for skill in writing_skills:
    skill_roots = (
        REPO / "skills" / skill,
        CODEX_WRITING_ROOT / "skills" / skill,
        CLAUDE_WRITING_ROOT / "skills" / skill,
    )
    metadata = [frontmatter(root / "SKILL.md") for root in skill_roots]
    if any("disable-model-invocation" in item for item in metadata):
        raise SystemExit(f"{skill} must allow model invocation")
    if any(not (root / "README.md").is_file() for root in skill_roots):
        raise SystemExit(f"{skill} must include user-facing README.md")

    openai = yaml.safe_load((skill_roots[1] / "agents/openai.yaml").read_text())
    if "allow_implicit_invocation" in openai.get("policy", {}):
        raise SystemExit(f"{skill} must use Codex's default invocation policy")

for root in (REPO / "skills", CODEX_WRITING_ROOT / "skills", CLAUDE_WRITING_ROOT / "skills"):
    if (root / "edit-technical-docs").exists():
        raise SystemExit("edit-technical-docs must be removed")
