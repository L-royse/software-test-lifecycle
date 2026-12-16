#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 software-test-lifecycle 技能包的自洽性（仅用标准库）。

检查项：
1. SKILL.md 存在且 frontmatter 合法（name / description / metadata.version）
2. 必填交付物齐全（范例、模板、references、scripts）
3. 所有 Markdown 中引用的 references/ assets/ scripts/ 路径真实存在
4. 所有 Markdown 中 [文本](相对路径) 链接真实存在
5. 每个 Markdown 有且仅有一个一级标题；文件为 UTF-8

用法：python scripts/validate_skill.py
退出码：0 全部通过；1 存在错误。
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = [
    "SKILL.md",
    "README.md",
    "CHANGELOG.md",
    "assets/examples/lite-example-login.md",
    "assets/examples/standard-example-order.md",
    "assets/examples/full-example-outline.md",
    "assets/examples/anti-patterns.md",
    "assets/templates/test-plan.md",
    "assets/templates/test-case.md",
    "assets/templates/bug-report.md",
    "assets/templates/test-report.md",
    "assets/templates/test-submission.md",
    "assets/templates/change-note.md",
    "assets/templates/fix-note.md",
    "references/00-quick-index.md",
    "references/01-requirement-risk.md",
    "references/02-strategy-planning.md",
    "references/03-test-levels.md",
    "references/04-test-types.md",
    "references/05-design-techniques.md",
    "references/06-env-data.md",
    "references/07-automation-cicd.md",
    "references/08-defect-mgmt.md",
    "references/09-release-report.md",
    "references/10-mvp-testing.md",
    "references/11-exploratory-testing.md",
    "references/12-ai-assisted-testing.md",
    "references/13-collaboration.md",
    "references/domains.md",
    "scripts/gen_test_cases_xlsx.py",
    "scripts/validate_skill.py",
]

PATH_RE = re.compile(r"(?<![\w./-])((?:references|assets|scripts)/[\w\-./]+\.(?:md|py|csv|xlsx))")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+?)\)")


def read_utf8(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    # 去掉 BOM（如有）
    return text.lstrip("\ufeff")


def parse_frontmatter(text):
    """返回 (frontmatter dict, body)。仅解析一层嵌套（如 metadata）。"""
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text
    fm = {}
    cur_key = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.match(r"^\s+", line) and cur_key:
            k, _, v = line.strip().partition(":")
            if isinstance(fm[cur_key], dict):
                fm[cur_key][k.strip()] = v.strip().strip('"').strip("'")
        else:
            k, _, v = line.partition(":")
            cur_key = k.strip()
            v = v.strip()
            fm[cur_key] = v.strip('"').strip("'") if v else {}
    body = "\n".join(lines[end + 1:])
    return fm, body


def main():
    errors = []
    warnings = []

    def err(msg):
        errors.append(msg)

    def warn(msg):
        warnings.append(msg)

    # 1. frontmatter
    skill_path = os.path.join(ROOT, "SKILL.md")
    fm, body = (None, "")
    if not os.path.isfile(skill_path):
        err("缺少 SKILL.md")
    else:
        try:
            text = read_utf8(skill_path)
            fm, body = parse_frontmatter(text)
        except UnicodeDecodeError:
            err("SKILL.md 不是 UTF-8 编码")
        if not fm:
            err("SKILL.md 缺少合法的 YAML frontmatter（--- 包裹）")
        else:
            name = (fm.get("name") or "").strip()
            desc = (fm.get("description") or "").strip()
            if name != os.path.basename(ROOT):
                err(f"frontmatter.name={name!r} 与目录名 {os.path.basename(ROOT)!r} 不一致")
            if not re.match(r"^[a-z0-9][a-z0-9-]*$", name):
                err(f"frontmatter.name 仅允许小写字母/数字/连字符：{name!r}")
            if not desc:
                err("frontmatter.description 为空")
            elif len(desc) > 1024:
                err(f"frontmatter.description 过长（{len(desc)} > 1024）")
            meta = fm.get("metadata")
            if not isinstance(meta, dict) or not meta.get("version"):
                warn("frontmatter 未写 metadata.version")
            elif not re.match(r"^\d+\.\d+\.\d+$", meta["version"]):
                err(f"metadata.version 格式应为 x.y.z：{meta['version']!r}")

    # 2. 必填文件
    for rel in REQUIRED:
        if not os.path.isfile(os.path.join(ROOT, rel)):
            err(f"缺少必填文件：{rel}")

    # 3. 遍历 Markdown
    md_files = []
    for dirpath, _, filenames in os.walk(ROOT):
        for fn in filenames:
            if fn.lower().endswith(".md"):
                md_files.append(os.path.join(dirpath, fn))
    md_files.sort()

    for path in md_files:
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        try:
            text = read_utf8(path)
        except UnicodeDecodeError:
            err(f"[{rel}] 不是 UTF-8 编码")
            continue

        # 5. 一级标题（忽略代码块内容）
        no_fence = re.sub(r"(?ms)^```.*?^```", "", text)
        h1 = len(re.findall(r"(?m)^#\s+\S", no_fence))
        if h1 != 1:
            warn(f"[{rel}] 一级标题数量为 {h1}（建议恰好 1 个）")

        # 3. 路径引用
        for m in PATH_RE.finditer(text):
            target = m.group(1).rstrip(".")
            if not os.path.isfile(os.path.join(ROOT, target)):
                err(f"[{rel}] 引用了不存在的路径：{target}")

        # 4. Markdown 相对链接
        for m in MD_LINK_RE.finditer(text):
            target = m.group(1).strip()
            if re.match(r"^[a-z]+://", target) or target.startswith("mailto:"):
                continue
            target = target.split(" ")[0]
            base = os.path.dirname(path)
            if not os.path.isfile(os.path.normpath(os.path.join(base, target))):
                err(f"[{rel}] 链接目标不存在：{target}")

    # 输出
    print(f"技能目录：{ROOT}")
    print(f"Markdown 文件：{len(md_files)} 个；必填文件：{len(REQUIRED)} 个")
    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[FAIL] {e}")
    if errors:
        print(f"结果：失败（{len(errors)} 个错误，{len(warnings)} 个警告）")
        return 1
    print(f"结果：通过（0 个错误，{len(warnings)} 个警告）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
