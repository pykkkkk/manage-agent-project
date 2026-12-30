# manage-agent-project — Six-File Project Documentation Workflow Skill

[English](README.md) | [简体中文](README.zh-CN.md)

A six-file documentation workflow Skill for AI coding agents and human-AI teams: keeps project scope, rules, tasks, archive, ideas and releases in separate files with a pre-flight / write-back loop.

[![version-0.2.0-blue](https://img.shields.io/badge/version-0.2.0-blue.svg)](https://github.com/pykkkkk/manage-agent-project/releases)
[![license-MIT-green](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![runtime-Python%203.10%2B-lightgrey](https://img.shields.io/badge/runtime-Python%203.10%2B-lightgrey.svg)](README.md)

![manage-agent-project banner — Six-File Project Documentation Workflow, 1280x640](docs/banners/minimalist-1280x640.png)

## Table of Contents

- [Background](#background)
- [Features](#features)
- [Six Files](#six-files)
- [Install](#install)
- [Usage](#usage)
- [Agent Configuration](#agent-configuration)
- [Security](#security)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Background

Project context drifts when a single file mixes scope, instructions, tasks and history. This Skill splits context into six files, each answering exactly one question, and defines a mandatory read-before-edit / write-back-after-edit loop so agents and humans stay aligned.

| item | value |
| --- | --- |
| language | Python 3.10+ (standard library only) |
| runtime deps | None |
| platform | Windows, macOS, Linux |
| license | MIT |
| current version | 0.2.0 |
| target runtime | DeepSeek Harness 0.4.0+ Skill |

## Features

- **Separation of concerns**: `PROJECT.md` (what / how to run / boundaries), `AGENTS.md` (commands / code map / invariants / forbidden areas), `TODO.md` (current and in-progress work), `DONE.md` (completed archive), `BACKLOG.md` (deferred ideas), `CHANGELOG.md` (released changes and decisions).
- **Pre-flight reads**: before editing, read `PROJECT.md`, `AGENTS.md`, `TODO.md` and scan `BACKLOG.md`.
- **Event-driven write-back**: an event-to-file table maps bug fixes, features, refactors, dependency changes, contract breaks, decisions and new pitfalls to the exact files that must be updated.
- **Scaffolding and audit**: `scripts/scaffold.py` creates the six files from templates; `scripts/audit.py` checks completeness and consistency.
- **Progressive disclosure**: `SKILL.md` stays small; setup and synchronization rules live in `references/` and are loaded only when needed.

## Six Files

Each file answers exactly one question and excludes everything else.

![Six-file project documentation workflow: pre-flight reads, write-back updates, and audit check](docs/workflow.svg)

| File | Answers only | Must not contain |
| --- | --- | --- |
| `PROJECT.md` | What the project is, how to run it, and its boundaries | To-dos, daily progress, discussion transcripts |
| `AGENTS.md` | How an agent should edit: commands / code map / invariants / forbidden areas / acceptance | Product introduction, feature list |
| `TODO.md` | What to do now and what is in progress | Checked-off items, half-formed ideas |
| `DONE.md` | What has been completed, grouped by date or milestone | Unfinished items |
| `BACKLOG.md` | Ideas worth keeping but not scheduled now | Scheduled tasks, implementation commitments |
| `CHANGELOG.md` | What changed in each version and why the decision was made | To-dos, long requirement debates |

## Install

Requirements: Python 3.10+ and a DeepSeek Harness 0.4.0+ profile. No third-party packages are required.

Install as a DSH user Skill (the directory name must match `name` in `SKILL.md`):

```powershell
Copy-Item -LiteralPath "<repository-directory>" -Destination "$HOME\.dsh\skills\manage-agent-project" -Recurse
```

On macOS / Linux:

```bash
cp -R "<repository-directory>" "$HOME/.dsh/skills/manage-agent-project"
```

## Usage

In a DSH session, say "initialize project docs", "update TODO" or "archive completed items" to trigger the Skill.

Run the scripts directly:

```powershell
python "scripts/scaffold.py" "<project-root>" "ProjectName"
python "scripts/audit.py" "<project-root>"
```

Expected output of a successful first run:

```text
已创建 6: PROJECT.md, AGENTS.md, TODO.md, DONE.md, BACKLOG.md, CHANGELOG.md
结论: 六文件齐整
```

`scaffold.py` skips existing files by default; `--force` writes a `<filename>.bak` backup before overwriting. Exit codes: `0` success, `1` argument error, `2` missing template. `audit.py` exit codes: `0` clean, `1` errors found, `2` directory missing.

| Need | Read |
| --- | --- |
| New project setup, existing project takeover, monorepo | `references/bootstrap.md` |
| Entry formats, event-to-file map, conflict rules, migration | `references/sync-rules.md` |
| Six blank templates | `templates/` (generated as `PROJECT.md`, `AGENTS.md`, `TODO.md`, `DONE.md`, `BACKLOG.md`, `CHANGELOG.md`) |

## Agent Configuration

The Skill is loaded by DSH from the user skills root shown in [Install](#install). No MCP server, API key or network access is needed. To verify a manual installation, confirm that `SKILL.md` frontmatter declares `name: manage-agent-project` and that `python scripts/audit.py <project-root>` exits `0` after scaffolding.

## Security

- **Permissions**: reads and writes Markdown files under the target project root only; no external commands, network calls or credential access.
- **Overwrite protection**: `scaffold.py` never overwrites existing files without `--force`; with `--force` it creates `.bak` backups first.
- **Scope boundary**: the Skill is documentation guidance, not a substitute for repository access control or review.

## FAQ

- **Does every project need six files?** No. One-off scripts, demo experiments and tools under a few hundred lines only need a `README.md`.
- **Why is `AGENTS.md.template` not named `AGENTS.md` in `templates/`?** Agent runtimes may treat any `AGENTS.md` in the workspace as active instructions. `scaffold.py` maps it to `AGENTS.md` in the generated project.
- **Does `audit.py` parse Markdown semantically?** No. It uses text heuristics; review its warnings against your actual documents.
- **Which image should I use for GitHub Social Preview?** Upload `docs/banners/minimalist-1280x640.png` (1280×640); dark and gradient variants plus the editable source live in `docs/banners/`.

## Contributing

Issues and pull requests are welcome at [GitHub Issues](https://github.com/pykkkkk/manage-agent-project/issues). Keep changes focused, update `CHANGELOG.md` with the reason for each user-visible change, and run `python scripts/audit.py` plus `python -m py_compile scripts/*.py` before submitting.

## License

[MIT](LICENSE) © 2026 pykkkkk
