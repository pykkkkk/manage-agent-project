#!/usr/bin/env python
"""六文件项目文档骨架生成器。

用法:
    python scaffold.py <项目根目录> "项目名" [--date 2026-12-12] [--force]

行为:
    - 从 ../templates/ 读取六个模板，替换 {{PROJECT_NAME}} / {{DATE}} / {{YEAR}}
    - AGENTS.md 的模板文件名为 AGENTS.md.template（避免被 Agent 运行时误当作指令注入）
    - 已存在的文件默认跳过；--force 会先生成 <文件名>.bak 备份再覆盖
    - 不建目录以外的任何东西，不做 git 操作
退出码: 0 成功；1 参数错误；2 模板缺失
"""
import argparse
import datetime
import pathlib
import sys

FILES = ["PROJECT.md", "AGENTS.md", "TODO.md", "DONE.md", "BACKLOG.md", "CHANGELOG.md"]
TEMPLATE_NAMES = {"AGENTS.md": "AGENTS.md.template"}
ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = ROOT / "templates"


def main() -> int:
    ap = argparse.ArgumentParser(description="生成六文件项目文档骨架")
    ap.add_argument("target", help="项目根目录（不存在则创建）")
    ap.add_argument("name", help="项目名")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--force", action="store_true", help="覆盖已存在文件")
    a = ap.parse_args()

    try:
        datetime.date.fromisoformat(a.date)
    except ValueError:
        print(f"[错误] --date 需为 YYYY-MM-DD: {a.date}")
        return 1

    target = pathlib.Path(a.target).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)

    created, skipped, backed, missing = [], [], [], []
    for name in FILES:
        src = TPL / TEMPLATE_NAMES.get(name, name)
        if not src.exists():
            missing.append(name)
            continue
        dst = target / name
        if dst.exists() and not a.force:
            skipped.append(name)
            continue
        if dst.exists() and a.force:
            backup = dst.with_name(dst.name + ".bak")
            backup.write_bytes(dst.read_bytes())
            backed.append(backup.name)
        text = src.read_text(encoding="utf-8")
        text = (text.replace("{{PROJECT_NAME}}", a.name)
                    .replace("{{DATE}}", a.date)
                    .replace("{{YEAR}}", a.date[:4]))
        dst.write_text(text, encoding="utf-8")
        created.append(name)

    if missing:
        print(f"[错误] 模板缺失: {', '.join(missing)}（应为 {TPL}）")
        return 2

    print(f"目标目录: {target}")
    if created:
        print(f"已创建 {len(created)}: {', '.join(created)}")
    if backed:
        print(f"已备份 {len(backed)}: {', '.join(backed)}")
    if skipped:
        print(f"已跳过 {len(skipped)}（已存在，--force 可覆盖）: {', '.join(skipped)}")
    print("\n下一步：")
    print("  1. PROJECT.md 只写读过的事实，每条运行命令先跑一遍")
    print("  2. AGENTS.md 的硬约束与不变量要能指到具体文件/函数")
    print("  3. TODO.md 控制在 7 条以内，In Progress 最多 1 条")
    print("  4. BACKLOG.md 每条补齐「为什么先不做 + 触发条件」")
    audit_script = pathlib.Path(__file__).resolve().with_name("audit.py")
    print(f"  5. 改完后跑: python \"{audit_script}\" \"{target}\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
