"""Exercise the packaging CLI without changing the checkout."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.script = self.repo / "scripts/sync_plugin_skills.py"
        self.script.parent.mkdir()
        shutil.copy(ROOT / "scripts" / self.script.name, self.script)
        shutil.copy(ROOT / "plugins.json", self.repo)
        shutil.copytree(ROOT / "skills", self.repo / "skills")

    def package(self, action, *, error=None):
        result = subprocess.run(
            [sys.executable, str(self.script), action], capture_output=True, text=True
        )
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)

    def test_marketplace_identity(self):
        self.package("write")
        codex = json.loads((self.repo / ".agents/plugins/marketplace.json").read_text())
        claude = json.loads((self.repo / ".claude-plugin/marketplace.json").read_text())
        for market in (codex, claude):
            self.assertEqual(market["name"], "sandipb-agent-toolkit")
        self.assertEqual(codex["interface"]["displayName"], "Sandip's Agent Toolkit")

    def test_install_boundaries(self):
        self.package("write")
        self.package("check")
        for host in ("codex", "claude"):
            root = self.repo / "plugins" / host
            for name in ("writing", "grafana-loki", "incident-investigation", "fireworks-billing"):
                expected = {"tech-blog", "technical-docs", "technical-writing"} if name == "writing" else {name}
                skills = root / name / "skills"
                self.assertEqual({p.name for p in skills.iterdir()}, expected)
                manifest = root / name / f".{host}-plugin/plugin.json"
                self.assertEqual(json.loads(manifest.read_text())["name"], name)
        prompt = self.repo / "plugins/codex/writing/skills/technical-docs/agents/openai.yaml"
        self.assertIn("$writing:technical-docs", prompt.read_text())

    def test_drift_outside_first_plugin(self):
        self.package("write")
        packages = self.repo / "plugins"
        (packages / "claude/grafana-loki/skills/grafana-loki/SKILL.md").unlink()
        (packages / "codex/fireworks-billing/.codex-plugin/plugin.json").write_text("{}")
        self.package("check", error="missing:")
        self.package("write")
        (packages / "codex/fireworks-billing/skills/fireworks-billing/SKILL.md").write_text("stale")
        self.package("check", error="content differs:")
        self.package("write")
        market = self.repo / ".agents/plugins/marketplace.json"
        data = json.loads(market.read_text())
        data["plugins"][-1]["source"]["path"] = "./plugins/codex/writing"
        market.write_text(json.dumps(data))
        self.package("check", error="marketplace.json")

    def test_missing_changelog(self):
        (self.repo / "skills/grafana-loki/CHANGELOG.md").unlink()
        self.package("write", error="CHANGELOG.md")

    def test_unmanaged_files_survive_regeneration(self):
        self.package("write")
        notes = self.repo / "plugins/claude/notes.txt"
        notes.write_text("draft")
        self.package("write", error="notes.txt")
        self.assertEqual(notes.read_text(), "draft")

    def test_unassigned_skill(self):
        new = self.repo / "skills/new-skill"
        new.mkdir()
        (new / "SKILL.md").touch()
        (new / "CHANGELOG.md").touch()
        self.package("write", error="new-skill")
