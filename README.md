# Sandip's Agent Toolkit

The `sandipb-agent-toolkit` marketplace offers four plugins for Codex, ChatGPT Work and Claude Code.
Install only the plugins you need.

## Choose a plugin

The `writing` plugin includes three skills:

- [`technical-writing`](skills/technical-writing/README.md): Shared discipline for precise, supportable technical prose.
- [`technical-docs`](skills/technical-docs/README.md): Compose, edit, or review work-oriented technical documentation.
- [`tech-blog`](skills/tech-blog/README.md): Compose, edit, or review reader-oriented technical articles.

Each other plugin includes one skill with the same name:

- `grafana-loki`: Query and analyze Grafana Loki logs with LogQL.
- `fireworks-billing`: Export and summarize Fireworks AI billing usage metrics.
- [`incident-investigation`](skills/incident-investigation/README.md): Investigate service incidents, write operational
  reports and teaching walkthroughs, and curate a separate personal or team handbook.

## Install in Codex or ChatGPT Work

Add the marketplace once:

```bash
codex plugin marketplace add sandipb/agent-toolkit
```

Run only the commands for the plugins you want:

```bash
codex plugin add writing@sandipb-agent-toolkit
codex plugin add grafana-loki@sandipb-agent-toolkit
codex plugin add fireworks-billing@sandipb-agent-toolkit
codex plugin add incident-investigation@sandipb-agent-toolkit
```

Restart the app and start a new chat after installation. Plugins are available in Codex and ChatGPT Work, not ordinary
ChatGPT chat mode.

## Install in Claude Code

Add the marketplace once:

```bash
claude plugin marketplace add sandipb/agent-toolkit
```

Run only the commands for the plugins you want:

```bash
claude plugin install writing@sandipb-agent-toolkit
claude plugin install grafana-loki@sandipb-agent-toolkit
claude plugin install fireworks-billing@sandipb-agent-toolkit
claude plugin install incident-investigation@sandipb-agent-toolkit
```

## Invoke a skill

The model can select a writing skill from a natural-language request. To choose a skill explicitly, start your request
with its name as shown below. Codex and Claude Code use the plugin name before the colon.

| Host | Example for `technical-docs` | Example for `grafana-loki` |
| --- | --- | --- |
| Codex | `$writing:technical-docs` | `$grafana-loki:grafana-loki` |
| ChatGPT Work | `@technical-docs` | `@grafana-loki` |
| Claude Code | `/writing:technical-docs` | `/grafana-loki:grafana-loki` |

Use the [plugin and skill names](#choose-a-plugin) above for other skills.

## Repository layout

```text
skills/                           Canonical skills; read and edit these
plugins.json                      Plugin membership, display text, and shared release version
plugins/codex/<plugin>/           Generated Codex package, including its manifest
plugins/claude/<plugin>/          Generated Claude Code package, including its manifest
.agents/plugins/marketplace.json  Generated Codex marketplace
.claude-plugin/marketplace.json   Generated Claude Code marketplace
AGENTS.md                         Canonical agent instructions
CLAUDE.md                         Symlink to AGENTS.md
```

### Why skill content is duplicated

Codex and Claude Code install self-contained packages but require different layouts and invocation metadata.
Each package includes copies of its plugin's skills so that installation needs no symlinks or files outside the package.

## Develop and validate

Follow [AGENTS.md](AGENTS.md) and the [packaging guide](docs/skill-packaging-guide.md):

- Edit skills only under `skills/`. Define plugin membership in `plugins.json`.
- Update each changed skill's independent version in its `CHANGELOG.md`. For a releasable change, also bump `version`
  in `plugins.json` in the same pull request. All plugin manifests and the Git release tag share that version.
- Run `task package` after changing skills or `plugins.json`. Include the regenerated packages and both marketplaces
  with your changes. Never edit generated files by hand.
- Never include credentials or private data. Obtain approval before committing, pushing, or opening a pull request.

Run `task validate` before requesting review. It checks every skill, package, and marketplace entry in both formats and
rejects unassigned skills, missing files, and stale copies. Changes merge only through pull requests after the required
validation check passes. See [Owner setup](docs/owner-setup.md) for the GitHub UI configuration.

See [Testing agent skills](docs/TESTING.md) for local installation, invocation, and behavior smoke tests.

## Releases

All plugins share one distribution version from `plugins.json`, one signed `v<version>` tag and one GitHub release.
Skills keep independent changelog versions. See [Releasing](docs/RELEASING.md) for the version policy, committed
release notes, local `task release:check` and `task release` commands, and recovery steps.

## License

Apache License 2.0. See `LICENSE`.
