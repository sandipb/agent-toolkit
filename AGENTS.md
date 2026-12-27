# Repository instructions

The `sandipb-agent-toolkit` marketplace publishes independent plugins for Codex, ChatGPT Work, and Claude Code:
`writing`, `grafana-loki`, `fireworks-billing`, `incident-investigation`, and `session-review`.

## Hard stops

- Do not commit, push, publish, or open a pull request without user approval of the exact action and text.
- Preserve unrelated working-tree changes.
- Never add credentials, private endpoints, or personal data. Do not include generated output.
- Make the smallest change that satisfies the request.

## Canonical layout

- `AGENTS.md` is canonical. `CLAUDE.md` must be a relative symlink to it.
- Edit each skill in `plugins/<plugin>/skills/<skill>/`. Use lowercase kebab-case names. Keep skill names stable
  and unique across the repository so standalone users can install and update by name.
- Maintain `.codex-plugin/plugin.json` and `.claude-plugin/plugin.json` in each plugin directory by hand.
- Maintain both root catalogs, `.agents/plugins/marketplace.json` and `.claude-plugin/marketplace.json`, by hand.
  Point both entries for each plugin at `./plugins/<plugin>`.

## Skills

Each skill requires a `SKILL.md` with valid YAML frontmatter. Match its `name` to the skill directory.
Preserve its trigger semantics and tool constraints unless the request changes them.

Keep `technical-writing`, `technical-docs`, and `tech-blog` available for both model and explicit invocation. Keep their
`SKILL.md` files portable. Omit skill-level default prompts because invocation names differ between plugin and
standalone installs. The optional `avoid-ai-writing` skill must never block the core workflow.

Keep `session-review` explicit-only on both hosts. Require approval before it writes any changes.

Keep incident-investigation guidance portable. Personal and team handbooks, incident records and
local response procedures belong outside the plugin.

## Plugins

Keep each plugin self-contained and its name and shared identity fields consistent across hosts. Keep the marketplace
name `sandipb-agent-toolkit` on both hosts. Include only components that exist.

Keep one shared `version` in all plugin manifests. Let Release Please update it in the release pull request.
Follow `docs/RELEASING.md`. Merging a release PR triggers publication. Obtain separate user approval of the exact
release action and text before merging it. Do not create release tags manually.

Use the local `plugin-creator` workflow for scaffolding and validation. Do not hand-edit installed plugin caches.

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
