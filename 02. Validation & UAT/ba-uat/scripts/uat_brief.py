"""Editable handover minutes and a decision deck from the same UAT round."""
from collections import Counter
from textwrap import shorten

from uat_data import STATUSES, validate

STATUS_LABELS = {"NOT_RUN": "Chưa chạy", "PASS": "Đạt", "FAIL": "Lỗi", "BLOCKED": "Bị chặn"}


def items_to_review(suite):
    for case in suite["cases"]:
        if case["status"] in ("FAIL", "BLOCKED"):
            detail = f"{case['id']} · {case['actual']}"
            for field in ("build", "evidence", "issue"):
                if case.get(field):
                    detail += "\n" + case[field]
            yield case["title"], detail
    for q in suite["questions"]:
        yield q["question"], f"{q['owner']} · {q['impact']}"
    for source in validate(suite):
        yield f"{source} chưa có ca nghiệm thu", "BA phụ trách · Rà phạm vi và bổ sung ca hoặc ghi căn cứ loại trừ."


def write_minutes(suite, output):
    from docx import Document
    from docx.shared import Inches

    doc = Document()
    doc.core_properties.title = suite["title"]
    doc.sections[0].footer.paragraphs[0].text = "UAT  /  " + suite["revision"]
    doc.add_heading("Biên bản nghiệm thu", 0)
    doc.add_heading(suite["title"], 1)
    doc.add_paragraph("Phiên bản nguồn · " + suite["revision"])
    counts = Counter(c["status"] for c in suite["cases"])
    table = doc.add_table(rows=2, cols=len(STATUSES))
    table.style = "Light Shading Accent 1"
    for i, status in enumerate(STATUSES):
        table.cell(0, i).text = STATUS_LABELS[status]
        table.cell(1, i).text = str(counts[status])
    doc.add_heading("Phạm vi và kết quả từng ca", 2)
    for case in suite["cases"]:
        doc.add_heading(f"{case['id']} · {case['title']}", 3)
        doc.add_paragraph("Nguồn · " + ", ".join(case["refs"]))
        doc.add_paragraph("Kỳ vọng · " + case["expected"])
        doc.add_paragraph("Trạng thái · " + STATUS_LABELS[case["status"]])
        if case.get("actual"):
            doc.add_paragraph("Ghi nhận · " + case["actual"])
        evidence = [case[k] for k in ("tester", "date", "build", "evidence", "issue") if case.get(k)]
        if evidence:
            doc.add_paragraph("Hồ sơ lần chạy · " + " | ".join(evidence))
    doc.add_heading("Nội dung cần xử lý", 2)
    findings = list(items_to_review(suite))
    for heading, detail in findings:
        doc.add_paragraph(f"{heading}\n{detail}", style="List Bullet")
    if not findings:
        doc.add_paragraph("Chưa ghi nhận vấn đề mở trong bộ ca.")
    doc.add_heading("Quyết định của người nghiệm thu", 2)
    doc.add_paragraph("Người quyết định __________________    Ngày ______________")
    doc.add_paragraph("Kết luận và điều kiện bàn giao ______________________________________")
    doc.sections[0].top_margin = Inches(0.8)
    doc.save(output)


def write_slides(suite, output):
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
    from pptx.util import Inches, Pt

    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.33), Inches(7.5)
    deck.core_properties.title = suite["title"]
    ink, teal, muted = "13344B", "026A67", "475C67"

    def box(slide, x, y, w, h, content, size, color=ink, bold=False):
        frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        frame.word_wrap = True
        run = frame.paragraphs[0].add_run()
        run.text, run.font.size, run.font.bold = content, Pt(size), bold
        run.font.name, run.font.color.rgb = "Aptos", RGBColor.from_string(color)

    def page(title):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        box(slide, .7, .35, 12, .65, title, 30, bold=True)
        box(slide, .7, 6.92, 12, .36, shorten(suite["revision"], width=105, placeholder="…"), 12, muted)
        return slide

    counts = Counter(c["status"] for c in suite["cases"])
    summary = page("Kết quả UAT")
    box(summary, .7, 1.22, 4.8, 1.45, shorten(suite["title"], width=76, placeholder="…"), 24, teal, True)
    executed = counts["PASS"] + counts["FAIL"]
    box(summary, .7, 3.0, 4.8, 1.3, f"{executed}/{len(suite['cases'])} ca đã có kết quả đạt hoặc lỗi.", 24)
    box(summary, .7, 4.8, 4.8, 1.1, f"{counts['BLOCKED']} ca bị chặn. {len(suite['questions'])} câu hỏi còn mở.", 18, muted)
    values = CategoryChartData()
    values.categories = [STATUS_LABELS[s] for s in STATUSES]
    values.add_series("Số ca", [counts[s] for s in STATUSES])
    chart = summary.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(6), Inches(1.4), Inches(6.5), Inches(4.9), values).chart
    chart.has_legend = False
    chart.value_axis.minimum_scale = 0
    chart.value_axis.tick_labels.number_format = "0"
    chart.value_axis.major_unit = max(1, (max(counts.values()) + 3) // 4)
    series = chart.series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = RGBColor.from_string(teal)
    chart.plots[0].has_data_labels = True
    chart.plots[0].data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    summary.notes_slide.notes_text_frame.text = suite["title"] + "\n" + suite["revision"] + "\n" + "\n".join(
        f"{c['id']} · {c['status']} · {', '.join(c['refs'])}" for c in suite["cases"]
    )

    pending = list(items_to_review(suite))
    for offset in range(0, len(pending), 3):
        slide = page("Nội dung cần xử lý")
        page_items = pending[offset:offset + 3]
        for index, (name, detail) in enumerate(page_items):
            y = 1.35 + index * 1.8
            box(slide, .75, y, 11.8, .74, shorten(name, width=95, placeholder="…"), 21, teal, True)
            box(slide, .75, y + .72, 11.8, .9, shorten(detail, width=145, placeholder="…"), 16)
        slide.notes_slide.notes_text_frame.text = "\n\n".join(f"{name}\n{detail}" for name, detail in page_items)
    deck.save(output)
