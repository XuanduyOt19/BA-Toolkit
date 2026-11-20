"""Excel handoff for a UAT round. The case ID survives sorting and filtering."""
import hashlib
import json
from datetime import date, datetime
from math import ceil

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from uat_data import CASE_FIELDS, LABELS, RESULT_FIELDS, STATUSES, cell_value


def signature(suite):
    baseline = {**suite, "cases": [{key: c[key] for key in CASE_FIELDS} for c in suite["cases"]]}
    return hashlib.sha256(json.dumps(baseline, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def result_digest(result):
    values = [result.get(field, "").strip() for field in RESULT_FIELDS]
    return hashlib.sha256(json.dumps(values, ensure_ascii=False).encode()).hexdigest()


def write_row(sheet, values):
    if any(isinstance(v, str) and len(v) > 32767 for v in values):
        raise ValueError("Nội dung vượt giới hạn một ô Excel.")
    sheet.append(values)
    for cell in sheet[sheet.max_row]:
        if isinstance(cell.value, str):
            cell.data_type = "s"  # A requirement or test value may start with "=".
        cell.alignment = Alignment(vertical="top", wrap_text=True)


def format_sheet(sheet, widths):
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="164E63")
    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    sheet.row_dimensions[1].height = 32


def write_workbook(suite, output):
    book = Workbook()
    book.properties.title = suite["title"]
    book.properties.identifier = signature(suite)
    overview = book.active
    overview.title = "Tổng quan"
    cases = book.create_sheet("Ca UAT")
    keys = list(LABELS)
    widths = [20, 34, 23, 23, 36, 34, 48, 48, 11, 14, 38, 27, 18, 16, 18, 18]
    write_row(cases, list(LABELS.values()))
    baseline = book.create_sheet("_result_baseline")
    baseline.sheet_state = "hidden"
    for case in suite["cases"]:
        write_row(baseline, [case["id"], result_digest(case)])
        values = [cell_value(case, key) for key in keys]
        write_row(cases, values)
        lines = max(sum(max(1, ceil(len(s) / (w - 4))) for s in v.split("\n")) for v, w in zip(values, widths))
        cases.row_dimensions[cases.max_row].height = min(409, max(45, 17 * lines))
    format_sheet(cases, widths)
    cases.freeze_panes = "C2"
    status_col = get_column_letter(keys.index("status") + 1)
    status_range = f"{status_col}2:{status_col}{cases.max_row}"
    dropdown = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=False)
    dropdown.showErrorMessage = True
    dropdown.error = "Chọn một trạng thái trong danh sách."
    cases.add_data_validation(dropdown)
    dropdown.add(status_range)

    write_row(overview, ["Bộ UAT", suite["title"]])
    write_row(overview, ["Phiên bản nguồn", suite["revision"]])
    for status in STATUSES:
        write_row(overview, [status, None])
        row = overview.max_row
        overview.cell(row, 2, f"=COUNTIF('Ca UAT'!{status_range},A{row})")
    write_row(overview, ["Cách ghi kết quả", "Điền từ cột Trạng thái trở đi ở trang Ca UAT. Giữ mã, bước và kỳ vọng để nhập kết quả về đúng bộ ca."])
    format_sheet(overview, [24, 68])
    overview.auto_filter.ref = None
    overview.row_dimensions[overview.max_row].height = 44
    overview["D1"] = book.properties.identifier
    overview.column_dimensions["D"].hidden = True

    trace = book.create_sheet("Độ phủ")
    write_row(trace, ["Mã nguồn", "Yêu cầu hoặc tiêu chí", "Vị trí nguồn", "Ca liên quan"])
    for source in suite["sources"]:
        ids = [c["id"] for c in suite["cases"] if source["id"] in c["refs"]]
        write_row(trace, [source["id"], source["text"], source["source"], ", ".join(ids) or "Chưa có ca"])
    format_sheet(trace, [24, 68, 50, 48])
    questions = book.create_sheet("Câu hỏi")
    write_row(questions, ["Nội dung cần chốt", "Người quyết định", "Ảnh hưởng"])
    for q in suite["questions"]:
        write_row(questions, [q["question"], q["owner"], q["impact"]])
    format_sheet(questions, [74, 30, 66])
    book.save(output)


def import_results(suite, workbook):
    book = load_workbook(workbook, read_only=True, data_only=False)
    try:
        fingerprint = book["Tổng quan"]["D1"].value if "Tổng quan" in book.sheetnames else None
        if "Ca UAT" not in book.sheetnames or (fingerprint or book.properties.identifier) != signature(suite):
            raise ValueError("Workbook thuộc phiên bản bộ ca khác.")
        rows = book["Ca UAT"].iter_rows(values_only=True)
        header = next(rows, ())
        if any(header.count(label) != 1 for label in LABELS.values()):
            raise ValueError("Tên cột Ca UAT bị thiếu hoặc trùng.")
        columns = {key: header.index(label) for key, label in LABELS.items()}
        by_id = {case["id"]: case for case in suite["cases"]}
        baseline = None
        if "_result_baseline" in book.sheetnames:
            original = list(book["_result_baseline"].values)
            baseline = dict(original)
            if set(baseline) != set(by_id) or len(original) != len(by_id):
                raise ValueError("Danh mục ca ở mốc xuất Excel đã thay đổi.")
        blank = result_digest({"status": "NOT_RUN"})
        updates = {}
        conflicts = []
        seen = set()
        for row in rows:
            if all(value is None for value in row):
                continue
            key = row[columns["id"]]
            if key not in by_id or key in seen:
                raise ValueError(f"Mã ca lạ hoặc bị trùng: {key}")
            case = by_id[key]
            for field in CASE_FIELDS:
                if row[columns[field]] != cell_value(case, field):
                    raise ValueError(f"{key}: nội dung đã phát hành thay đổi tại cột {LABELS[field]}")
            incoming = {}
            for field in RESULT_FIELDS:
                value = row[columns[field]]
                if field == "date" and isinstance(value, datetime):
                    value = value.date()
                if isinstance(value, date):
                    value = value.isoformat()
                incoming[field] = str(value).strip() if value is not None else ""
            start = baseline[key] if baseline is not None else blank
            current, edited = result_digest(case), result_digest(incoming)
            if edited != start and edited != current:
                if current == start:
                    updates[key] = incoming
                else:
                    conflicts.append(key)
            seen.add(key)
        if seen != set(by_id):
            raise ValueError("Thiếu ca trong workbook: " + ", ".join(sorted(set(by_id) - seen)))
        if conflicts:
            raise ValueError("Xung đột kết quả UAT: " + ", ".join(conflicts))
        for key, result in updates.items():
            by_id[key].update(result)
    finally:
        book.close()
