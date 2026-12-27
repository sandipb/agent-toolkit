# Releasing the toolkit

**Merging the Release Please pull request authorizes publication.** On the resulting push to `main`,
[Release Please](https://github.com/googleapis/release-please-action) creates the tag and GitHub release.
Leave the PR open until the owner explicitly approves the version, target commit, release notes and merge.

## How the version is chosen

On each push to `main`, Release Please checks Conventional Commits since the last release and opens or updates
one distribution PR when there are releasable changes. Keep the commit message intact when rebasing.

- `fix:` bumps the patch version.
- `feat:` bumps the minor version.
- A breaking change (`!` or a `BREAKING CHANGE:` footer) bumps the minor version before 1.0 and the major
  version from 1.0 onward. Describe the migration in the footer so it appears in the release notes.

The [configuration](../release-please-config.json) targets the root package. Release Please updates
[its version record](../.release-please-manifest.json) and the `version` field in each Codex and Claude Code
manifest. It generates notes for GitHub, not a repository changelog. Do not bump versions in feature PRs.

For the first run, the version record starts at the last published release, `0.8.2`. The setup commit uses
`Release-As: 0.10.0` once to skip the unpublished 0.9.0. All eight manifests already say `0.10.0`, so the
first PR can change only the version record. Do not repeat the override.

## Review and publish

1. Check the [workflow permissions](owner-setup.md#release-please-permissions) and the latest Release Please run.
   If GitHub requests approval to run validation on a bot PR, inspect the diff before approving the run.
   Approving a workflow run does not authorize publication.
2. Confirm the release PR targets `main`. Compare its version record with all eight plugin manifests, including
   unchanged files. Check the notes against the commits since the last tag. For v0.10.0, check the
   [marketplace migration](../README.md#migrate-from-sandipb-agents) and the new incident investigation plugin.
3. Complete the [installation checks](TESTING.md#test-each-plugin-in-isolation) and require a passing
   `validate` check on the current PR head. Ask for fresh approval if the PR changes.
4. After explicit publication approval, rebase-merge the release PR. Watch the Release Please run on `main`.
   Verify the `vX.Y.Z` tag points to the merged commit and the GitHub release shows the approved notes.

## If something goes wrong

- **No release PR:** Check the run log, token permissions and commit messages. A docs-only change may not
  trigger a release. Check for an earlier merged PR still labeled `autorelease: pending`.
- **Wrong version, notes or files:** Stop before merging. Fix the cause through a normal PR and review the
  regenerated proposal. Do not bypass a missing or failing required check.
- **Publication failed:** Check the tag, release and PR labels before retrying. If nothing was published,
  fix the cause and rerun the failed job. If only part succeeded, reconcile it with the owner first.
  Never move an existing release tag or republish a version to correct its contents.
