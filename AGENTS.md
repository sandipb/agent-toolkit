# Repository instructions

The `sandipb-agent-toolkit` marketplace publishes four independent plugins for Codex, ChatGPT Work, and Claude Code:
`writing`, `grafana-loki`, `fireworks-billing`, and `incident-investigation`.

## Hard stops

- Do not commit, push, publish, or open a pull request without user approval of the exact action and text.
- Preserve unrelated working-tree changes.
- Never add credentials, private endpoints, or personal data. Include only `task package` artifacts as generated output.
- Make the smallest change that satisfies the request.

## Canonical layout

- `AGENTS.md` is canonical. `CLAUDE.md` must be a relative symlink to it.
- Canonical skills live in the real top-level `skills/<skill-name>/` directories.
- Root `plugins.json` defines the shared `version` and a `plugins` object keyed by plugin name. Set each plugin's
  `skills` list, `displayName`, `description`, and `defaultPrompt` there. Assign every canonical skill.

Use lowercase kebab-case names. Edit skills only under `skills/`. After changing skills or `plugins.json`, run
`task package`. Include its outputs in the same change; never edit them by hand:

- Full packages with manifests under `plugins/codex/<plugin>/` and `plugins/claude/<plugin>/`
- Marketplace catalogs at `.agents/plugins/marketplace.json` and `.claude-plugin/marketplace.json`

## Skills

Every skill requires:

- `SKILL.md` with valid YAML frontmatter
- `CHANGELOG.md`
- a versioned changelog for public releases

Each skill has its own version in `CHANGELOG.md`, not portable `SKILL.md` frontmatter. When changing an existing skill,
update its changelog version. Preserve its trigger semantics and tool constraints unless the request changes them.

Keep `technical-writing`, `technical-docs`, and `tech-blog` available for both model and explicit invocation. Keep their
canonical `SKILL.md` files portable.
The optional `avoid-ai-writing` skill must never block the core workflow.

Keep incident-investigation guidance portable. Personal and team handbooks, incident records and
local response procedures belong outside the plugin.

## Plugins

Keep each plugin self-contained and its name and shared identity fields consistent across hosts. Keep the marketplace
name `sandipb-agent-toolkit` on both hosts. Include only components that exist.

For every releasable skill change, bump `version` in `plugins.json` in the same pull request as the skill changelog.
Follow the [version policy](docs/RELEASING.md#version-policy). All manifests, pinned marketplace versions, the Git
tag and the GitHub release must use the shared distribution version.

Use the local `plugin-creator` workflow for scaffolding and validation. Do not hand-edit installed plugin caches.

## Releases

Start the [manual-only agent workflow](docs/RELEASING.md#manual-only-agent-workflow) only when the user explicitly
requests it. A version bump, merge or successful check is not a request. Keep this workflow out of skills and plugins.

Use `task release:check` and `task release` for release mechanics. Before publication or recovery, obtain explicit
approval of the exact action, target commit, `v<version>` tag and title, and full committed `docs/releases/v<version>.md`
text. Pass the approved full SHA as `COMMIT` for publication and recovery. Never move, replace or delete a release tag.

## Documentation

Keep `README.md` aligned with the current repository layout and supported installation surfaces. Use placeholder domains
and credentials in examples. Avoid claims that are not tested or documented.

Every packaging change must update affected documentation and repository instructions in the same change. This includes
changes to directory layout, plugin manifests, marketplace metadata, installation commands, supported hosts, and
validation workflows. Do not leave documentation synchronization for a later task.

All changes merge through pull requests. CI must run `task validate`, and the required GitHub ruleset must block direct
updates to the default branch and require the validation check. Repository files document this policy; the owner applies
the ruleset in GitHub's UI.

## Validation

Run checks relevant to changed files:

- Skill validation for changed `SKILL.md` files
- Plugin validation for changed plugins
- Markdown/pre-commit checks when available
- Agent-instruction sync audit after changing instruction files
- Fireworks and Loki behavior tests when their scripts change
- `task validate` for every package and marketplace entry in both formats when packaging changes
- For installation or invocation changes, follow `docs/TESTING.md` to test each plugin in isolation on all three
  surfaces. Use the install commands in `README.md` and check `$plugin:skill` in Codex, `@skill` in ChatGPT Work, and
  `/plugin:skill` in Claude Code.

Report skipped checks and why. Do not claim prose checks validate technical behavior.

## Git workflow

Work on a topic branch unless the user explicitly approves another approach. The repository expects one commit per pull
request. Use Conventional Commits for all commit subjects. Present the proposed commit message and pull-request text
before any publishing action.
