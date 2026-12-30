# manage-agent-project — 六文件项目文档工作流 Skill

[English](README.md) | [简体中文](README.zh-CN.md)

面向 AI 编码 Agent 与人机协同项目的六文件文档工作流 Skill：把项目范围、操作规范、待办、归档、想法池与版本变动分文件维护，通过「先读 → 再改 → 后写」保持上下文一致。

[![version-0.2.0-blue](https://img.shields.io/badge/version-0.2.0-blue.svg)](https://github.com/pykkkkk/manage-agent-project/releases)
[![license-MIT-green](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![runtime-Python%203.10%2B-lightgrey](https://img.shields.io/badge/runtime-Python%203.10%2B-lightgrey.svg)](README.zh-CN.md)

![manage-agent-project 横幅：六文件项目文档工作流，1280×640](docs/banners/minimalist-1280x640.png)

## 目录

- [背景](#背景)
- [功能特性](#功能特性)
- [六个文件](#六个文件)
- [安装](#安装)
- [用法](#用法)
- [Agent 配置](#agent-配置)
- [安全边界](#安全边界)
- [常见问题](#常见问题)
- [贡献](#贡献)
- [许可](#许可)

## 背景

当范围、规范、任务与历史混在一个文件里，项目上下文很快就会漂移。本 Skill 将上下文拆成六个文件，每个只回答一个问题，并规定「改前必读、改后必回写」的闭环，使 Agent 与人类始终保持同一套事实。

| 项目 | 值 |
| --- | --- |
| 语言 | Python 3.10+（仅标准库） |
| 运行依赖 | 无第三方依赖 |
| 平台 | Windows、macOS、Linux |
| 许可证 | MIT |
| 当前版本 | 0.2.0 |
| 目标运行时 | DeepSeek Harness 0.4.0+ Skill |

## 功能特性

- **职责不越界**：`PROJECT.md`（是什么 / 怎么跑 / 边界）、`AGENTS.md`（命令 / 代码地图 / 不变量 / 禁区）、`TODO.md`（现在要做与在做）、`DONE.md`（已完成归档）、`BACKLOG.md`（想法池）、`CHANGELOG.md`（版本变动与决策）。
- **改前预检**：动手前读 `PROJECT.md`、`AGENTS.md`、`TODO.md`，并扫描 `BACKLOG.md`。
- **按事件回写**：事件→必改文件表把修 bug、加功能、重构、依赖变更、契约变化、决策反转、发现新坑分别映射到对应文件。
- **生成与体检**：`scripts/scaffold.py` 从模板生成六件套；`scripts/audit.py` 检查完整性与一致性。
- **渐进披露**：`SKILL.md` 保持精简，初始化与同步细则放在 `references/`，按需读取。

## 六个文件

每个文件只回答一个问题，互不越界。

![六文件项目文档工作流：先读预检、改动后回写，并由体检脚本校验一致性](docs/workflow.svg)

| 文件 | 只回答 | 不该出现 |
| --- | --- | --- |
| `PROJECT.md` | 这个项目是什么、怎么跑、边界在哪 | 待办、每日进度、讨论过程 |
| `AGENTS.md` | Agent 该怎么改（命令 / 代码地图 / 不变量 / 禁区 / 验收） | 产品介绍、功能罗列 |
| `TODO.md` | 现在要做、正在做什么 | 已勾选的完成项、没想清楚的点子 |
| `DONE.md` | 已经做完什么（按日期或里程碑归档） | 未完成项 |
| `BACKLOG.md` | 有哪些现在不做但值得留的想法 | 已排期的任务、开工承诺 |
| `CHANGELOG.md` | 每个版本改了什么、为什么这么决策 | 待办、长篇需求讨论 |

## 安装

前置要求：Python 3.10+ 与 DeepSeek Harness 0.4.0+ profile；无需第三方包。

安装为 DSH 用户 Skill（目录名必须与 `SKILL.md` 中的 `name` 一致）：

```powershell
Copy-Item -LiteralPath "<仓库目录>" -Destination "$HOME\.dsh\skills\manage-agent-project" -Recurse
```

macOS / Linux：

```bash
cp -R "<仓库目录>" "$HOME/.dsh/skills/manage-agent-project"
```

## 用法

在 DSH 会话中说「初始化项目文档」「更新 TODO」「归档完成项」即可触发本 Skill。

直接运行脚本：

```powershell
python "scripts/scaffold.py" "<项目根>" "项目名"
python "scripts/audit.py" "<项目根>"
```

首次运行成功的预期输出：

```text
已创建 6: PROJECT.md, AGENTS.md, TODO.md, DONE.md, BACKLOG.md, CHANGELOG.md
结论: 六文件齐整
```

`scaffold.py` 默认跳过已有文件；`--force` 覆盖前先生成 `<文件名>.bak` 备份。退出码：`0` 成功，`1` 参数错误，`2` 模板缺失。`audit.py` 退出码：`0` 齐整，`1` 有错误，`2` 目录不存在。

| 需求 | 读取 |
| --- | --- |
| 新项目初始化、接管已有项目、多模块仓库 | `references/bootstrap.md` |
| 条目格式、事件→必改文件、冲突与迁移 | `references/sync-rules.md` |
| 六个空模板 | `templates/`（生成时落盘为 `PROJECT.md`、`AGENTS.md`、`TODO.md`、`DONE.md`、`BACKLOG.md`、`CHANGELOG.md`） |

## Agent 配置

Skill 由 DSH 从[安装](#安装)所示的用户技能根目录加载，无需 MCP Server、API Key 或网络访问。手动安装后，可确认 `SKILL.md` frontmatter 声明 `name: manage-agent-project`，并运行 `python scripts/audit.py <项目根>` 返回 `0` 来验证。

## 安全边界

- **权限范围**：只读写目标项目根目录下的 Markdown 文件；不执行外部命令、不访问网络、不读取凭据。
- **覆盖保护**：未经 `--force`，`scaffold.py` 不覆盖已有文件；带 `--force` 时先生成 `.bak` 备份。
- **适用边界**：本 Skill 是文档规范指引，不替代仓库权限控制或代码评审。

## 常见问题

- **每个项目都要建六件套吗？** 不需要。一次性脚本、demo 试验与几百行以内的工具只需一个 `README.md`。
- **为什么 `templates/` 里叫 `AGENTS.md.template`？** Agent 运行时可能把工作区中的任何 `AGENTS.md` 当作生效指令；`scaffold.py` 会在生成的项目中还原为 `AGENTS.md`。
- **`audit.py` 会做 Markdown 语义解析吗？** 不会，它使用文本启发式检查；请结合实际文档复核其提示。
- **GitHub Social Preview 用哪张图？** 上传 `docs/banners/minimalist-1280x640.png`（1280×640）；深色与渐变变体及可编辑源文件位于 `docs/banners/`。

## 贡献

欢迎在 [GitHub Issues](https://github.com/pykkkkk/manage-agent-project/issues) 提问与提交 PR。请保持改动聚焦，为每项用户可见变化在 `CHANGELOG.md` 写明原因，提交前运行 `python scripts/audit.py` 与 `python -m py_compile scripts/*.py`。

## 许可

[MIT](LICENSE) © 2026 pykkkkk
