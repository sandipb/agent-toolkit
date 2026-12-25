# Releasing the toolkit

Publish locally from `main`. Each distribution has one signed annotated Git tag and one final GitHub release.
The tag name, tag message and release title are all `v<version>`. Use only stable `x.y.z` versions, without `v` in
`VERSION`. The examples use `0.10.0`.

## Version policy

The root `plugins.json` version applies to every Codex and Claude Code manifest and any pinned marketplace versions.
ChatGPT Work uses the Codex packages. Each skill has its own version in `skills/<skill>/CHANGELOG.md`.

Apply these rules separately to the distribution and each changed skill, using the largest applicable bump:

- Fix: patch.
- New capability, skill or plugin: minor. Give each new skill an initial version.
- Breaking change: minor before 1.0, major from 1.0 onward. Document the break and migration steps in the notes.

Packaging-only changes leave skill versions unchanged. Repository-only documentation, CI and tooling changes need
no distribution bump.

## Prepare the release

1. Include releasable skill changelog updates and the distribution bump in the same pull request. Run `task package`
   and include all regenerated packages and catalogs. Run `task validate` before review.
2. Commit the exact GitHub release body in `docs/releases/v<version>.md` through a pull request. Group changes by
   affected plugin, omit unchanged plugins and describe distribution-wide changes separately.
3. After merge, check out `main`. It must match `origin/main` at `github.com/sandipb/agent-toolkit` with no staged
   or unstaged tracked changes. Authenticate `gh`, configure Git's `user.signingkey` and make sure GPG can sign
   without prompting. Register the public signing key with GitHub so it can verify the annotated tag.

## Check and publish

Check readiness without publishing:

```bash
task release:check VERSION=0.10.0
```

Task checks the branch, remote, tracked changes, committed notes, version agreement, plugin membership and both
marketplaces. It reports untracked files but excludes them from the release. Task runs package synchronization checks
and full validation in a temporary clone of the committed tree. It checks GitHub authentication and signing readiness
and confirms the tag is absent locally and remotely. Resolve failures before proceeding.

Review the full commit SHA printed by the check, the tag and the committed notes. After approval, replace
`FULL_APPROVED_SHA` below with that literal SHA. Do not compute it from the current branch during publication.
Pass all release arguments on the command line, not as exported environment variables.

```bash
task release VERSION=0.10.0 CONFIRM=v0.10.0 COMMIT=FULL_APPROVED_SHA
```

Task refuses a changed commit, repeats the checks, signs the annotated tag and pushes only that tag. It requires
both local and GitHub signature verification before creating the release from the committed notes. It then checks
the tag, target commit, title, notes and final release state (neither draft nor prerelease). Task never
edits versions or notes, commits changes, merges pull requests, moves tags or deletes releases.

## Recover a partial release

If the tag push succeeded but GitHub release creation failed, add `RECOVER=1` to each command **only** when the
same verified signed tag exists locally and remotely, points to synchronized `main` and has no GitHub release:

```bash
task release:check VERSION=0.10.0 RECOVER=1
```

After the check passes and you have approval to create only the missing release, reuse the tag:

```bash
task release VERSION=0.10.0 CONFIRM=v0.10.0 COMMIT=FULL_APPROVED_SHA RECOVER=1
```

If a failed push left only a local tag, stop for manual inspection. Also stop for a remote-only tag, a mismatch,
a failed verification or an existing release. Never move, replace or delete a release tag.

## Manual-only agent workflow

Start only on an explicit user request. This repository workflow is not a skill or plugin.

1. Review changes since the previous release. Propose the distribution and skill versions, explain the bumps and
   show the complete proposed notes. Preparation is not publication approval.
2. Wait for the approved changes and notes to merge. Run the local readiness check for publication or recovery,
   as requested. Report failures and stop.
3. Present the repository, exact commit, tag name and message, release title, full committed notes and proposed Task
   command. Ask for explicit approval to sign and push the tag and publish the final release. For recovery, request
   separate approval to create only the missing release. Seek fresh approval if the target, action or text changes.
4. Run only the approved Task command. Report the verified tag, commit, signature result, release URL and final state,
   or explain where the command failed and what remains unpublished. Never retry publication automatically.

## Continuous integration

Pull requests and pushes to `main` run `task validate`. On a release tag push, GitHub Actions runs
the non-publishing check with the version from the tag, for example
`task release:check VERSION=0.10.0 TAG_CHECK=1`. It checks the annotated tag name and commit, requires GitHub's
verified signature via its read-only API, checks committed notes and runs full validation. CI does not test local
signing readiness or publish anything.
