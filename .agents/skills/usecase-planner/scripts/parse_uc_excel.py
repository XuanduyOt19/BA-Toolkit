#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bước 1 của skill usecase-planner:
Đọc file Excel danh sách Use Case & Transaction (chuẩn TKCS: STT, Chức năng, Đối tượng, Transaction, Mô tả...)
và xuất ra:
1. uc_parsed.json: Dữ liệu cây phân cấp Nhóm -> Use Case -> Transactions.
2. uc_summary.md: Bản tóm tắt gọn theo nhóm chức năng để AI phân tích và lập kịch bản thao tác.
Hỗ trợ lọc theo --sheet, --group, --actor để tập trung vào từng phân hệ hoặc vai trò cụ thể.
"""

import os
import re
import sys
import json
import argparse
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("Thiếu thư viện openpyxl. Vui lòng cài đặt: pip install openpyxl")

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def clean_str(val):
    if val is None:
        return ""
    return re.sub(r"[ \t]+", " ", str(val).strip())


def find_header_row(ws):
    """Nhận diện tiêu đề qua tên chức năng và cột giao dịch."""
    for row in ws.iter_rows():
        cols = {}
        for cell in row:
            label = clean_str(cell.value).casefold()
            if label in ("mã uc", "mã use case"):
                key = "uc_code"
            elif label == "mã":
                key = "code"
            elif label == "stt":
                key = "stt"
            elif "transaction" in label or "luồng" in label:
                key = "transaction"
            elif "chức năng" in label or "use case" in label or "tên uc" in label:
                key = "name"
            elif "đối tượng" in label or "actor" in label or "tác nhân" in label:
                key = "actor"
            elif "mô tả" in label or "description" in label:
                key = "desc"
            elif "độ phức tạp" in label:
                key = "complexity"
            else:
                continue
            cols[key] = cell.column
        if "name" in cols and "transaction" in cols:
            return row[0].row, cols
    raise ValueError(f"Sheet {ws.title!r}: cần cột Chức năng/Tên UC và Transaction/Luồng.")


def parse_excel_usecases(xlsx_path, sheet_name=None, group_filter=None, actor_filter=None):
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    if sheet_name and sheet_name not in wb.sheetnames:
        wb.close()
        raise ValueError(f"Không tìm thấy sheet {sheet_name!r}.")
    ws = wb[sheet_name] if sheet_name else wb.worksheets[0]

    try:
        header_row, cols = find_header_row(ws)
    except ValueError:
        wb.close()
        raise

    groups = []
    current_hierarchy = {}
    current_group_obj = None
    current_uc = None

    def value(row, key):
        return clean_str(row[cols[key] - 1]) if key in cols else ""

    for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
        uc_code = value(row, "uc_code")
        ordinal = value(row, "stt")
        stt = uc_code or value(row, "code") or ordinal
        name, actor, tx = value(row, "name"), value(row, "actor"), value(row, "transaction")
        desc, comp = value(row, "desc"), value(row, "complexity")

        if not any([stt, name, actor, tx, desc]):
            continue

        # Dòng nhóm phân hệ (stt không phải số thuần túy, ví dụ C, C.I, C.I.1)
        is_uc = stt.isdigit() or bool(re.fullmatch(r"UC[-_.]?[A-Z0-9]+(?:[-_.][A-Z0-9]+)*", stt, re.I))
        if uc_code and (tx or actor or ordinal.isdigit()):
            is_uc = True
        if stt and not is_uc:
            level = stt.count(".") + 1
            current_hierarchy[level] = f"{stt} - {name}" if name else stt
            # Xóa các cấp con cũ hơn
            for k in list(current_hierarchy.keys()):
                if k > level:
                    del current_hierarchy[k]

            current_group_obj = {
                "code": stt,
                "name": name,
                "path": " > ".join(current_hierarchy[k] for k in sorted(current_hierarchy.keys())),
                "usecases": [],
            }
            groups.append(current_group_obj)
            current_uc = None
            continue

        # Dòng Use Case mới (stt là số hoặc có tên chức năng mới mà không có tx ở dòng chính)
        if is_uc or (name and not tx):
            if current_group_obj is None:
                current_group_obj = {"code": "G1", "name": "Danh sách Use Case", "path": "Danh sách Use Case", "usecases": []}
                groups.append(current_group_obj)

            current_uc = {
                "stt": stt or str(len(current_group_obj["usecases"]) + 1),
                "name": name,
                "actor": actor,
                "desc": desc,
                "complexity": comp,
                "transactions": [],
            }
            if tx:
                current_uc["transactions"].append(tx)
            current_group_obj["usecases"].append(current_uc)
            continue

        # Dòng Transaction thuộc UC hiện tại
        if tx and current_uc is not None:
            current_uc["transactions"].append(tx)

    # Lọc theo group / actor nếu có yêu cầu
    filtered_groups = []
    g_kw = group_filter.lower() if group_filter else ""
    a_kw = actor_filter.lower() if actor_filter else ""

    for g in groups:
        if not g["usecases"]:
            continue
        if g_kw and g_kw not in g["code"].lower() and g_kw not in g["name"].lower() and g_kw not in g["path"].lower():
            continue
        ucs = g["usecases"]
        if a_kw:
            ucs = [u for u in ucs if a_kw in u["actor"].lower()]
        if ucs:
            filtered_groups.append({**g, "usecases": ucs})

    total_uc = sum(len(g["usecases"]) for g in filtered_groups)
    total_tx = sum(len(u["transactions"]) for g in filtered_groups for u in g["usecases"])

    wb.close()
    return {
        "source_file": str(Path(xlsx_path).resolve()),
        "sheet": ws.title,
        "total_groups": len(filtered_groups),
        "total_usecases": total_uc,
        "total_transactions": total_tx,
        "groups": filtered_groups,
    }


def write_summary_md(parsed_data, md_path):
    lines = [
        f"# Tóm tắt Danh sách Use Case: {Path(parsed_data['source_file']).name}",
        f"- **Sheet:** `{parsed_data['sheet']}`",
        f"- **Tổng số:** {parsed_data['total_groups']} nhóm | {parsed_data['total_usecases']} Use Cases | {parsed_data['total_transactions']} Transactions\n",
    ]
    for g in parsed_data["groups"]:
        lines.append(f"## [{g['code']}] {g['name']}")
        lines.append(f"*Đường dẫn nhóm: {g['path']}*\n")
        for u in g["usecases"]:
            actor_txt = f" ({u['actor']})" if u["actor"] else ""
            desc_txt = f" — {u['desc']}" if u["desc"] else ""
            uc_label = u['stt'] if u['stt'].upper().startswith('UC') else f"UC {u['stt']}"
            lines.append(f"- **{uc_label}: {u['name']}**{actor_txt}{desc_txt}")
            for t_idx, tx in enumerate(u["transactions"], start=1):
                tx_oneline = tx.replace("\n", " ")
                lines.append(f"  {t_idx}. {tx_oneline}")
        lines.append("")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description="Phân tích file Excel Use Case & Transaction ra JSON/Markdown")
    parser.add_argument("--input", required=True, help="Đường dẫn file Excel (.xlsx)")
    parser.add_argument("--output-dir", default="temp_uc_parsed", help="Thư mục lưu uc_parsed.json và uc_summary.md")
    parser.add_argument("--sheet", default=None, help="Tên sheet cần đọc (mặc định: sheet đầu tiên)")
    parser.add_argument("--group", default=None, help="Lọc theo mã hoặc tên nhóm (vd: 'C.I.4' hoặc 'Hỏi đáp')")
    parser.add_argument("--actor", default=None, help="Lọc theo đối tượng thực hiện (vd: 'Người dân' hoặc 'Admin')")

    args = parser.parse_args()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        data = parse_excel_usecases(args.input, sheet_name=args.sheet, group_filter=args.group, actor_filter=args.actor)
    except ValueError as error:
        parser.exit(2, f"{error}\n")
    json_path = out_dir / "uc_parsed.json"
    md_path = out_dir / "uc_summary.md"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    write_summary_md(data, md_path)

    print(f"-> Đã phân tích: {data['total_groups']} nhóm | {data['total_usecases']} UC | {data['total_transactions']} Transactions")
    print(f"-> JSON chi tiết: {json_path.resolve()}")
    print(f"-> Markdown tóm tắt: {md_path.resolve()}")


if __name__ == "__main__":
    main()

