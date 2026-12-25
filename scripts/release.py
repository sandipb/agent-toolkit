"""Check and publish one distribution from the reviewed main commit."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


REPO = "sandipb/agent-toolkit"
GPG_FLAGS = ("--batch", "--no-tty", "--pinentry-mode", "error")


def require(condition: object, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def run(*args: str, data: str = "", cwd: Path | None = None) -> str:
    return subprocess.run(args, input=data, stdout=subprocess.PIPE, text=True,
                          cwd=cwd, check=True).stdout.strip()


def git(*args: str) -> str:
    return run("git", *args)


def check_tree(commit: str) -> None:
    require(git("branch", "--show-current") == "main", "Switch to main before releasing")
    require(git("rev-parse", "HEAD") == commit, "HEAD changed during release")
    require(not git("status", "--porcelain", "-uno"), "Resolve tracked changes first")


def check_origin() -> None:
    url = git("remote", "get-url", "--all", "origin").removesuffix(".git")
    require(url in {f"https://github.com/{REPO}", f"git@github.com:{REPO}",
                    f"ssh://git@github.com/{REPO}"}, f"origin must be github.com/{REPO}")
    require(git("remote", "get-url", "--push", "--all", "origin")
            == git("remote", "get-url", "origin"), "Unexpected origin push URL")


def remote_refs(tag: str, commit: str) -> dict[str, str]:
    ref = f"refs/tags/{tag}"
    output = git("ls-remote", "--symref", "origin", "HEAD", "refs/heads/main", ref, ref + "^{}")
    require("ref: refs/heads/main\tHEAD" in output.splitlines(), "origin default branch must be main")
    refs = {}
    for line in output.splitlines():
        value, name = line.split("\t")
        refs[name] = value
    require(refs.get("refs/heads/main") == commit, "main must match live origin/main")
    return refs


def local_tag(tag: str) -> str:
    return git("for-each-ref", "--format=%(objectname)", f"refs/tags/{tag}")


def check_tag_object(tag: str, commit: str) -> str:
    oid = local_tag(tag)
    require(oid and git("cat-file", "-t", oid) == "tag", "Expected an annotated release tag")
    header = git("cat-file", "tag", oid).split("\n\n", 1)[0].splitlines()
    require(f"tag {tag}" in header, "Signed tag name does not match the ref")
    require(f"object {commit}" in header and "type commit" in header,
            "tag verification failed: wrong target")
    return oid


def github_signature(oid: str) -> None:
    verified = run("gh", "api", "--hostname", "github.com", f"repos/{REPO}/git/tags/{oid}",
                   "--jq", ".verification.verified")
    require(verified == "true", "GitHub signature verification failed; inspect the signed tag")


def verify_tag(tag: str, commit: str) -> None:
    ref = f"refs/tags/{tag}"
    oid = check_tag_object(tag, commit)
    refs = remote_refs(tag, commit)
    require(refs.get(ref) == oid and refs.get(ref + "^{}") == commit,
            "tag verification failed: expected identical local and remote annotated tags on HEAD")
    git("verify-tag", oid)
    github_signature(oid)


def check_unreleased(tag: str) -> None:
    tags = run("gh", "api", "--hostname", "github.com", "--paginate",
               f"repos/{REPO}/releases", "--jq", ".[].tag_name")
    require(tag not in tags.splitlines(), f"GitHub release already exists for {tag}")


def validate(commit: str) -> None:
    # Pre-commit hooks can rewrite files. Never run them on the maintainer's checkout.
    with TemporaryDirectory(prefix="release-check-") as directory:
        checkout = Path(directory) / "checkout"
        git("clone", "--quiet", "--no-local", "--no-checkout", "--no-tags", ".", str(checkout))
        run("git", "checkout", "--quiet", "--detach", commit, cwd=checkout)
        result = subprocess.run(["task", "validate"], cwd=checkout)
        require(result.returncode == 0, "Release validation failed")
        require(not run("git", "status", "--porcelain", "-uno", cwd=checkout),
                "Release validation changed tracked files")


def check_signing() -> str:
    key = git("config", "--get", "user.signingkey")
    require(key, "Configure user.signingkey for GPG signing")
    try:
        run("gpg", "--local-user", key, *GPG_FLAGS, "--detach-sign", "--output", os.devnull,
            data="test")
    except subprocess.CalledProcessError:
        raise SystemExit("GPG signing unavailable; unlock the configured key and retry") from None
    return key


def create_and_push_tag(tag: str, commit: str, key: str) -> None:
    # A cached passphrase can expire between the probe and Git's signing process.
    with TemporaryDirectory(prefix="release-gpg-") as directory:
        wrapper = Path(directory) / "gpg-batch"
        wrapper.write_text('#!/bin/sh\nexec gpg ' + " ".join(GPG_FLAGS) + ' "$@"\n')
        wrapper.chmod(0o700)
        git("-c", "gpg.format=openpgp", "-c", f"gpg.openpgp.program={wrapper}",
            "tag", "-s", "-u", key, "-m", tag, tag, commit)
    ref = f"refs/tags/{tag}"
    oid = check_tag_object(tag, commit)
    git("verify-tag", oid)
    git("push", "--no-follow-tags", "origin", f"{oid}:{ref}")


def publish_release(tag: str, commit: str, notes: str) -> None:
    repo = f"github.com/{REPO}"
    try:
        run("gh", "release", "create", tag, "--repo", repo, "--verify-tag", "--target", commit,
            "--title", tag, "--notes-file", "-", data=notes)
    except subprocess.CalledProcessError:
        raise SystemExit("Tag pushed. Inspect GitHub; use RECOVER=1 only if the release is missing.") from None

    release = json.loads(run("gh", "release", "view", tag, "--repo", repo, "--json",
                             "tagName,name,body,isDraft,isPrerelease,targetCommitish,url"))
    verify_tag(tag, commit)
    require(release["tagName"] == release["name"] == tag
            and release["targetCommitish"] in (commit, "main")
            and not release["isDraft"] and not release["isPrerelease"]
            and release["body"].replace("\r\n", "\n") == notes,
            "Published release verification failed; inspect GitHub before taking further action")
    print(f"Verified {release['url']} at {commit}")


def main() -> None:
    require(len(sys.argv) == 7 and sys.argv[1] in ("check", "publish"),
            "Use task release:check or task release")
    _, action, version, recovery, tag_check, confirm, approved = sys.argv
    publish = action == "publish"
    # Task also resolves template variables from the caller's environment.
    for name, value in (("VERSION", version), ("RECOVER", recovery),
                        ("TAG_CHECK", tag_check), ("CONFIRM", confirm), ("COMMIT", approved)):
        require(not value or value != os.environ.get(name),
                f"Unset exported {name} and pass it explicitly to Task")
    require(re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version),
            "Expected VERSION=x.y.z without a leading v")
    tag = "v" + version
    require(recovery in ("", "1"), "Use RECOVER=1 or omit it")
    require(tag_check in ("", "1") and not (tag_check and (publish or recovery)),
            "TAG_CHECK=1 is only for non-publishing tag validation")
    if publish:
        require(confirm == tag, f"Expected CONFIRM={tag}")
        require(not os.environ.get("GITHUB_ACTIONS"), "Do not publish from GitHub Actions")

    commit = git("rev-parse", "HEAD")
    if publish:
        require(approved == commit, "COMMIT must equal the full approved HEAD SHA")
    if tag_check:
        github_signature(check_tag_object(tag, commit))
    else:
        check_tree(commit)
        untracked = git("ls-files", "--others", "--exclude-standard")
        if untracked:
            print(f"Untracked files excluded from release:\n{untracked}", flush=True)

    config = json.loads(git("show", f"{commit}:plugins.json"))
    require(config["version"] == version, "VERSION does not match plugins.json")
    path = f"docs/releases/{tag}.md"
    require(git("ls-tree", commit, "--", path).startswith(("100644 blob ", "100755 blob ")),
            f"Missing committed release notes: {path}")
    notes = subprocess.check_output(["git", "show", f"{commit}:{path}"]).decode()
    require(notes.strip(), f"Empty release notes: {path}")
    if tag_check:
        validate(commit)
        print(f"Validated {tag} at {commit}; publishing prerequisites not checked")
        return

    check_origin()
    run("gh", "auth", "status", "--hostname", "github.com")
    validate(commit)
    check_tree(commit)
    check_origin()
    check_unreleased(tag)
    if recovery:
        verify_tag(tag, commit)
    else:
        refs = remote_refs(tag, commit)
        require(not local_tag(tag) and f"refs/tags/{tag}" not in refs,
                f"Release tag already exists: {tag}; never move or replace it")
    key = check_signing()
    if not publish:
        print(f"Checked {tag} COMMIT={commit}; nothing published")
        return
    if not recovery:
        create_and_push_tag(tag, commit, key)
        verify_tag(tag, commit)
    publish_release(tag, commit, notes)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        action = "Tag verification" if "verify-tag" in exc.cmd else "Release command"
        sys.exit(f"{action} failed: {exc.cmd}")
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"Release failed: {exc}")
