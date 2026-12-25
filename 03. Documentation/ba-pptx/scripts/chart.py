"""Refresh one native category chart in an existing BA presentation."""
import argparse
import json
import math
import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.shapes import MSO_SHAPE_TYPE


def charts(shapes):
    for shape in shapes:
        if shape.has_chart:
            yield shape
        elif shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from charts(shape.shapes)


def load_series(path):
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(payload, dict):
        raise ValueError("Dữ liệu biểu đồ cần một đối tượng JSON.")
    labels, series = payload.get("categories"), payload.get("series")
    if not isinstance(labels, list) or not labels or not all(isinstance(v, str) and v.strip() for v in labels):
        raise ValueError("categories cần các nhãn theo thứ tự hiển thị.")
    if not isinstance(series, list) or not series:
        raise ValueError("series cần ít nhất một chuỗi số liệu.")
    data = CategoryChartData()
    data.categories = labels
    for row in series:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str) or not row["name"].strip():
            raise ValueError("Mỗi chuỗi số liệu cần tên.")
        values = row.get("values")
        if not isinstance(values, list) or len(values) != len(labels):
            raise ValueError(f"Số giá trị không khớp số nhãn: {row['name']}")
        if any(v is not None and (type(v) not in (float, int) or not math.isfinite(v)) for v in values):
            raise ValueError(f"Giá trị phải là số hữu hạn hoặc null: {row['name']}")
        data.add_series(row["name"], values)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    listing = sub.add_parser("list")
    listing.add_argument("deck", type=Path)
    update = sub.add_parser("update")
    update.add_argument("deck", type=Path)
    update.add_argument("--slide", type=int, required=True)
    update.add_argument("--shape-id", type=int, required=True)
    update.add_argument("--data", type=Path, required=True)
    update.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    deck = Presentation(args.deck)
    if args.action == "list":
        for number, slide in enumerate(deck.slides, 1):
            for shape in charts(slide.shapes):
                print(f"{number}\t{shape.shape_id}\t{shape.name}\t{shape.chart.chart_type.name}")
        return
    if not 1 <= args.slide <= len(deck.slides):
        raise ValueError("Số slide nằm ngoài phạm vi.")
    if args.output.suffix.lower() != ".pptx" or args.output.resolve() in (args.deck.resolve(), args.data.resolve()):
        raise ValueError("Chọn một tệp PPTX đầu ra riêng.")
    shape = next((s for s in charts(deck.slides[args.slide - 1].shapes) if s.shape_id == args.shape_id), None)
    if shape is None:
        raise ValueError("Chưa tìm thấy biểu đồ có shape-id này trên slide.")
    chart = shape.chart
    families = ("AREA", "BAR", "COLUMN", "LINE", "PIE", "DOUGHNUT", "RADAR")
    if len(chart.plots) != 1 or not chart.chart_type.name.startswith(families) or chart.plots[0].categories.depth > 1:
        raise ValueError("Công cụ hỗ trợ biểu đồ danh mục một tầng và một loại biểu đồ.")
    if chart.part.chart_workbook.xlsx_part is None:
        raise ValueError("Biểu đồ cần có workbook nhúng trong PowerPoint.")
    chart.replace_data(load_series(args.data))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=args.output.parent, suffix=".pptx", delete=False) as tmp:
        work = Path(tmp.name)
    try:
        deck.save(work)
        os.replace(work, args.output)
    finally:
        work.unlink(missing_ok=True)


if __name__ == "__main__":
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
