# Sandip's Agent Toolkit

The `sandipb-agent-toolkit` marketplace offers five plugins for Codex, ChatGPT Work and Claude Code.
Install a plugin with your host's CLI or [install individual skills](#install-standalone-skills).

## Choose a plugin

The `writing` plugin includes three skills:

- [`technical-writing`](plugins/writing/skills/technical-writing/README.md):
  Write precise, supportable technical prose.
- [`technical-docs`](plugins/writing/skills/technical-docs/README.md):
  Compose, edit, or review work-oriented technical documentation.
- [`tech-blog`](plugins/writing/skills/tech-blog/README.md):
  Compose, edit, or review reader-oriented technical articles.

Each other plugin includes one skill with the same name:

- `grafana-loki`: Query and analyze Grafana Loki logs with LogQL.
- `fireworks-billing`: Export and summarize Fireworks AI billing usage metrics.
- [`incident-investigation`](plugins/incident-investigation/skills/incident-investigation/README.md):
  Investigate service incidents, write operational reports and teaching walkthroughs, and curate a separate personal
  or team handbook.
- `session-review`: Review the current session for corrections and additions to repo docs and improvements to
  in-repo skills you used. It proposes edits and waits for approval before writing.

## Migrate from sandipb-agents

The old `sandipb-agents` plugin and marketplace have the same name. Uninstall the plugin first, then remove
the old marketplace in your host. Follow the [Codex or ChatGPT Work](#install-in-codex-or-chatgpt-work) or
[Claude Code](#install-in-claude-code) instructions below to register `sandipb-agent-toolkit` and install
the plugins you need. Update saved prompts to use the [new invocation names](#invoke-a-skill).

If you installed individual skills, follow the [standalone migration steps](#standalone-skills-and-migration).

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
codex plugin add session-review@sandipb-agent-toolkit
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
claude plugin install session-review@sandipb-agent-toolkit
```

## Install standalone skills

Run [Skills CLI](https://github.com/vercel-labs/skills) with `npx` from your project root. Choose a command
below to install by name. Add `-g` for a global installation or `--copy` to copy files instead of linking them
into agent directories.

Both `technical-docs` and `tech-blog` use `technical-writing`. Install the pair you need or all three together.
`technical-writing` also works alone. The external `avoid-ai-writing` skill is optional.

```bash
npx skills add sandipb/agent-toolkit --skill technical-writing
npx skills add sandipb/agent-toolkit --skill technical-writing technical-docs
npx skills add sandipb/agent-toolkit --skill technical-writing tech-blog
npx skills add sandipb/agent-toolkit --skill technical-writing technical-docs tech-blog
```

Each of the other skills installs independently:

```bash
npx skills add sandipb/agent-toolkit --skill grafana-loki
npx skills add sandipb/agent-toolkit --skill fireworks-billing
npx skills add sandipb/agent-toolkit --skill incident-investigation
npx skills add sandipb/agent-toolkit --skill session-review
```

To install by hand, copy each complete `plugins/<plugin>/skills/<skill>/` directory into your agent's skills
folder. Include the writing dependencies above and preserve executable permissions on scripts.

## Invoke a skill

The model can select a writing skill from a natural-language request. To choose a skill explicitly, start your
request with the name for your installation:

| Installation | Example for `technical-docs` | Example for `grafana-loki` |
| --- | --- | --- |
| Codex plugin | `$writing:technical-docs` | `$grafana-loki:grafana-loki` |
| ChatGPT Work plugin | `@technical-docs` | `@grafana-loki` |
| Claude Code plugin | `/writing:technical-docs` | `/grafana-loki:grafana-loki` |
| Codex standalone | `$technical-docs` | `$grafana-loki` |
| Claude Code standalone | `/technical-docs` | `/grafana-loki` |

Use the [plugin and skill names](#choose-a-plugin) above for other skills. In Codex, a short name can select a
standalone copy even when the plugin is installed.

Invoke `session-review` explicitly at the end of a session. For the plugin, use
`$session-review:session-review` in Codex, `@session-review` in ChatGPT Work or
`/session-review:session-review` in Claude Code. Standalone, use `$session-review` or `/session-review`.

## Update an installation

### Marketplace plugins

The shared version marks a release. Installing from `main` can give you changes before the next release.

- Codex CLI 0.180.0 refreshed installed content at the same version with
  `codex plugin marketplace upgrade sandipb-agent-toolkit` in a [local Git test][test].
- [Claude Code][loading] caches versioned Git marketplace plugins until the version changes. It loads a locally
  added directory marketplace in place. To update `writing` from Git, run
  `claude plugin marketplace update sandipb-agent-toolkit`, then
  `claude plugin update writing@sandipb-agent-toolkit` and restart Claude Code.

[test]: https://github.com/sandipb/agent-toolkit/issues/32#issuecomment-8100792325
[loading]: https://code.claude.com/docs/en/plugins/loading

### Standalone skills and migration

Skills CLI checks individual skills for changes independently of the plugin version. If you installed from GitHub
before the move from `skills/<skill>/` to `plugins/<plugin>/skills/<skill>/`, try updating first. In the
[migration test][test], Skills CLI 1.12.2 found the new paths even for an install from an old directory URL.

Run these commands from the project root, or replace `-p` with `-g` for global installs. Review local changes
before updating. The update applies to all outdated skills in the selected scope.

```bash
npx skills check -p
npx skills update -p
npx skills check -p
```

If a skill still points to an old path, reinstall it by name. For local path installs or manual copies, use the
new directories to reinstall or recopy the skills. Upstream checks don't cover those installs.

## Develop and validate

Edit skills in `plugins/<plugin>/skills/<skill>/`. Each plugin has two manifests: `.codex-plugin/plugin.json`
and `.claude-plugin/plugin.json`. Maintain both catalogs, `.agents/plugins/marketplace.json` and
`.claude-plugin/marketplace.json`, by hand. Point both at the same plugin directories. Leave version changes to the
[Release Please pull request](docs/RELEASING.md). Merging it publishes the distribution.

Follow [AGENTS.md](AGENTS.md) and the [packaging guide](docs/skill-packaging-guide.md). Never include credentials
or private data. Obtain approval before committing, pushing, or opening a pull request.

Run `task validate` before requesting review. See [Testing agent skills](docs/TESTING.md) for setup and manual
checks. Changes merge only through pull requests after the required validation check passes.
See [Owner setup](docs/owner-setup.md) for the GitHub ruleset.

## License

Apache License 2.0. See `LICENSE`.
