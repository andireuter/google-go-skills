# Google Go skills

Nine [Agent Skills](https://agentskills.io/specification) for writing, testing, reviewing, and maintaining Go code. Each skill includes a `SKILL.md` and focused reference guides.

## Installation

Run the command for your agent from the root of your Go project. The [Skills CLI](https://github.com/vercel-labs/skills) requires Node.js 22.20 or newer and Git. It downloads the skills directly from GitHub.

Use `--skill '*'` to install all nine skills or replace `'*'` with a name such as `go-testing`. Add `-g` to install for your user across projects. Preview the available skills without installing anything with `npx skills add andireuter/google-go-skills --list`.

### Codex

```sh
npx skills add andireuter/google-go-skills -a codex --skill '*'
```

In [Codex](https://developers.openai.com/codex/skills/), try `$go-testing Add table-driven tests for ParseConfig.`

To install a single skill without Node.js, enter this prompt in Codex.

```text
$skill-installer install https://github.com/andireuter/google-go-skills/tree/main/skills/go-testing
```

### Claude Code

```sh
npx skills add andireuter/google-go-skills -a claude-code --skill '*'
```

In [Claude Code](https://code.claude.com/docs/en/skills), try `/go-idioms Review this diff for error handling and API design.`

### Grok Build (formerly Cursor)

```sh
npx skills add andireuter/google-go-skills -a grok --skill '*'
```

In the [Grok Build Agents Window](https://docs.grok.com/build/agents-window/skills), try `/go-performance Find the allocations in this benchmark.`

Codex and the Agents Window share `.agents/skills/`, so one project install covers both. For the Grok Build terminal UI, add `-g` to use the shared `~/.agents/skills/` directory, or copy individual skill folders into `.grok/skills/` for a single project.

## Available skills

| Skill | When to use it |
| --- | --- |
| [go-applications](skills/go-applications/SKILL.md) | Build HTTP services, command-line tools, and database clients with the standard library. |
| [go-idioms](skills/go-idioms/SKILL.md) | Review naming, interfaces, error handling, documentation, and package design. |
| [go-language](skills/go-language/SKILL.md) | Reason about types, generics, goroutines, channels, and the memory model. |
| [go-modules](skills/go-modules/SKILL.md) | Resolve dependency conflicts, configure private modules, and manage workspaces. |
| [go-performance](skills/go-performance/SKILL.md) | Benchmark changes, interpret profiles, and reduce allocation or contention. |
| [go-security](skills/go-security/SKILL.md) | Check dependencies with `govulncheck` and review input handling, TLS, and secrets. |
| [go-testing](skills/go-testing/SKILL.md) | Write table-driven tests, fuzz parsers, detect races, and measure coverage. |
| [go-toolchain](skills/go-toolchain/SKILL.md) | Diagnose build constraints, cross-compilation, cgo, and Go command behavior. |
| [go-upgrades](skills/go-upgrades/SKILL.md) | Plan Go upgrades, check compatibility, and verify migrations against release notes. |

## Validation

[GitHub Actions](.github/workflows/skills.yml) validates every skill on pull requests and pushes to `main`. It checks the [Agent Skills format](https://github.com/agentskills/agentskills/tree/main/skills-ref), instruction text, local reference links, Codex metadata, and the skill list above.

To run the same checks locally, use Python 3.11 or newer from the root of this repository.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements.txt
.venv/bin/python scripts/validate_skills.py
```

## Pull requests and releases

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) for PR titles and squash commits. For example, use `fix(go-testing): correct the race detector example` for a patch or `feat(go-modules): add workspace troubleshooting` for a minor release. Mark breaking changes with `!` before the colon.

Only [@andireuter](https://github.com/andireuter) can [merge pull requests into `main`](https://github.com/andireuter/google-go-skills/rules/31064251). Resolve all review conversations before squash merging.

After validation passes on `main`, Google's [Release Please](https://github.com/googleapis/release-please) opens or updates a release PR for releasable changes. It updates `version.txt` and `CHANGELOG.md` for the whole collection. Merging that PR triggers the Git tag and [GitHub release](https://github.com/andireuter/google-go-skills/releases). No package registry is required.

## License

[MIT](LICENSE)
