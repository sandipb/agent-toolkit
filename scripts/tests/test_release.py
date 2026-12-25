"""Exercise the public release tasks against a local bare origin."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
VERSION = "1.2.3"
TAG = "v" + VERSION
NOTES = Path(f"docs/releases/{TAG}.md")
ORIGIN = "git@github.com:sandipb/agent-toolkit.git"

# Route GitHub SSH transport to the real bare fixture. No network or SSH agent.
TRANSPORT = """#!/bin/sh
set -eu
case "$2" in
  "git-upload-pack 'sandipb/agent-toolkit.git'") exec git-upload-pack "$FAKE_STATE/origin.git" ;;
  "git-receive-pack 'sandipb/agent-toolkit.git'") exec git-receive-pack "$FAKE_STATE/origin.git" ;;
  *) exit 1 ;;
esac
"""

# Git invokes these signing and verification operations through its OpenPGP driver.
GPG = r"""#!/usr/bin/env python3
import os, sys
from pathlib import Path

state = Path(os.environ["FAKE_STATE"])
if "--verify" in sys.argv:
    sys.stdin.read()
    print("[GNUPG:] NEWSIG")
    if (state / "created").exists() and os.getenv("FAIL") == "signature":
        sys.exit(1)
    print("[GNUPG:] GOODSIG ABCDEF Fixture")
    print("[GNUPG:] VALIDSIG " + "A"*40 + " 2026-01-01 0 0 4 0 1 10 00 " + "A"*40)
elif "--detach-sign" in sys.argv:
    sys.stdin.read()
    if os.getenv("FAIL") == "probe":
        sys.exit(1)
else:
    if not os.getenv("FIXTURE_TAG"):
        assert "--pinentry-mode" in sys.argv and "error" in sys.argv
    sys.stdin.read()
    print("-----BEGIN PGP SIGNATURE-----\nfixture\n-----END PGP SIGNATURE-----")
    print("[GNUPG:] SIG_CREATED D 1 10 00 0 " + "A"*40, file=sys.stderr)
"""

GH = r"""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path

state = Path(os.environ["FAKE_STATE"])
failure = os.getenv("FAIL")
args = sys.argv[1:]
created = state / "created"
if args[:2] == ["auth", "status"]:
    sys.exit(int(failure == "auth"))
elif args[0] == "api" and any("/git/tags/" in arg for arg in args):
    print("false" if failure == "unverified" else "true")
elif args[0] == "api" and "repos/sandipb/agent-toolkit/releases" in args:
    if created.exists() or failure == "existing":
        print(os.environ["EXPECTED_TAG"])
elif args[:2] == ["release", "create"]:
    assert "--verify-tag" in args and "--notes-file" in args
    assert args[args.index("--notes-file")+1] == "-"
    assert not created.exists()
    if failure == "create":
        sys.exit(1)
    created.write_text(json.dumps({"args": args, "notes": sys.stdin.read()}))
elif args[:2] == ["release", "view"]:
    release = json.loads(created.read_text())
    print(json.dumps({"tagName": os.environ["EXPECTED_TAG"], "name": os.environ["EXPECTED_TAG"], "body": release["notes"],
                      "isDraft": failure == "draft", "isPrerelease": failure == "prerelease",
                      "targetCommitish": "bad" if failure == "target" else os.environ["EXPECTED"],
                      "url": "https://example.com/release"}))
else:
    sys.exit("Unexpected gh call: " + repr(args))
"""


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.remote = self.base / "origin.git"
        self.created = self.base / "created"
        self.env = {key: value for key, value in os.environ.items()
                    if key in {"PATH", "TMPDIR", "LANG", "LC_ALL"}}
        self.env.update(HOME=str(self.base), FAKE_STATE=str(self.base), EXPECTED_TAG=TAG,
                        GIT_SSH=str(self.base / "transport"), GIT_SSH_VARIANT="simple",
                        PATH=f"{self.base}{os.pathsep}{os.environ['PATH']}",
                        GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
        for name, script in (("gh", GH), ("gpg", GPG), ("transport", TRANSPORT)):
            path = self.base / name
            path.write_text(script)
            path.chmod(0o755)

        self.git("init", "-b", "main")
        self.git("init", "--bare", "-b", "main", str(self.remote))
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.com")
        self.git("config", "user.signingkey", "A"*40)
        self.git("remote", "add", "origin", ORIGIN)
        (self.repo / "scripts").mkdir()
        for file in ("release.py", "sync_plugin_skills.py"):
            shutil.copy(ROOT / "scripts" / file, self.repo / "scripts")
        # Run the real package check but don't recurse into this suite.
        tasks = (ROOT / "Taskfile.yml").read_text().replace(
            "  validate:\n", "  validate:\n    deps: [package:check]\n"
            "    cmds: ['test ! -e fail-validation']\n  full-validation:\n"
        )
        (self.repo / "Taskfile.yml").write_text(tasks)
        skill = self.repo / "skills/example"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: example\ndescription: Test\n---\n")
        (skill / "CHANGELOG.md").write_text("# Test\n")
        group = dict(skills=["example"], displayName="Example", description="Demo", defaultPrompt="Demo")
        config = dict(version=VERSION, plugins={"demo": group})
        (self.repo / "plugins.json").write_text(json.dumps(config))
        (self.repo / NOTES).parent.mkdir(parents=True)
        (self.repo / NOTES).write_text("# Example\n\nRelease notes.\n")
        self.command("task", "package")
        self.sync()

    def command(self, *args, check=True, **env):
        result = subprocess.run(args, cwd=self.repo, env=self.env | env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if check:
            self.assertEqual(result.returncode, 0, result.stdout)
        return result

    def git(self, *args):
        return self.command("git", *args).stdout.strip()

    def sync(self):
        self.git("add", ".")
        self.git("commit", "-m", "fixture")
        self.git("push", "origin", "main")
        self.env["EXPECTED"] = self.git("rev-parse", "HEAD")

    def task(self, *args, publish=False, error=None, failure=""):
        result = self.command("task", "release" if publish else "release:check", f"VERSION={VERSION}",
                              *args, check=False, FAIL=failure)
        if error is None:
            self.assertEqual(result.returncode, 0, result.stdout)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn(error, result.stdout)
        return result.stdout

    def publish(self, *args, **kwargs):
        return self.task(f"CONFIRM={TAG}", f"COMMIT={self.env['EXPECTED']}", *args, publish=True, **kwargs)

    def test_check_is_read_only(self):
        (self.repo / "draft.md").touch()
        self.assertIn("draft.md", self.task())
        self.assertEqual(self.git("status", "--porcelain"), "?? draft.md")
        self.assertFalse(self.git("tag"))
        self.assertFalse(self.git("ls-remote", "--tags", "origin"))
        self.assertFalse(self.created.exists())

    def test_guards(self):
        self.task("CONFIRM=wrong", publish=True, error="CONFIRM")
        self.task(publish=True, error="CONFIRM")
        self.task("TAG_CHECK=1", f"CONFIRM={TAG}", publish=True, error="TAG_CHECK")
        self.task("VERSION=v1.2.3", error="VERSION")
        self.task("VERSION=1.2.4", error="plugins.json")
        self.task(error="auth", failure="auth")
        self.task(error="GPG", failure="probe")
        self.task(error="release already exists", failure="existing")
        self.assertFalse(self.git("tag"))

    def test_exported_confirmation_does_not_authorize_publication(self):
        for variable in ("CONFIRM", "RELEASE_CONFIRM"):
            with self.subTest(variable=variable):
                self.env[variable] = TAG
                self.task(publish=True, error="CONFIRM")
                self.assertFalse(self.git("tag"))
                del self.env[variable]

    def test_no_publication_from_actions(self):
        self.env["GITHUB_ACTIONS"] = "true"
        self.publish(error="GitHub Actions")
        self.assertFalse(self.git("tag"))

    def test_approved_commit_is_required(self):
        self.task(f"CONFIRM={TAG}", publish=True, error="COMMIT")
        approved = self.env["EXPECTED"]
        (self.repo / NOTES).write_text("new release notes")
        self.sync()
        self.task(f"CONFIRM={TAG}", f"COMMIT={approved}", publish=True, error="COMMIT")
        self.assertFalse(self.git("tag"))

    def test_rewritten_remote(self):
        self.git("config", f"url.{self.remote.as_uri()}.insteadOf", ORIGIN)
        self.publish(error="origin")
        self.assertFalse(self.git("tag"))

    def test_wrong_remote(self):
        self.git("remote", "set-url", "origin", str(self.remote))
        self.publish(error="origin must be")
        self.assertFalse(self.git("tag"))

    def test_branch_and_changes(self):
        self.git("switch", "-c", "topic")
        self.task(error="main")
        self.git("switch", "main")
        (self.repo / NOTES).write_text("not committed")
        self.task(error="tracked changes")
        self.git("commit", "-am", "new notes")
        self.task(error="origin")

    def test_missing_committed_notes(self):
        self.git("rm", str(NOTES))
        self.sync()
        (self.repo / NOTES).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / NOTES).write_text("untracked")
        self.task(error="notes")

    def test_validation_failure(self):
        (self.repo / "fail-validation").touch()
        self.sync()
        self.publish(error="validation")
        self.assertFalse(self.git("tag"))

    def test_missing_or_stale_content(self):
        for name in (".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json",
                     "plugins/codex/demo/skills/example/SKILL.md"):
            with self.subTest(name=name):
                path = self.repo / name
                original = path.read_bytes()
                path.write_text("stale")
                self.sync()
                self.task(error=name)
                path.write_bytes(original)
                self.sync()
        self.git("rm", "plugins/claude/demo/skills/example/SKILL.md")
        self.sync()
        self.task(error="missing:")

    def test_unassigned_skill(self):
        shutil.copytree(self.repo / "skills/example", self.repo / "skills/extra")
        self.sync()
        self.task(error="unassigned skills")

    def test_stale_package(self):
        manifest = self.repo / "plugins/claude/demo/.claude-plugin/plugin.json"
        manifest.write_text(manifest.read_text().replace(VERSION, "0.0.1"))
        self.sync()
        self.task(error="plugin.json")

    def test_existing_tags(self):
        self.git("tag", TAG)
        self.task(error="tag already exists")
        self.git("push", "origin", TAG)
        self.git("tag", "-d", TAG)
        self.task(error="tag already exists")
        self.publish("RECOVER=1", error="tag")

    def test_publish_only_signed_tag_and_exact_notes(self):
        self.git("tag", "-a", "unrelated", "-m", "other")
        self.git("config", "push.followTags", "true")
        self.publish()
        self.assertEqual(self.git("cat-file", "-t", TAG), "tag")
        self.assertIn("BEGIN PGP SIGNATURE", self.git("cat-file", "-p", TAG))
        self.assertEqual(self.git("ls-remote", "--tags", "--refs", "origin"),
                         self.git("rev-parse", TAG) + "\trefs/tags/" + TAG)
        release = json.loads(self.created.read_text())
        self.assertEqual(release["notes"], (self.repo / NOTES).read_text())
        self.assertEqual(release["args"][2], TAG)
        self.assertNotIn("--draft", release["args"])
        self.assertNotIn("--prerelease", release["args"])

    def test_pushed_tag_needs_github_verification(self):
        self.publish(error="GitHub signature", failure="unverified")
        self.assertTrue(self.git("ls-remote", "--tags", "origin"))
        self.assertFalse(self.created.exists())
        self.publish("RECOVER=1", error="GitHub signature", failure="unverified")
        self.assertFalse(self.created.exists())

    def test_recover_only_verified_tag(self):
        self.publish(error="RECOVER=1", failure="create")
        original = self.git("rev-parse", TAG)
        self.publish(error="tag already exists")
        self.task("RECOVER=1")
        self.publish("RECOVER=1")
        self.assertEqual(self.git("rev-parse", TAG), original)
        self.publish("RECOVER=1", error="release already exists")

    def test_recovery_rejects_wrong_target(self):
        self.publish(error="RECOVER=1", failure="create")
        (self.repo / NOTES).write_text("different release")
        self.sync()
        self.publish("RECOVER=1", error="tag verification failed")
        self.assertFalse(self.created.exists())

    def test_reject_aliased_signed_tag(self):
        self.command("git", "tag", "-s", "other", "-m", "other", FIXTURE_TAG="1")
        self.git("update-ref", "refs/tags/" + TAG, self.git("rev-parse", "other"))
        self.git("push", "origin", TAG)
        self.publish("RECOVER=1", error="tag name")
        self.assertFalse(self.created.exists())

    def test_tag_ci(self):
        self.task("TAG_CHECK=1", error="tag")
        self.command("git", "tag", "-s", TAG, "-m", TAG, FIXTURE_TAG="1")
        self.git("switch", "--detach", TAG)
        self.task("TAG_CHECK=1", error="GitHub signature", failure="unverified")
        self.task("TAG_CHECK=1", failure="auth")
        self.assertFalse(self.created.exists())

    def test_reject_incorrect_publication(self):
        for failure in ("draft", "prerelease", "target", "signature"):
            with self.subTest(failure=failure):
                self.publish(*(["RECOVER=1"] if self.git("tag") else []),
                             error="verification", failure=failure)
                self.created.unlink()
