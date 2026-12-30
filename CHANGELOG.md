# manage-agent-project 0.2.0

## 概览

面向 AI 编码 Agent 的六文件项目文档工作流：新增六文件模板与生成/体检脚本，修复模板注入与体检规则，验证 13 项确定性用例与 0 警告静态校验。

## 新增

- 六文件工作流与空模板：PROJECT / AGENTS / TODO / DONE / BACKLOG / CHANGELOG 各自只回答一个问题。
- `scripts/scaffold.py`：按模板生成六件套，默认跳过已有文件，`--force` 覆盖前生成 `.bak` 备份。
- `scripts/audit.py`：体检六文件齐全、TODO 残留完成项、BACKLOG 五段字段、CHANGELOG 版本顺序与关键段落。
- `README.md`、`.gitignore`、`LICENSE`（MIT）与 `llms.txt`。

## 修复

- `AGENTS.md` 模板以 `AGENTS.md.template` 存储，避免被 Agent 运行时误当作指令注入；生成时落盘为 `AGENTS.md`。
- 体检收窄 TODO 完成项豁免规则，仅豁免模板固定归档行；BACKLOG 改为逐项校验五段字段。
- 脚本提示输出 `audit.py` 绝对路径，消除工作目录依赖。

## 验证

- 静态结构校验：0 errors，0 warnings；无凭据、无外部网络调用、无危险模式。
- 脚本用例：13 项确定性用例通过（生成、幂等、备份、异常输入、违规检出、编码降级）。
- 兼容 DeepSeek Harness 0.4.0+ Skill 规范与 Python 3.10+ 标准库。
