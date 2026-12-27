# Skill authoring and cross-host packaging

## Canonical layout

Each plugin contains one copy of its skills. Codex, ChatGPT Work, Claude Code, and standalone users install
from the same directories. Edit the files in place. There is no build step.

```text
plugins/<plugin>/
├── .codex-plugin/plugin.json        # Codex and ChatGPT Work
├── .claude-plugin/plugin.json       # Claude Code
└── skills/<skill>/
    ├── SKILL.md
    ├── agents/openai.yaml           # optional Codex UI and invocation policy
    ├── references/                  # optional documentation
    └── scripts/                     # optional helpers
```

Use lowercase kebab-case names. Keep skill names stable and unique across plugins so users can
[install by name](../README.md#install-standalone-skills). Keep drafts, retired skills, and private material
outside the plugin directories.

## Manifests and marketplaces

Maintain the two manifests and the corresponding entries in both root catalogs by hand. Match the plugin name
and shared identity fields across hosts. List only components that exist. For `writing`, set the source path to
`./plugins/writing` in both `sandipb-agent-toolkit` catalogs:

- Codex: set `source.path` in `.agents/plugins/marketplace.json`. Set `skills` in the plugin manifest to
  `"./skills/"`, a single relative path. See the [OpenAI manifest and marketplace specification][codex].
- Claude Code: set `source` in `.claude-plugin/marketplace.json`. Claude Code discovers `skills/` at the plugin
  root. See the [plugin reference][claude] and [marketplace reference][marketplace].

[codex]: https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/plugin-creator/references/plugin-json-spec.md
[claude]: https://code.claude.com/docs/en/plugins-reference
[marketplace]: https://code.claude.com/docs/en/plugin-marketplaces

## Dependencies and paths

A plugin must work outside the checkout. Keep scripts, references, and assets inside the skill that uses them.
Use relative links and real directories, not symlinks. Bundle required companion skills in the same plugin and
list them together in the standalone installation instructions. For example, `writing` includes
`technical-writing` for both `technical-docs` and `tech-blog`. Neither requires `avoid-ai-writing` to finish.

## Portable skill metadata

Include `name` and `description` in `SKILL.md` frontmatter. Preserve applicable license metadata.

```yaml
---
name: lowercase-kebab-case
description: What the skill does and the concrete situations that should trigger it.
---
```

Match `name` to the skill directory. Write the description for model selection. Put execution instructions in
the body. Document [invocation names](../README.md#invoke-a-skill) in the README. Preserve existing trigger terms.
A Codex prompt that names `$technical-docs` can select a standalone copy instead of the plugin skill, so omit
`default_prompt` from `agents/openai.yaml`.

Keep the writing skills available for model and explicit invocation. Check any Codex UI text and invocation
policy against `SKILL.md`. Host controls differ: see the [OpenAI metadata reference][metadata] and
[Claude skills reference][skills].

For explicit-only skills such as `session-review`, set `disable-model-invocation: true` in Claude Code
frontmatter and `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. The repository checks both
settings. Only the temporary input to OpenAI's quick validator omits the Claude field.

[metadata]: https://github.com/openai/skills/blob/main/skills/.system/skill-creator/references/openai_yaml.md
[skills]: https://code.claude.com/docs/en/skills

## Writing and maintaining strong skills

Optimize for predictable process, not identical prose. A skill should contain only instructions that
change agent behavior.

1. Give every ordered step a checkable completion condition.
2. Keep common-path actions in `SKILL.md`; move branch-specific detail to directly linked
   references.
3. Keep a concept's definition, rules, and caveats together.
4. Split only for a distinct invocation branch or when later steps cause premature completion.
5. Keep every meaning in one authoritative place; remove duplication, stale sediment, no-op
   guidance, and unnecessary negation.
6. Prefer deterministic scripts for repeated fragile transformations; run them during validation.
7. Forward-test material revisions with fresh agents on realistic prompts.

These principles follow OpenAI's guidance on concise skills, progressive disclosure, deterministic
scripts, validation, and forward tests
([OpenAI skill creator](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md))
and the `writing-great-skills` model of checkable completion criteria, information hierarchy,
pruning, and invocation trade-offs
([mattpocock writing-great-skills](https://github.com/mattpocock/skills/blob/main/skills/productivity/writing-great-skills/SKILL.md)).

For vendor-domain skills, keep only differentiated operational knowledge. Grafana's maintained Loki
skill already covers core LogQL syntax, architecture, ingestion methods, structured metadata, and
Logs Drilldown; compare local Loki guidance against that baseline and retain local content only when
it adds a workflow, environment constraint, or tested detail the upstream skill lacks
([Grafana Loki skill](https://github.com/grafana/skills/blob/main/skills/grafana-lgtm/loki/SKILL.md)).

### Why retain the local Loki skill

Grafana's official skill covers the core Loki model, LogQL, ingestion, structured metadata, and Logs Drilldown. This
repository retains a local skill because it adds an executable HTTP helper with explicit write guards, offline API and
`logcli` references, and mocked behavior tests. Recheck this decision when Grafana adds equivalent operational tooling;
remove local overlap when it no longer provides a distinct, tested workflow.

## Release versioning

[Release Please](RELEASING.md) updates the shared version in both hosts' manifests in one release pull request.
Keep versions out of the catalogs. When you add a plugin, use the current manifest version and check that both
paths match the globs in `release-please-config.json`.
Use Git history for individual skills. A version does not select a Git revision; see
[how hosts update installations](../README.md#update-an-installation).

## Change and validation workflow

1. Edit the affected skills, manifests, and catalog entries. Update instructions, installation documentation,
   and tests in the same pull request.
2. Run `task validate` from the checkout root. It checks skills, plugins, and both catalogs. It runs the local
   [OpenAI plugin creator][creator] validator when available. For Claude Code, it runs
   `claude plugin validate . --strict` for the marketplace and `claude plugin validate plugins/<plugin> --strict`
   for each plugin.
3. [Test each plugin in isolation](TESTING.md#test-each-plugin-in-isolation) on all three surfaces. Check updates,
   relative paths, and [standalone installs](TESTING.md#test-standalone-skills). Never edit installed caches.
4. Test at least one automatic trigger and one non-trigger for each model-invoked skill.

[creator]: https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/plugin-creator/SKILL.md
