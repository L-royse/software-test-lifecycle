#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把测试用例（CSV/JSON）生成带格式的 Excel 用例集 + RTM + 统计页。

用法：
    python scripts/gen_test_cases_xlsx.py --input cases.csv --output 用例集.xlsx
    python scripts/gen_test_cases_xlsx.py --input cases.json --output 用例集.xlsx --rtm rtm.csv
    python scripts/gen_test_cases_xlsx.py --input cases.csv --output 用例集.xlsx --csv-only

输入：
    cases : CSV（UTF-8，可带 BOM）或 JSON 数组，字段为中文列名（见 COLS），至少含
            「用例编号」「模块」「用例标题」，其余列缺失时留空。
    rtm   : 可选。CSV/JSON，列为 RTM_COLS；不提供时由用例的「关联需求」自动汇总生成。

依赖：openpyxl。未安装时自动降级为输出同名 .csv（用例集 + _rtm.csv）。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from collections import OrderedDict

# ---------------------------------------------------------------------------
# 列定义（与 assets/templates/test-case.md 保持一致）
# ---------------------------------------------------------------------------
COLS = [
    "用例编号", "模块", "子功能/场景", "用例标题", "用例类型", "优先级",
    "设计技术", "前置条件", "测试步骤", "预期结果", "关联需求", "关联风险",
    "自动化", "执行结果", "缺陷编号", "备注",
]
REQUIRED = ["用例编号", "模块", "用例标题"]

RTM_COLS = ["需求编号", "需求描述", "风险等级", "用例编号", "用例数", "执行结果", "缺陷编号"]

# 列宽（字符数）
COL_WIDTH = {
    "用例编号": 18, "模块": 12, "子功能/场景": 16, "用例标题": 34, "用例类型": 10,
    "优先级": 8, "设计技术": 14, "前置条件": 30, "测试步骤": 44, "预期结果": 44,
    "关联需求": 16, "关联风险": 10, "自动化": 10, "执行结果": 10, "缺陷编号": 12, "备注": 20,
}
WRAP_COLS = {"用例标题", "前置条件", "测试步骤", "预期结果", "备注"}

# 下拉选项（注意 Excel 数据验证字符串总长 < 255）
VALIDATION = {
    "用例类型": ["正向", "逆向", "边界", "异常", "安全", "性能", "兼容", "其他"],
    "优先级": ["P0", "P1", "P2", "P3"],
    "设计技术": ["等价类", "边界值", "判定表", "因果图", "状态迁移", "场景法",
                 "正交/组合", "错误推测", "探索式", "其他"],
    "自动化": ["是", "否", "计划中"],
    "执行结果": ["未执行", "通过", "失败", "阻塞", "跳过"],
}

HEADER_FILL = "1F4E78"
HEADER_FONT = "FFFFFF"


# ---------------------------------------------------------------------------
# 读取
# ---------------------------------------------------------------------------
def load_records(path: str):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        with open(path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("JSON 输入必须是对象数组")
        return [dict(r) for r in data]
    # CSV
    last_err = None
    for enc in ("utf-8-sig", "gbk"):
        try:
            with open(path, "r", encoding=enc, newline="") as f:
                return [dict(r) for r in csv.DictReader(f)]
        except UnicodeDecodeError as e:  # 尝试 GBK
            last_err = e
    raise last_err  # type: ignore[misc]


def normalize_cases(rows):
    cases = []
    seen = {}
    for i, r in enumerate(rows, 1):
        r = {(k or "").strip(): ("" if v is None else str(v).strip()) for k, v in r.items()}
        missing_req = [c for c in REQUIRED if not r.get(c)]
        if missing_req:
            raise ValueError(f"第 {i} 条用例缺少必填列：{', '.join(missing_req)}")
        case = OrderedDict((c, r.get(c, "")) for c in COLS)
        if not case["执行结果"]:
            case["执行结果"] = "未执行"
        cid = case["用例编号"]
        if cid in seen:
            raise ValueError(f"用例编号重复：{cid}（第 {seen[cid]} 条与第 {i} 条）")
        seen[cid] = i
        cases.append(case)
    return cases


def _split_refs(s: str):
    for ch in (";", "；", ",", "，", "、", "/", "|"):
        s = s.replace(ch, ",")
    return [x.strip() for x in s.split(",") if x.strip()]


def build_rtm(cases, rtm_rows=None):
    """返回 (rows, auto_generated)。rows 的键为 RTM_COLS。"""
    if rtm_rows:
        out = []
        for r in rtm_rows:
            r = {(k or "").strip(): ("" if v is None else str(v).strip()) for k, v in r.items()}
            out.append(OrderedDict((c, r.get(c, "")) for c in RTM_COLS))
        return out, False

    # 由用例「关联需求」自动汇总
    order = []
    info = {}
    for c in cases:
        for req in _split_refs(c["关联需求"]):
            if req not in info:
                info[req] = {"用例编号": [], "n": 0, "结果": set(), "缺陷": set()}
                order.append(req)
            d = info[req]
            d["用例编号"].append(c["用例编号"])
            d["n"] += 1
            if c["执行结果"]:
                d["结果"].add(c["执行结果"])
            if c["缺陷编号"]:
                d["缺陷"].add(c["缺陷编号"])

    def agg_result(results):
        for k in ("失败", "阻塞", "未执行"):
            if k in results:
                return k
        if results and results <= {"通过"}:
            return "通过"
        if "跳过" in results:
            return "跳过"
        return ""

    rows = []
    for req in order:
        d = info[req]
        rows.append(OrderedDict([
            ("需求编号", req), ("需求描述", ""), ("风险等级", ""),
            ("用例编号", ", ".join(d["用例编号"])), ("用例数", str(d["n"])),
            ("执行结果", agg_result(d["结果"])), ("缺陷编号", ", ".join(sorted(d["缺陷"]))),
        ]))
    return rows, True


# ---------------------------------------------------------------------------
# 降级：写 CSV
# ---------------------------------------------------------------------------
def write_csv_outputs(cases, rtm_rows, output_path):
    base, _ = os.path.splitext(output_path)
    cases_csv = base + ".csv"
    rtm_csv = base + "_rtm.csv"
    with open(cases_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(cases)
    with open(rtm_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RTM_COLS)
        w.writeheader()
        w.writerows(rtm_rows)
    return cases_csv, rtm_csv


# ---------------------------------------------------------------------------
# openpyxl 输出
# ---------------------------------------------------------------------------
def _fill(hex_color):
    from openpyxl.styles import PatternFill
    return PatternFill("solid", start_color=hex_color, end_color=hex_color)


def _write_sheet(ws, cols, rows, col_width=None, wrap_cols=None, validations=None):
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    col_width = col_width or {}
    wrap_cols = wrap_cols or set()

    # 表头
    for j, name in enumerate(cols, 1):
        cell = ws.cell(row=1, column=j, value=name)
        cell.font = Font(bold=True, color=HEADER_FONT)
        cell.fill = PatternFill("solid", start_color=HEADER_FILL, end_color=HEADER_FILL)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 24

    # 数据
    for i, rec in enumerate(rows, 2):
        for j, name in enumerate(cols, 1):
            v = rec.get(name, "")
            cell = ws.cell(row=i, column=j, value=v)
            cell.font = Font(name="Microsoft YaHei", size=10)
            wrap = name in wrap_cols
            cell.alignment = Alignment(vertical="top", wrap_text=wrap)

    # 列宽 / 冻结 / 筛选
    for j, name in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(j)].width = col_width.get(name, 14)
    ws.freeze_panes = "A2"
    last_col = get_column_letter(len(cols))
    ws.auto_filter.ref = f"A1:{last_col}{max(len(rows) + 1, 2)}"

    # 数据验证（下拉）
    if validations:
        for name, options in validations.items():
            if name not in cols:
                continue
            letter = get_column_letter(cols.index(name) + 1)
            dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True)
            dv.error = "请从下拉列表中选择"
            dv.errorTitle = "输入无效"
            dv.prompt = "请选择：" + "/".join(options)
            dv.promptTitle = name
            ws.add_data_validation(dv)
            dv.add(f"{letter}2:{letter}{max(len(rows) + 1000, 2)}")


def _conditional_formatting(ws, cols, n_rows):
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.utils import get_column_letter

    def col_letter(name):
        return get_column_letter(cols.index(name) + 1)

    last = max(n_rows + 1, 2)
    if "优先级" in cols:
        L = col_letter("优先级")
        rng = f"{L}2:{L}{last}"
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"P0"'], fill=_fill("FFC7CE"), font=None))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"P1"'], fill=_fill("FFEB9C")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"P2"'], fill=_fill("C6EFCE")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"P3"'], fill=_fill("E7E6E6")))
    if "执行结果" in cols:
        L = col_letter("执行结果")
        rng = f"{L}2:{L}{last}"
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"失败"'], fill=_fill("FFC7CE")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"通过"'], fill=_fill("C6EFCE")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"阻塞"'], fill=_fill("F8CBAD")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"跳过"'], fill=_fill("E7E6E6")))


def _write_stats(wb, sheet_name, cases, n_cases):
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    ws = wb.create_sheet("统计")
    title_font = Font(bold=True, size=12)
    hdr_font = Font(bold=True, color=HEADER_FONT)
    hdr_fill = PatternFill("solid", start_color=HEADER_FILL, end_color=HEADER_FILL)
    q = "'" + sheet_name.replace("'", "''") + "'"
    # 列字母由 COLS 推导，避免调整列顺序后统计公式静默算错
    P = get_column_letter(COLS.index("优先级") + 1)
    R = get_column_letter(COLS.index("执行结果") + 1)
    M = get_column_letter(COLS.index("模块") + 1)

    ws["A1"] = "测试用例统计（公式自动计算，口径：通过率 = 通过 ÷ (通过+失败+阻塞)，跳过与未执行不计入分母）"
    ws["A1"].font = title_font
    ws.freeze_panes = "A3"

    # --- 按优先级 ---
    start = 3
    headers = ["优先级", "用例数", "通过", "失败", "阻塞", "跳过", "未执行", "通过率"]
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=start, column=j, value=h)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="center", vertical="center")

    prios = ["P0", "P1", "P2", "P3"]
    for i, p in enumerate(prios, start + 1):
        ws.cell(row=i, column=1, value=p).font = Font(name="Microsoft YaHei")
        ws.cell(row=i, column=2, value=f'=COUNTIF({q}!${P}:${P},$A{i})')
        ws.cell(row=i, column=3, value=f'=COUNTIFS({q}!${P}:${P},$A{i},{q}!${R}:${R},"通过")')
        ws.cell(row=i, column=4, value=f'=COUNTIFS({q}!${P}:${P},$A{i},{q}!${R}:${R},"失败")')
        ws.cell(row=i, column=5, value=f'=COUNTIFS({q}!${P}:${P},$A{i},{q}!${R}:${R},"阻塞")')
        ws.cell(row=i, column=6, value=f'=COUNTIFS({q}!${P}:${P},$A{i},{q}!${R}:${R},"跳过")')
        ws.cell(row=i, column=7, value=f'=COUNTIFS({q}!${P}:${P},$A{i},{q}!${R}:${R},"未执行")')
        ws.cell(row=i, column=8, value=f'=IFERROR(C{i}/(C{i}+D{i}+E{i}),"-")')
        ws.cell(row=i, column=8).number_format = "0.0%"

    total_row = start + 1 + len(prios)
    ws.cell(row=total_row, column=1, value="合计").font = Font(bold=True)
    for col in range(2, 8):
        L = get_column_letter(col)
        ws.cell(row=total_row, column=col, value=f"=SUM({L}{start + 1}:{L}{total_row - 1})")
    ws.cell(row=total_row, column=8, value=f'=IFERROR(C{total_row}/(C{total_row}+D{total_row}+E{total_row}),"-")')
    ws.cell(row=total_row, column=8).number_format = "0.0%"

    # --- 按模块 ---
    m_start = total_row + 3
    ws.cell(row=m_start - 1, column=1, value="按模块").font = title_font
    m_headers = ["模块", "用例数", "通过", "失败", "阻塞", "通过率"]
    for j, h in enumerate(m_headers, 1):
        c = ws.cell(row=m_start, column=j, value=h)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="center", vertical="center")

    modules = []
    for c in cases:
        m = c.get("模块", "") or "（未填写）"
        if m not in modules:
            modules.append(m)
    for i, m in enumerate(modules, m_start + 1):
        ws.cell(row=i, column=1, value=m)
        ws.cell(row=i, column=2, value=f'=COUNTIF({q}!${M}:${M},$A{i})')
        ws.cell(row=i, column=3, value=f'=COUNTIFS({q}!${M}:${M},$A{i},{q}!${R}:${R},"通过")')
        ws.cell(row=i, column=4, value=f'=COUNTIFS({q}!${M}:${M},$A{i},{q}!${R}:${R},"失败")')
        ws.cell(row=i, column=5, value=f'=COUNTIFS({q}!${M}:${M},$A{i},{q}!${R}:${R},"阻塞")')
        ws.cell(row=i, column=6, value=f'=IFERROR(C{i}/(C{i}+D{i}+E{i}),"-")')
        ws.cell(row=i, column=6).number_format = "0.0%"

    for j, w in enumerate([16, 12, 10, 10, 10, 10, 10, 12], 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    return ws


def validate_sheet_name(name: str):
    """Excel 工作表名：1-31 字符，不能含 \\ / ? * [ ] :"""
    if not name or len(name) > 31:
        raise ValueError(f"工作表名长度须为 1-31 个字符：{name!r}")
    bad = [ch for ch in "\\/?*[]:" if ch in name]
    if bad:
        raise ValueError(f"工作表名不能包含字符 {' '.join(bad)}：{name!r}")


def write_xlsx(cases, rtm_rows, output_path, rtm_auto=True, sheet_name="用例集"):
    from openpyxl import Workbook

    validate_sheet_name(sheet_name)
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    _write_sheet(ws, COLS, cases, COL_WIDTH, WRAP_COLS, VALIDATION)
    _conditional_formatting(ws, COLS, len(cases))

    ws2 = wb.create_sheet("RTM")
    _write_sheet(ws2, RTM_COLS, rtm_rows,
                 {"需求编号": 16, "需求描述": 36, "风险等级": 10, "用例编号": 46,
                  "用例数": 10, "执行结果": 12, "缺陷编号": 20},
                 {"需求描述", "用例编号"})
    if rtm_auto and rtm_rows:
        ws2.cell(row=len(rtm_rows) + 3, column=1,
                 value="注：本表由用例的「关联需求」自动汇总；需求描述/风险等级可手工补充，或使用 --rtm 传入完整 RTM。")

    _write_stats(wb, sheet_name, cases, len(cases))
    wb.save(output_path)


# ---------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description="生成带格式的测试用例 Excel（含 RTM 与统计）")
    ap.add_argument("--input", required=True, help="用例文件：CSV 或 JSON")
    ap.add_argument("--output", required=True, help="输出 xlsx 路径")
    ap.add_argument("--rtm", help="可选：RTM 文件（CSV/JSON），不传则由用例自动汇总")
    ap.add_argument("--sheet-name", default="用例集", help="用例工作表名，默认「用例集」")
    ap.add_argument("--csv-only", action="store_true", help="不生成 xlsx，直接输出 CSV")
    args = ap.parse_args(argv)

    try:
        raw = load_records(args.input)
        cases = normalize_cases(raw)
        rtm_raw = load_records(args.rtm) if args.rtm else None
        rtm_rows, rtm_auto = build_rtm(cases, rtm_raw)
    except Exception as e:  # 输入错误给出可读提示
        print(f"[错误] 输入解析失败：{e}", file=sys.stderr)
        return 2

    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    if args.csv_only:
        a, b = write_csv_outputs(cases, rtm_rows, args.output)
        print(f"[CSV] 用例集：{a}；RTM：{b}")
        return 0

    try:
        validate_sheet_name(args.sheet_name)
    except ValueError as e:
        print(f"[错误] 参数无效：{e}", file=sys.stderr)
        return 2

    try:
        write_xlsx(cases, rtm_rows, args.output, rtm_auto, args.sheet_name)
        print(f"[XLSX] 已生成：{args.output}（用例 {len(cases)} 条，需求 {len(rtm_rows)} 条）")
        return 0
    except ImportError:
        a, b = write_csv_outputs(cases, rtm_rows, args.output)
        print("[警告] 未安装 openpyxl，已降级输出 CSV：")
        print(f"[CSV] 用例集：{a}；RTM：{b}")
        print("      安装 openpyxl 后重试：pip install openpyxl")
        return 0


if __name__ == "__main__":
    sys.exit(main())
