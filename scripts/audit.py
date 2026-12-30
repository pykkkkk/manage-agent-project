#!/usr/bin/env python
"""六文件项目文档体检。

用法:
    python audit.py <项目根目录>

检查（文本启发式，非语义校验）:
    1. 六个文件是否齐全
    2. TODO 是否残留已完成项（应全部迁到 DONE）
    3. TODO 的 In Progress 是否超过 1 条
    4. BACKLOG 每条是否带「触发条件」
    5. CHANGELOG 是否有版本条目、新条目是否在最上面
    6. PROJECT / AGENTS 是否缺关键段落
退出码: 0 通过（可能含提示）；1 有错误；2 目录不存在
"""
import pathlib
import re
import sys

FILES = ["PROJECT.md", "AGENTS.md", "TODO.md", "DONE.md", "BACKLOG.md", "CHANGELOG.md"]
PROJECT_SECTIONS = ["已知限制", "文件清单"]
AGENTS_SECTIONS = ["硬约束", "不变量", "验收"]


def read(p: pathlib.Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return p.read_text(encoding="utf-8", errors="replace")


def section(text: str, name: str) -> str:
    """取 ## name 到下一个同级标题之间的内容。"""
    m = re.search(rf"^#+\s*{re.escape(name)}.*?$", text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^#+\s", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    root = pathlib.Path(sys.argv[1]).expanduser().resolve()
    if not root.is_dir():
        print(f"[错误] 目录不存在: {root}")
        return 2

    errors, warns, rows = [], [], []

    for name in FILES:
        p = root / name
        if p.exists():
            t = read(p)
            rows.append((name, "OK", len(t.splitlines())))
        else:
            rows.append((name, "缺失", 0))
            errors.append(f"{name} 不存在")

    t_todo = read(root / "TODO.md") if (root / "TODO.md").exists() else ""
    t_done = read(root / "DONE.md") if (root / "DONE.md").exists() else ""
    t_back = read(root / "BACKLOG.md") if (root / "BACKLOG.md").exists() else ""
    t_log = read(root / "CHANGELOG.md") if (root / "CHANGELOG.md").exists() else ""
    t_proj = read(root / "PROJECT.md") if (root / "PROJECT.md").exists() else ""
    t_agent = read(root / "AGENTS.md") if (root / "AGENTS.md").exists() else ""

    # TODO —— 仅豁免模板中的固定归档提示行，避免正文提及 DONE.md 时漏报
    archive_marker = re.compile(r"^-\s*\[x\]\s*已归档到\s*`DONE\.md`\s*$")
    done_in_todo = [l for l in t_todo.splitlines()
                    if l.strip().startswith("- [x]") and not archive_marker.match(l.strip())]
    open_todo = [l for l in t_todo.splitlines() if l.strip().startswith("- [ ]")]
    in_prog = section(t_todo, "In Progress")
    in_prog_n = len([l for l in in_prog.splitlines() if l.strip().startswith("- [ ]")])
    rows.append(("TODO 未完成 / In Progress", f"{len(open_todo)} / {in_prog_n}", len(t_todo.splitlines())))
    if done_in_todo:
        errors.append(f"TODO 残留 {len(done_in_todo)} 条已完成项，应迁入 DONE.md")
    if in_prog_n > 1:
        warns.append(f"TODO 的 In Progress 有 {in_prog_n} 条，建议只留 1 条在推进")

    # DONE
    done_n = len([l for l in t_done.splitlines() if l.strip().startswith("- [x]")])
    rows.append(("DONE 条目", str(done_n), len(t_done.splitlines())))
    if t_done and done_n == 0:
        warns.append("DONE.md 没有任何完成项：要么还没交付，要么改了没回写")

    # BACKLOG
    blocks, cur = [], None
    for l in t_back.splitlines():
        if l.startswith("### "):
            if cur:
                blocks.append(cur)
            cur = [l[4:].strip(), []]
        elif cur is not None:
            cur[1].append(l)
    if cur:
        blocks.append(cur)
    blocks = [b for b in blocks if not b[0].startswith(("示例", "待补充"))]
    backlog_fields = ("动机", "先不做", "触发条件", "粗估", "风险")
    missing_fields = [(b[0], [f for f in backlog_fields if not any(f in l for l in b[1])])
                      for b in blocks]
    missing_fields = [(title, miss) for title, miss in missing_fields if miss]
    rows.append(("BACKLOG 想法", str(len(blocks)), len(t_back.splitlines())))
    for title, miss in missing_fields:
        warns.append(f"BACKLOG「{title}」缺{'、'.join(miss)}，条目不完整")

    # CHANGELOG
    vers = re.findall(r"^##\s*\[?([0-9][^\s\]]*)", t_log, re.M)
    rows.append(("CHANGELOG 版本", str(len(vers)), len(t_log.splitlines())))
    if t_log and not vers:
        errors.append("CHANGELOG.md 没有版本条目")
    if len(vers) >= 2:
        try:
            nums = [tuple(int(x) for x in v.split(".")) for v in vers]
            if nums != sorted(nums, reverse=True):
                warns.append("CHANGELOG 版本不是从新到旧排列（新条目应置顶）")
        except ValueError:
            pass

    # 段落完整性
    for s in PROJECT_SECTIONS:
        if s not in t_proj:
            warns.append(f"PROJECT.md 缺「{s}」段")
    for s in AGENTS_SECTIONS:
        if s not in t_agent:
            warns.append(f"AGENTS.md 缺「{s}」段")

    print(f"项目根: {root}\n")
    print(f"{'文件 / 指标':<28}{'状态':<12}{'行数':>6}")
    print("-" * 48)
    for name, st, n in rows:
        print(f"{name:<28}{st:<12}{n:>6}")

    if errors:
        print("\n[错误]")
        for e in errors:
            print(f"  - {e}")
    if warns:
        print("\n[提示]")
        for w in warns:
            print(f"  - {w}")
    print("\n结论:", "有错误，先修" if errors else ("可用，有提示" if warns else "六文件齐整"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
