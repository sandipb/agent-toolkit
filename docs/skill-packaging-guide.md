# Skill authoring and cross-host packaging

The `sandipb-agent-toolkit` marketplace offers four independent plugins: `writing`, `grafana-loki`,
`fireworks-billing`, and `incident-investigation`. Codex and ChatGPT Work use the Codex packages.
Claude Code uses the Claude packages.

## Canonical layout

```text
.
├── skills/                          # canonical skill directories
│   └── <skill>/
│       ├── SKILL.md
│       ├── CHANGELOG.md            # independent skill version
│       ├── agents/openai.yaml      # optional Codex UI/policy metadata
│       ├── references/             # optional disclosed detail
│       └── scripts/                # optional deterministic helpers
├── plugins.json                     # plugin definitions and shared release version
├── plugins/
│   ├── codex/<plugin>/              # generated skills plus Codex manifest
│   └── claude/<plugin>/             # generated skills plus Claude manifest
├── scripts/sync_plugin_skills.py
├── Taskfile.yml
├── .agents/plugins/marketplace.json # generated Codex marketplace
└── .claude-plugin/marketplace.json  # generated Claude marketplace
```

Define membership only in the root [plugins.json](../plugins.json). The `plugins` object maps
plugin names to their `skills` lists, `displayName`, `description`, and `defaultPrompt`. Each
skill name refers to a directory under `skills/`. The top-level `version` applies to all plugins.

`task package` generates both marketplace catalogs and the complete package for each plugin on
each host, including the manifest and the skills listed for that plugin. Include the generated
files in the same change as their sources. Never hand-edit them. In the Codex package, the
generator qualifies the skill name in `agents/openai.yaml` prompts with the plugin name.
Canonical prompts use the standalone skill name.

OpenAI defines a skill as `SKILL.md` plus optional `agents/openai.yaml`, scripts, references, and
assets. Its current authoring guidance permits only `name` and `description` in portable `SKILL.md`
frontmatter and recommends `agents/openai.yaml` for Codex-facing UI and invocation policy
([OpenAI skill creator](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md)).
Claude keeps `.claude-plugin/plugin.json` separate from components and permits explicit skill paths
([Claude plugin structure](https://code.claude.com/docs/en/plugins)).

Each host installs a self-contained generated package. Keep drafts, retired skills, and private
material outside canonical `skills/` because every canonical skill is packaged. Codex accepts one
skills path and discovers `SKILL.md` files recursively beneath it. A real-world packaging ADR
documents that Codex rejects skill arrays and cached installs drop symlinked skill entries
([mattpocock packaging ADR](https://github.com/mattpocock/skills/blob/main/.agents/adr/0002-ship-as-a-claude-code-plugin.md)).

## Host manifests are separate

The skill content is portable; plugin catalogs are not.

- Codex uses `.codex-plugin/plugin.json` and a marketplace at `.agents/plugins/marketplace.json`.
  Its manifest `skills` field is a single relative path string. Keep the folder name, manifest name,
  and marketplace entry aligned; use strict semantic versions; include only components that exist
  ([OpenAI plugin creator](https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/plugin-creator/SKILL.md),
  [OpenAI manifest and marketplace specification](https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/plugin-creator/references/plugin-json-spec.md)).
- Claude uses `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`. Its manifest may
  select skills with a string or array, and plugin skills are invoked under the plugin namespace. A
  marketplace entry must provide `name` and `source`; any pinned `version` must match the shared
  release version ([Claude plugin reference](https://code.claude.com/docs/en/plugins-reference),
  [Claude marketplace reference](https://code.claude.com/docs/en/plugin-marketplaces)).

Keep the shared identity fields for each plugin consistent across the two manifest formats.
Validate each host independently.

## Cache and path rules

Treat the plugin directory as the installation boundary. Claude copies marketplace plugins into
`~/.claude/plugins/cache`, so installed components cannot depend on `../` paths outside the plugin
([Claude marketplace reference](https://code.claude.com/docs/en/plugin-marketplaces)). Codex also
installs into a cache; tested symlinked skill collections were dropped during installation
([mattpocock packaging ADR](https://github.com/mattpocock/skills/blob/main/.agents/adr/0002-ship-as-a-claude-code-plugin.md)).

Therefore:

- Keep every runtime dependency inside its canonical skill directory.
- Edit real canonical directories under top-level `skills/` only.
- Commit generated host copies. Do not use symlinks in a plugin package.
- Use relative links only between files that are all inside the plugin boundary.
- Never reference a separately installed skill as a hard dependency. Bundle the dependency or
  degrade explicitly and safely.

## Portable skill metadata

Use this common denominator in canonical skills:

```yaml
---
name: lowercase-kebab-case
description: What the skill does and the concrete situations that should trigger it.
---
```

Keep host behavior out of this block. Codex uses `name` and `description` for discovery and stores
UI data such as `display_name`, `short_description`, `default_prompt`, and
`policy.allow_implicit_invocation` in `agents/openai.yaml`
([OpenAI skill creator](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md)).
Claude accepts additional frontmatter such as `disable-model-invocation`, `user-invocable`,
`allowed-tools`, and `context`, but those fields are not part of the portable Codex subset
([Claude skills reference](https://code.claude.com/docs/en/skills)).

Write descriptions for model selection, not for users browsing a marketplace. Put what the skill
does and distinct trigger branches in the description; put execution instructions in the body. Keep
product invocation syntax (`$plugin:skill`, `@skill`, `/plugin:skill`) in installation documentation, not
canonical discovery metadata.

## Invocation controls

Manual-only invocation has no single portable metadata switch:

- Codex: set `policy.allow_implicit_invocation: false` in `agents/openai.yaml`
  ([OpenAI `openai.yaml` reference](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/references/openai_yaml.md)).
- Claude: set `disable-model-invocation: true` in skill frontmatter; this removes the description
  from model context until the user invokes the skill
  ([Claude skills reference](https://code.claude.com/docs/en/skills)).

Default to model invocation when acceptable. The `technical-docs` skill uses that default, so its
Codex metadata omits `policy.allow_implicit_invocation` and its Claude frontmatter omits
`disable-model-invocation`. For a future manual-only skill, add its name to
`CLAUDE_MANUAL_ONLY_SKILLS` in `scripts/sync_plugin_skills.py` and set its Codex policy in
`agents/openai.yaml`. The packaging script then adds Claude's host-specific field only to the
generated Claude copy while keeping the canonical skill portable.

With no skills currently configured as manual-only, both host copies match the canonical skill.
For example, `technical-docs` belongs to `writing`:

```text
skills/technical-docs/SKILL.md
plugins/codex/writing/skills/technical-docs/SKILL.md
plugins/claude/writing/skills/technical-docs/SKILL.md
```

The sync check rejects differences other than configured host-specific metadata, so substantive
instructions remain canonical.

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

Apply the [version policy](RELEASING.md#version-policy) independently to each changed skill's
canonical `CHANGELOG.md` and to the distribution in `plugins.json`. Include both bumps in the same
pull request for a releasable skill change. Packaging-only changes leave skill versions unchanged.
Regenerate all manifests even if only one plugin changed.

Include the exact release notes in `docs/releases/v<version>.md` before publication. Follow the
[release procedure](RELEASING.md) to check the merged packages and publish one signed tag and
one GitHub release for the entire distribution. The manual agent workflow stays outside `skills/`.

## Change and validation workflow

For every skill or packaging change:

1. Edit skill content under `skills/` and plugin definitions in `plugins.json`. Assign every
   canonical skill. Apply the [versioning rules](#release-versioning) before generating packages.
2. Check that each affected `agents/openai.yaml` still matches `SKILL.md` in UI text and invocation
   policy ([OpenAI skill creator](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md)).
3. Run `task package`. Review the generated changes and update affected instructions, installation
   documentation, and tests in the same pull request.
4. Run `task validate`, the CI entry point for pull requests and `main`. It checks every package
   and marketplace entry in both formats and rejects unassigned skills, missing files, and stale
   generated copies. For a quick synchronization check, run `task package:check`.
5. Validate each Codex package with OpenAI's `validate_plugin.py`. For installed plugins, use the
   cachebuster/reinstall workflow rather than editing the cache
   ([OpenAI plugin creator](https://github.com/openai/codex/blob/main/codex-rs/skills/src/assets/samples/plugin-creator/SKILL.md)).
6. For Claude Code, `task validate` runs `claude plugin validate . --strict` for the marketplace
   and `claude plugin validate plugins/claude/<plugin> --strict` for each package
   ([Claude marketplace reference](https://code.claude.com/docs/en/plugin-marketplaces)).
7. [Test each plugin in isolation](TESTING.md#test-each-plugin-in-isolation) on all three surfaces.
   Check updates and inspect the installed copies for missing files and broken relative paths.
8. Test at least one automatic trigger and one non-trigger for each model-invoked skill.

OpenAI describes skills as reusable workflows and plugins as their installable distribution unit; a
plugin may contain several skills, so packaging related skills together is expected
([OpenAI skills](https://help.openai.com/en/articles/20001066),
[OpenAI plugins](https://help.openai.com/en/articles/20001256/)).
