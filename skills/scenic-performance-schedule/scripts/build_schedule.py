#!/usr/bin/env python3
"""Build a single-table, A4 portrait performance schedule from a grouped Excel workbook."""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from unicodedata import east_asian_width

from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.pagebreak import Break

TIME_RE = re.compile(r"(?P<s>\d{1,2}\s*[:：]\s*\d{2})\s*[-–—~～至]\s*(?P<e>\d{1,2}\s*[:：]\s*\d{2})")
STAGE_WORDS = ("舞台", "点位", "片区", "区域")
ALIASES = {
    "program": {"节目名称", "节目", "演出节目", "演出名称"},
    "time": {"演出时间", "时间", "演出时段", "演出时间段"},
    "actors": {"演出人员", "演员", "演出演员", "人员"},
}
PALETTE = ["356F68", "675A86", "98703D", "456D55", "486B82", "80665C"]
NAVY, HEADER, GRID = "1E3A5F", "EAF0F7", "D7E0E9"
TEXT, ALT = "263648", "F8FAFC"
LINE_PT, PAD_PT = 20.5, 18.0


@dataclass
class Program:
    name: str
    times: str
    actors: str
    source_row: int


@dataclass
class Stage:
    name: str
    overall: str
    programs: list[Program] = field(default_factory=list)
    source_row: int = 0
    corrections: list[str] = field(default_factory=list)


def txt(v) -> str:
    return "" if v is None else str(v).strip()


def norm(v: str) -> str:
    return re.sub(r"[\s（）()]", "", v).lower()


def find_header(ws):
    for r in range(1, min(ws.max_row, 30) + 1):
        values = [norm(txt(ws.cell(r, c).value)) for c in range(1, min(ws.max_column, 12) + 1)]
        found = {}
        for key, aliases in ALIASES.items():
            hit = next((i + 1 for i, v in enumerate(values) if v in aliases), None)
            if hit:
                found[key] = hit
        if len(found) == 3:
            return r, found["program"], found["time"], found["actors"]
    raise ValueError("未找到三列表头：节目名称、演出时间、演出人员。")


def clock_minutes(s: str) -> Optional[int]:
    m = re.fullmatch(r"\s*(\d{1,2})\s*[:：]\s*(\d{2})\s*", s)
    if not m:
        return None
    h, minute = map(int, m.groups())
    return h * 60 + minute if h <= 23 and minute <= 59 else None


def ranges(s: str):
    result = []
    for m in TIME_RE.finditer(s or ""):
        a, b = clock_minutes(m.group("s")), clock_minutes(m.group("e"))
        if a is not None and b is not None and b >= a:
            result.append((a, b, m))
    return result


def sort_time_lines(value: str, warnings: list[str], label: str) -> str:
    lines = [x.strip() for x in (value or "").splitlines() if x.strip()]
    if len(lines) < 2:
        return "\n".join(lines)
    keyed = []
    for i, line in enumerate(lines):
        found = ranges(line)
        if not found:
            warnings.append(f"{label}：第{i+1}条时间无法解析，已保留原顺序。")
            return "\n".join(lines)
        keyed.append((found[0][0], i, line))
    ordered = sorted(keyed)
    if [x[1] for x in ordered] != list(range(len(lines))):
        warnings.append(f"{label}：时间已按开始时间升序排列。")
    return "\n".join(x[2] for x in ordered)


def expand_stage(stage: Stage):
    all_ranges = [r for p in stage.programs for r in ranges(p.times)]
    if not all_ranges:
        return
    original = ranges(stage.overall)
    if not original:
        stage.corrections.append(f"{stage.name}：舞台整体时间无法解析，请人工核对：{stage.overall}")
        return
    first, last = min(x[0] for x in all_ranges), max(x[1] for x in all_ranges)
    old_start, old_end, match = original[0]
    new_start, new_end = min(first, old_start), max(last, old_end)
    if (new_start, new_end) == (old_start, old_end):
        return
    suffix = stage.overall[match.end():]
    replacement = f"{new_start//60:02d}:{new_start%60:02d}–{new_end//60:02d}:{new_end%60:02d}"
    stage.overall = stage.overall[:match.start()] + replacement + suffix
    stage.corrections.append(f"{stage.name}：整体时间由 {match.group(0)} 调整为 {replacement}，以覆盖节目明细。")


def parse_source(path: Path, sheet_name: Optional[str] = None):
    wb = load_workbook(path, data_only=True)
    if sheet_name:
        if sheet_name not in wb.sheetnames:
            raise ValueError(f"工作表不存在：{sheet_name}；可用工作表：{', '.join(wb.sheetnames)}")
        ws = wb[sheet_name]
    else:
        ws = wb.active
    header_row, pcol, tcol, acol = find_header(ws)

    title = next((txt(ws.cell(r, c).value) for r in range(1, header_row)
                  for c in range(1, ws.max_column + 1) if txt(ws.cell(r, c).value)), "")
    title = title or f"{path.stem} 演出排班表"

    stages, warnings = [], []
    current = None
    for r in range(header_row + 1, ws.max_row + 1):
        name, time, actors = (txt(ws.cell(r, c).value) for c in (pcol, tcol, acol))
        if not (name or time or actors):
            continue
        is_stage = bool(name and not actors and any(k in name for k in STAGE_WORDS))
        if is_stage:
            current = Stage(name=name, overall=time, source_row=r)
            stages.append(current)
            continue
        if not name:
            warnings.append(f"第{r}行有信息但缺少节目名称，未能安全归类。")
            continue
        if current is None:
            raise ValueError(f"第{r}行节目“{name}”之前没有舞台分组，请先确认源表结构。")
        sorted_times = sort_time_lines(time, warnings, f"{current.name}/{name}")
        current.programs.append(Program(name, sorted_times, actors, r))

    if not stages:
        raise ValueError("未识别到舞台分组。舞台行应包含“舞台/点位/片区/区域”等名称，演员列为空。")
    corrections = []
    for stage in stages:
        if not stage.programs:
            warnings.append(f"{stage.name} 没有识别到节目行。")
        expand_stage(stage)
        corrections.extend(stage.corrections)
    return title, stages, warnings, corrections


def width_units(s: str) -> float:
    total = 0.0
    for ch in s:
        if ch.isspace():
            total += 0.35
        elif east_asian_width(ch) in ("F", "W", "A"):
            total += 1.0
        else:
            total += 0.55
    return total


def wrapped_lines(value: str, width: float) -> int:
    if not value:
        return 1
    available = max(8.0, width - 4.0)
    count = 0
    for line in value.splitlines() or [""]:
        if not line:
            count += 1
            continue
        used, n = 0.0, 1
        for ch in line:
            u = width_units(ch)
            if used and used + u > available:
                n += 1
                used = u
            else:
                used += u
        count += n
    return max(1, count)


def row_height(program: Program, widths: dict) -> float:
    lines = max(wrapped_lines(program.name, widths["A"]),
                wrapped_lines(program.times, widths["B"]),
                wrapped_lines(program.actors, widths["C"]))
    return max(50.0, lines * LINE_PT + PAD_PT)


def font(size, bold=False, color=TEXT):
    return Font(name="微软雅黑", size=size, bold=bold, color=color)


def build_xlsx(title: str, stages: list[Stage], output: Path):
    wb = Workbook()
    ws = wb.active
    ws.title = "演出排班"
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 90
    ws.freeze_panes = "A3"

    widths = {"A": 24.0, "B": 36.0, "C": 39.0}
    for col, value in widths.items():
        ws.column_dimensions[col].width = value

    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_margins = PageMargins(left=0.22, right=0.22, top=0.24, bottom=0.24,
                                  header=0.08, footer=0.08)
    ws.print_options.horizontalCentered = True
    ws.print_title_rows = "1:2"

    ws.merge_cells("A1:C1")
    ws["A1"] = title
    ws["A1"].font = font(17, True, "FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws["A1"].border = Border(bottom=Side(style="medium", color="172F4D"))
    ws.row_dimensions[1].height = 36

    thin = Side(style="thin", color=GRID)
    medium = Side(style="medium", color="B8C7D6")
    for c, label in enumerate(("节目名称", "演出时间", "演出人员"), 1):
        cell = ws.cell(2, c, label)
        cell.font = font(10.5, True, NAVY)
        cell.fill = PatternFill("solid", fgColor=HEADER)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = Border(left=thin, right=thin, top=thin, bottom=medium)
    ws.row_dimensions[2].height = 28

    blocks = []
    r = 3
    for idx, stage in enumerate(stages):
        start = r
        color = PALETTE[idx % len(PALETTE)]
        ws.cell(r, 1, stage.name)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        ws.cell(r, 2, stage.overall)
        for c in range(1, 4):
            cell = ws.cell(r, c)
            cell.fill = PatternFill("solid", fgColor=color)
            cell.font = font(12.5 if c == 1 else 10.5, True, "FFFFFF")
            cell.alignment = Alignment(horizontal="left", vertical="center",
                                       indent=1 if c == 1 else 2, wrap_text=False)
            cell.border = Border(left=Side(style="medium", color=color) if c == 1 else thin,
                                 right=Side(style="medium", color=color) if c == 3 else thin,
                                 top=medium, bottom=thin)
        ws.row_dimensions[r].height = 34
        block_height = 34.0
        r += 1

        for p in stage.programs:
            h = row_height(p, widths)
            for c, value in enumerate((p.name, p.times, p.actors), 1):
                cell = ws.cell(r, c, value)
                cell.fill = PatternFill("solid", fgColor=("FFFFFF" if r % 2 else ALT))
                cell.font = font(10.0 if c == 1 else (9.5 if c == 2 else 9.2),
                                c == 1, TEXT if c != 3 else "34475B")
                cell.alignment = Alignment(horizontal="left", vertical="center",
                                           wrap_text=True, indent=1)
                cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
            ws.row_dimensions[r].height = h
            block_height += h
            r += 1
        blocks.append((start, block_height, stage.name))

    last = r - 1
    ws.print_area = f"A1:C{last}"
    page_capacity = 670.0
    used = 0.0
    for start, height, name in blocks:
        if used and used + height > page_capacity:
            ws.row_breaks.append(Break(id=start - 1))
            used = 0.0
        if height > page_capacity:
            print(f"[分页提示] {name} 分组本身超过单页可用高度，打印时可能跨页。")
        used += height

    ws.oddFooter.center.text = title
    ws.oddFooter.right.text = "第 &P 页 / 共 &N 页"
    ws.oddFooter.center.size = ws.oddFooter.right.size = 7
    if stages and stages[0].corrections:
        ws["B3"].comment = Comment("；".join(stages[0].corrections), "Schedule Skill")

    wb.properties.title = title
    wb.properties.subject = "单工作表、单表格；按舞台分组、节目时间纵向排列的A4竖版排班表"
    wb.properties.creator = "scenic-performance-schedule skill"
    wb.save(output)


def export_pdf(xlsx: Path, pdf: Path) -> Optional[str]:
    office = shutil.which("libreoffice") or shutil.which("soffice")
    if not office:
        return "未找到 LibreOffice，Excel 已生成；如需 PDF，请安装 LibreOffice 后重试。"
    temp = pdf.parent / (pdf.stem + "_export")
    temp.mkdir(parents=True, exist_ok=True)
    result = subprocess.run([office, "--headless", "--convert-to", "pdf",
                             "--outdir", str(temp), str(xlsx)],
                            capture_output=True, text=True, timeout=120)
    made = temp / (xlsx.stem + ".pdf")
    if not made.exists():
        return result.stderr or result.stdout or "PDF 导出失败。"
    shutil.copy2(made, pdf)
    return None


def main():
    ap = argparse.ArgumentParser(description="生成单表、A4竖版景区演出排班 Excel。")
    ap.add_argument("input", type=Path, help="源 Excel 文件")
    ap.add_argument("-o", "--output", type=Path, help="输出 Excel 路径")
    ap.add_argument("--sheet", help="源工作表名称，默认活动工作表")
    ap.add_argument("--title", help="覆盖输出标题")
    ap.add_argument("--pdf", action="store_true", help="同时导出 PDF（需要 LibreOffice）")
    args = ap.parse_args()
    if not args.input.exists():
        ap.error(f"找不到输入文件：{args.input}")
    output = args.output or args.input.with_name(args.input.stem + "_排版版.xlsx")
    if output.resolve() == args.input.resolve():
        ap.error("输出文件不能覆盖源文件。")

    title, stages, warnings, corrections = parse_source(args.input, args.sheet)
    if args.title:
        title = args.title
    build_xlsx(title, stages, output)

    program_count = sum(len(s.programs) for s in stages)
    print(f"Excel 已生成：{output}")
    print(f"工作表：1；排班表：1；舞台：{len(stages)}；节目：{program_count}")
    for item in warnings + corrections:
        print(f"[检查/修正] {item}")

    if args.pdf:
        pdf = output.with_suffix(".pdf")
        error = export_pdf(output, pdf)
        print(f"PDF 已生成：{pdf}" if error is None else f"[PDF提示] {error}")


if __name__ == "__main__":
    main()
