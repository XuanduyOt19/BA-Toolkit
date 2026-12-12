#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Helper script: Tự động tạo bộ slide đào tạo / bài giảng chuẩn sư phạm từ dữ liệu cấu hình JSON.
Cấu trúc chuẩn sư phạm gồm 7 loại trang:
1. Trang bìa khóa học (Cover Slide)
2. Mục tiêu đầu ra (Learning Outcomes theo thang Bloom)
3. Lộ trình bài giảng (Curriculum Roadmap / Mục lục phẳng 2 cột tự động co giãn)
4. Slide phân cách Module / Chuyên đề (Module Divider)
5. Các slide bài học 2 cột (Khái niệm, Sơ đồ / Ảnh minh họa, Hộp Điểm cốt lõi cần ghi nhớ - tự động chia khoảng cách chống tràn)
6. Slide Bài tập tình huống & Thực hành (Case Study / Practice)
7. Slide Tổng kết bài học & Hỏi đáp (Q&A / Closing)
Hỗ trợ nhúng Speaker Notes và xuất Kịch bản bài giảng Markdown (--export-script).
"""

import os
import sys
import json
import argparse
try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
except ImportError:
    sys.exit("Thiếu thư viện python-pptx. Vui lòng cài đặt: pip install python-pptx Pillow")

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Bảng màu chuẩn sư phạm cao cấp (Academic Pedagogical Palette)
COLOR_NAVY_DARK  = RGBColor(0x0F, 0x2A, 0x4A)   # #0F2A4A - Deep Academic Navy
COLOR_NAVY_DEEP  = RGBColor(0x0A, 0x19, 0x2F)   # #0A192F - Dark Navy Cover
COLOR_TEAL_ACC   = RGBColor(0x0D, 0x94, 0x88)   # #0D9488 - Modern Teal Accent
COLOR_TEAL_LIGHT = RGBColor(0xCC, 0xFB, 0xF1)   # #CCFBF1 - Soft Teal BG
COLOR_AMBER      = RGBColor(0xD9, 0x77, 0x06)   # #D97706 - Key Takeaway Amber
COLOR_AMBER_BG   = RGBColor(0xFE, 0xF3, 0xC7)   # #FEF3C7 - Amber Light
COLOR_CARD_BG    = RGBColor(0xF8, 0xFA, 0xFC)   # #F8FAFC - Clean slate light
COLOR_CARD_LINE  = RGBColor(0xE2, 0xE8, 0xF0)   # #E2E8F0 - Slate border
COLOR_TEXT_MAIN  = RGBColor(0x1E, 0x29, 0x3B)   # #1E293B - Charcoal text
COLOR_TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)   # #64748B - Slate gray
COLOR_WHITE      = RGBColor(0xFF, 0xFF, 0xFF)


def init_presentation():
    """Khởi tạo presentation chuẩn tỉ lệ 16:9 Full HD"""
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.50)
    return prs


def resolve_asset_path(path_str, base_dir=""):
    """Tìm đường dẫn file ảnh linh hoạt theo thư mục manifest hoặc thư mục hiện tại."""
    if not path_str:
        return ""
    if os.path.isabs(path_str) and os.path.exists(path_str):
        return path_str
    candidates = [
        path_str,
        os.path.join(base_dir, path_str) if base_dir else "",
        os.path.join("lecture_assets", os.path.basename(path_str)),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return path_str


def add_speaker_notes(slide, notes_text):
    """Nhúng ghi chú giảng viên (Speaker Notes) vào slide PowerPoint."""
    if not notes_text:
        return
    try:
        notes_slide = slide.notes_slide
        notes_slide.notes_text_frame.text = notes_text
    except Exception:
        pass


def add_header(slide, title_text, module_breadcrumb="", tag_text="BÀI GIẢNG ĐÀO TẠO"):
    """Header chuẩn hóa cho các trang nội dung bài giảng"""
    shapes = slide.shapes
    tb = shapes.add_textbox(Inches(0.60), Inches(0.36), Inches(9.50), Inches(0.46))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Arial"
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY_DARK

    if module_breadcrumb:
        tb_bc = shapes.add_textbox(Inches(0.60), Inches(0.85), Inches(9.50), Inches(0.28))
        tf_bc = tb_bc.text_frame
        tf_bc.word_wrap = True
        tf_bc.margin_left = tf_bc.margin_top = tf_bc.margin_right = tf_bc.margin_bottom = 0
        p_bc = tf_bc.paragraphs[0]
        p_bc.text = module_breadcrumb
        p_bc.font.name = "Arial"
        p_bc.font.size = Pt(10.5)
        p_bc.font.color.rgb = COLOR_TEXT_MUTED

    tag_sh = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(10.50), Inches(0.48), Inches(2.23), Inches(0.34))
    tag_sh.fill.solid()
    tag_sh.fill.fore_color.rgb = COLOR_TEAL_ACC
    tag_sh.line.fill.background()
    p_tag = tag_sh.text_frame.paragraphs[0]
    p_tag.alignment = PP_ALIGN.CENTER
    p_tag.text = tag_text
    p_tag.font.name = "Arial"
    p_tag.font.size = Pt(10)
    p_tag.font.bold = True
    p_tag.font.color.rgb = COLOR_WHITE

    bar1 = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(1.18), Inches(9.80), Inches(0.06))
    bar1.fill.solid()
    bar1.fill.fore_color.rgb = COLOR_NAVY_DARK
    bar1.line.fill.background()

    bar2 = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(10.45), Inches(1.18), Inches(2.28), Inches(0.06))
    bar2.fill.solid()
    bar2.fill.fore_color.rgb = COLOR_TEAL_ACC
    bar2.line.fill.background()


def add_footer(slide, page_num, course_name="Chương trình Đào tạo & Bồi dưỡng Kỹ năng"):
    """Footer chuẩn hóa hiển thị tên khóa học và số trang"""
    shapes = slide.shapes
    div = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(7.00), Inches(12.13), Inches(0.02))
    div.fill.solid()
    div.fill.fore_color.rgb = COLOR_CARD_LINE
    div.line.fill.background()

    tb1 = shapes.add_textbox(Inches(0.60), Inches(7.04), Inches(8.50), Inches(0.30))
    tf1 = tb1.text_frame
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
    p1 = tf1.paragraphs[0]
    p1.text = course_name
    p1.font.name = "Arial"
    p1.font.size = Pt(9)
    p1.font.color.rgb = COLOR_TEXT_MUTED

    tb2 = shapes.add_textbox(Inches(10.73), Inches(7.04), Inches(2.00), Inches(0.30))
    tf2 = tb2.text_frame
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    p2.alignment = PP_ALIGN.RIGHT
    p2.text = f"Slide {page_num}"
    p2.font.name = "Arial"
    p2.font.size = Pt(9)
    p2.font.color.rgb = COLOR_TEXT_MUTED


# ==========================================
# 1. SLIDE TRANG BÌA (Cover Slide)
# ==========================================
def build_cover_slide(prs, data):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    bg = shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = COLOR_NAVY_DARK
    bg.line.fill.background()

    strip = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.80), Inches(1.20), Inches(0.12), Inches(5.10))
    strip.fill.solid()
    strip.fill.fore_color.rgb = COLOR_TEAL_ACC
    strip.line.fill.background()

    tag_box = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.20), Inches(1.20), Inches(4.70), Inches(0.40))
    tag_box.adjustments[0] = 0.15
    tag_box.fill.solid()
    tag_box.fill.fore_color.rgb = COLOR_TEAL_ACC
    tag_box.line.fill.background()
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = False
    p_tag = tf_tag.paragraphs[0]
    p_tag.text = data.get("badge", "CHƯƠNG TRÌNH TẬP HUẤN & BỒI DƯỠNG").upper()
    p_tag.alignment = PP_ALIGN.CENTER
    p_tag.font.name = "Arial"
    p_tag.font.size = Pt(11)
    p_tag.font.bold = True
    p_tag.font.color.rgb = COLOR_WHITE

    tb_title = shapes.add_textbox(Inches(1.20), Inches(1.85), Inches(11.00), Inches(2.20))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = data.get("title", "TÀI LIỆU BÀI GIẢNG ĐÀO TẠO CHUYÊN SÂU")
    p_title.font.name = "Arial"
    p_title.font.size = Pt(32)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_WHITE

    sub = data.get("subtitle", "")
    if sub:
        p_sub = tf_title.add_paragraph()
        p_sub.text = sub
        p_sub.font.name = "Arial"
        p_sub.font.size = Pt(16)
        p_sub.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
        p_sub.space_before = Pt(12)

    info_y = Inches(4.70)
    infos = [
        ("BÁO CÁO VIÊN / GIẢNG VIÊN", data.get("speaker", "Ban Giảng viên Chuyên môn")),
        ("ĐƠN VỊ TỔ CHỨC", data.get("organization", "Trung tâm Đào tạo & Bồi dưỡng Nghiệp vụ")),
        ("THỜI GIAN / ĐỊA ĐIỂM", data.get("time_venue", "")),
    ]
    for i, (label, val) in enumerate(infos):
        ix = Inches(1.20) + i * Inches(3.80)
        c = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, ix, info_y, Inches(3.60), Inches(1.30))
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
        c.line.color.rgb = RGBColor(0x33, 0x4E, 0x68)
        c.line.width = Pt(1)

        tb = shapes.add_textbox(ix + Inches(0.20), info_y + Inches(0.18), Inches(3.20), Inches(0.95))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = label
        p1.font.name = "Arial"
        p1.font.size = Pt(9.5)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_TEAL_ACC

        p2 = tf.add_paragraph()
        p2.text = val
        p2.font.name = "Arial"
        p2.font.size = Pt(12)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_WHITE
        p2.space_before = Pt(4)

    add_speaker_notes(slide, data.get("speaker_notes", ""))


# ==========================================
# 2. SLIDE MỤC TIÊU ĐÀO TẠO (Learning Outcomes)
# ==========================================
def build_learning_outcomes_slide(prs, data, page_num, course_name, first_index=0):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    title = data.get("title", "Mục tiêu bài giảng & Chuẩn đầu ra")
    sub = data.get("subtitle", "Khung năng lực theo thang nhận thức Bloom (Hiểu - Vận dụng - Phân tích)")
    add_header(slide, title, sub)
    add_footer(slide, page_num, course_name)

    outcomes = data.get("outcomes", [])
    card_w = Inches(3.80)
    spacing = Inches(0.36)

    colors_header = [COLOR_TEAL_ACC, COLOR_NAVY_DARK, COLOR_AMBER]
    labels_level = [
        "MỨC ĐỘ 1: NHẬN BIẾT & HIỂU",
        "MỨC ĐỘ 2: VẬN DỤNG & THỰC HÀNH",
        "MỨC ĐỘ 3: PHÂN TÍCH & GIẢI QUYẾT",
    ]

    for idx, item in enumerate(outcomes[:3]):
        cx = Inches(0.60) + idx * (card_w + spacing)
        card = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(1.48), card_w, Inches(4.30))
        card.adjustments[0] = 0.04
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_CARD_BG
        card.line.color.rgb = COLOR_CARD_LINE
        card.line.width = Pt(1)

        c_hdr = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(1.48), card_w, Inches(0.70))
        c_hdr.adjustments[0] = 0.12
        c_hdr.fill.solid()
        c_hdr.fill.fore_color.rgb = colors_header[idx % 3]
        c_hdr.line.fill.background()
        tf_h = c_hdr.text_frame
        p_h = tf_h.paragraphs[0]
        p_h.alignment = PP_ALIGN.CENTER
        number = first_index + idx
        default_level = labels_level[number] if number < len(labels_level) else f"MỤC TIÊU {number + 1}"
        p_h.text = item.get("level", default_level)
        p_h.font.name = "Arial"
        p_h.font.size = Pt(11)
        p_h.font.bold = True
        p_h.font.color.rgb = COLOR_WHITE

        tb = shapes.add_textbox(cx + Inches(0.25), Inches(2.35), card_w - Inches(0.50), Inches(3.20))
        tf = tb.text_frame
        tf.word_wrap = True
        p_t = tf.paragraphs[0]
        p_t.text = item.get("title", f"Mục tiêu {number+1}")
        p_t.font.name = "Arial"
        p_t.font.size = Pt(13)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_NAVY_DARK

        for bullet in item.get("points", []):
            p_b = tf.add_paragraph()
            p_b.text = f"•  {bullet}"
            p_b.font.name = "Arial"
            p_b.font.size = Pt(11)
            p_b.font.color.rgb = COLOR_TEXT_MAIN
            p_b.space_before = Pt(8)

    target_aud = data.get("target_audience", "")
    if target_aud:
        aud_box = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(6.00), Inches(12.13), Inches(0.80))
        aud_box.fill.solid()
        aud_box.fill.fore_color.rgb = RGBColor(0xEE, 0xF2, 0xF6)
        aud_box.line.color.rgb = COLOR_CARD_LINE
        aud_box.line.width = Pt(1)

        vbar = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(6.00), Inches(0.08), Inches(0.80))
        vbar.fill.solid()
        vbar.fill.fore_color.rgb = COLOR_TEAL_ACC
        vbar.line.fill.background()

        tb_aud = shapes.add_textbox(Inches(0.85), Inches(6.12), Inches(11.70), Inches(0.56))
        tf_aud = tb_aud.text_frame
        tf_aud.word_wrap = True
        p = tf_aud.paragraphs[0]
        r1 = p.add_run()
        r1.text = "ĐỐI TƯỢNG HỌC VIÊN: "
        r1.font.name = "Arial"
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_NAVY_DARK

        r2 = p.add_run()
        r2.text = target_aud
        r2.font.name = "Arial"
        r2.font.size = Pt(11)
        r2.font.color.rgb = COLOR_TEXT_MAIN

    add_speaker_notes(slide, data.get("speaker_notes", ""))


# ==========================================
# 3. SLIDE LỘ TRÌNH ĐÀO TẠO (Curriculum Roadmap)
# ==========================================
def build_curriculum_roadmap_slide(prs, data, page_num, course_name):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    title = data.get("title", "Lộ trình đào tạo & Phân phối chương trình")
    sub = data.get("subtitle", "Cấu trúc bài học phân bổ theo các chuyên đề cốt lõi")
    add_header(slide, title, sub)
    add_footer(slide, page_num, course_name)

    modules = data.get("modules", [])
    mid = (len(modules) + 1) // 2
    col1 = modules[:mid]
    col2 = modules[mid:]

    card_w = Inches(5.95)
    max_rows = max(len(col1), len(col2), 1)
    avail_h = Inches(5.35)
    step_y = min(Inches(0.96), avail_h / max_rows)
    card_h = min(Inches(0.86), step_y - Inches(0.08))
    y_start = Inches(1.48)

    for col_idx, col_items in enumerate([col1, col2]):
        lx = Inches(0.60) if col_idx == 0 else Inches(6.78)
        for idx, mod in enumerate(col_items):
            ty = y_start + idx * step_y
            num_idx = mod.get("index", idx + 1 if col_idx == 0 else mid + idx + 1)

            card = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, lx, ty, card_w, card_h)
            card.fill.solid()
            card.fill.fore_color.rgb = COLOR_CARD_BG
            card.line.color.rgb = COLOR_CARD_LINE
            card.line.width = Pt(1)

            bar = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, lx, ty, Inches(0.09), card_h)
            bar.fill.solid()
            bar.fill.fore_color.rgb = COLOR_TEAL_ACC if col_idx == 0 else COLOR_NAVY_DARK
            bar.line.fill.background()

            badge_h = min(Inches(0.50), card_h - Inches(0.16))
            badge_y = ty + (card_h - badge_h) / 2
            badge = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, lx + Inches(0.18), badge_y, Inches(0.50), badge_h)
            badge.fill.solid()
            badge.fill.fore_color.rgb = COLOR_NAVY_DARK
            badge.line.fill.background()
            tf_b = badge.text_frame
            tf_b.word_wrap = False
            tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
            p_b = tf_b.paragraphs[0]
            p_b.alignment = PP_ALIGN.CENTER
            p_b.text = f"{int(num_idx):02d}" if str(num_idx).isdigit() else str(num_idx)
            p_b.font.name = "Arial"
            p_b.font.size = Pt(12)
            p_b.font.bold = True
            p_b.font.color.rgb = COLOR_WHITE

            tb = shapes.add_textbox(lx + Inches(0.80), ty + Inches(0.06), card_w - Inches(0.95), card_h - Inches(0.12))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p1 = tf.paragraphs[0]
            p1.text = mod.get("title", f"Chuyên đề {num_idx}")
            p1.font.name = "Arial"
            p1.font.size = Pt(11.5)
            p1.font.bold = True
            p1.font.color.rgb = COLOR_NAVY_DARK

            p2 = tf.add_paragraph()
            p2.text = mod.get("desc", "")
            p2.font.name = "Arial"
            p2.font.size = Pt(10)
            p2.font.color.rgb = COLOR_TEXT_MUTED

    add_speaker_notes(slide, data.get("speaker_notes", ""))


# ==========================================
# 4. SLIDE PHÂN CÁCH CHUYÊN ĐỀ (Module Divider)
# ==========================================
def build_module_divider_slide(prs, data, page_num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    bg = shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = COLOR_NAVY_DARK
    bg.line.fill.background()

    strip = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.80), Inches(1.80), Inches(0.12), Inches(3.90))
    strip.fill.solid()
    strip.fill.fore_color.rgb = COLOR_TEAL_ACC
    strip.line.fill.background()

    mod_num = data.get("index", "01")
    tb_num = shapes.add_textbox(Inches(1.20), Inches(1.70), Inches(4.00), Inches(1.00))
    tf_num = tb_num.text_frame
    p_num = tf_num.paragraphs[0]
    p_num.text = f"CHUYÊN ĐỀ {int(mod_num):02d}" if str(mod_num).isdigit() else f"CHUYÊN ĐỀ {mod_num}"
    p_num.font.name = "Arial"
    p_num.font.size = Pt(16)
    p_num.font.bold = True
    p_num.font.color.rgb = COLOR_TEAL_ACC

    tb_title = shapes.add_textbox(Inches(1.20), Inches(2.70), Inches(11.00), Inches(1.80))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = data.get("title", "TÊN CHUYÊN ĐỀ BÀI HỌC")
    p_title.font.name = "Arial"
    p_title.font.size = Pt(30)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_WHITE

    desc = data.get("desc", "")
    if desc:
        p_desc = tf_title.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = "Arial"
        p_desc.font.size = Pt(14)
        p_desc.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
        p_desc.space_before = Pt(14)

    tb_p = shapes.add_textbox(Inches(11.00), Inches(6.80), Inches(1.80), Inches(0.30))
    tf_p = tb_p.text_frame
    p_f = tf_p.paragraphs[0]
    p_f.alignment = PP_ALIGN.RIGHT
    p_f.text = f"Slide {page_num}"
    p_f.font.name = "Arial"
    p_f.font.size = Pt(9)
    p_f.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)


# ==========================================
# 5. SLIDE BÀI HỌC 2 CỘT (Concept & Visual Slide)
# ==========================================
def build_lesson_concept_slide(
    prs,
    lesson_data,
    page_num,
    course_name="Chương trình Đào tạo & Bồi dưỡng Kỹ năng",
    base_dir="",
):
    """
    Tạo slide bài giảng với cấu trúc 2 cột linh hoạt và cơ chế tự động co giãn chiều cao thẻ:
    - Cột trái: Khái niệm cốt lõi, Điểm mấu chốt, Quy trình (không bao giờ tràn đè lên hộp Takeaway)
    - Cột phải: Hình ảnh / Sơ đồ / Demo trích xuất từ video
    - Đáy slide: Hộp Key Takeaway màu vàng hổ phách
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    title = lesson_data.get("title", "Nội dung bài học")
    breadcrumb = lesson_data.get("breadcrumb", "")
    key_points = lesson_data.get("key_points", [])
    raw_img = lesson_data.get("image_path", "")
    img_path = resolve_asset_path(raw_img, base_dir=base_dir)
    takeaway = lesson_data.get("takeaway", "")

    add_header(slide, title, breadcrumb)
    add_footer(slide, page_num, course_name)

    has_img = bool(img_path and os.path.exists(img_path))
    left_w = Inches(6.00) if has_img else Inches(12.13)

    num_pts = len(key_points)
    if num_pts > 0:
        avail_h = Inches(4.55) if takeaway else Inches(5.35)
        step_y = min(Inches(1.22), avail_h / num_pts)
        card_h = min(Inches(1.10), step_y - Inches(0.10))
        y_start = Inches(1.45)

        for idx, pt in enumerate(key_points):
            y_pos = y_start + idx * step_y
            if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                p_title, p_desc = pt[0], pt[1]
            elif isinstance(pt, dict):
                p_title, p_desc = pt.get("title", ""), pt.get("desc", "")
            else:
                p_title, p_desc = f"Nội dung {idx+1}", str(pt)

            card = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), y_pos, left_w, card_h)
            card.fill.solid()
            card.fill.fore_color.rgb = COLOR_CARD_BG
            card.line.color.rgb = COLOR_CARD_LINE
            card.line.width = Pt(1)

            bar = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), y_pos, Inches(0.08), card_h)
            bar.fill.solid()
            bar.fill.fore_color.rgb = COLOR_TEAL_ACC
            bar.line.fill.background()

            tb = shapes.add_textbox(Inches(0.85), y_pos + Inches(0.06), left_w - Inches(0.35), card_h - Inches(0.12))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

            p1 = tf.paragraphs[0]
            p1.text = f"{idx+1}. {p_title}"
            p1.font.name = "Arial"
            p1.font.size = Pt(12) if num_pts <= 3 else Pt(11)
            p1.font.bold = True
            p1.font.color.rgb = COLOR_NAVY_DARK

            p2 = tf.add_paragraph()
            p2.text = p_desc
            p2.font.name = "Arial"
            p2.font.size = Pt(10.5) if num_pts <= 3 else Pt(10)
            p2.font.color.rgb = COLOR_TEXT_MAIN

    if has_img:
        shapes.add_picture(img_path, Inches(6.80), Inches(1.45), Inches(5.93), Inches(4.55))

    if takeaway:
        box_y = Inches(6.15)
        box = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), box_y, Inches(12.13), Inches(0.70))
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_AMBER_BG
        box.line.color.rgb = RGBColor(0xFD, 0xE6, 0x8A)
        box.line.width = Pt(1)

        vbar = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), box_y, Inches(0.08), Inches(0.70))
        vbar.fill.solid()
        vbar.fill.fore_color.rgb = COLOR_AMBER
        vbar.line.fill.background()

        tb_tk = shapes.add_textbox(Inches(0.85), box_y + Inches(0.12), Inches(11.70), Inches(0.46))
        tf_tk = tb_tk.text_frame
        tf_tk.word_wrap = True
        tf_tk.margin_left = tf_tk.margin_top = tf_tk.margin_right = tf_tk.margin_bottom = 0
        p = tf_tk.paragraphs[0]
        r1 = p.add_run()
        r1.text = "ĐIỂM CỐT LÕI CẦN GHI NHỚ: "
        r1.font.name = "Arial"
        r1.font.size = Pt(10.5)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_AMBER

        r2 = p.add_run()
        r2.text = takeaway
        r2.font.name = "Arial"
        r2.font.size = Pt(10.5)
        r2.font.color.rgb = COLOR_NAVY_DARK

    add_speaker_notes(slide, lesson_data.get("speaker_notes", takeaway))


# ==========================================
# 6. SLIDE BÀI TẬP TÌNH HUỐNG (Case Study / Practice)
# ==========================================
def build_practice_case_slide(prs, data, page_num, course_name):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    title = data.get("title", "Bài tập thực hành & Tình huống nghiệp vụ")
    breadcrumb = data.get("breadcrumb", "Vận dụng kiến thức vào xử lý tình huống thực tiễn")
    add_header(slide, title, breadcrumb, tag_text="THỰC HÀNH / CASE STUDY")
    add_footer(slide, page_num, course_name)

    cx_left = Inches(0.60)
    cw = Inches(5.95)
    card_p = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx_left, Inches(1.48), cw, Inches(4.50))
    card_p.adjustments[0] = 0.04
    card_p.fill.solid()
    card_p.fill.fore_color.rgb = COLOR_CARD_BG
    card_p.line.color.rgb = COLOR_CARD_LINE
    card_p.line.width = Pt(1)

    hdr_p = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx_left, Inches(1.48), cw, Inches(0.65))
    hdr_p.adjustments[0] = 0.12
    hdr_p.fill.solid()
    hdr_p.fill.fore_color.rgb = COLOR_NAVY_DARK
    hdr_p.line.fill.background()
    p = hdr_p.text_frame.paragraphs[0]
    p.text = "TÌNH HUỐNG & DỮ LIỆU ĐẦU VÀO"
    p.font.name = "Arial"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    tb_p = shapes.add_textbox(cx_left + Inches(0.25), Inches(2.25), cw - Inches(0.50), Inches(3.50))
    tf_p = tb_p.text_frame
    tf_p.word_wrap = True
    p_sc = tf_p.paragraphs[0]
    p_sc.text = data.get("scenario", "Mô tả bối cảnh tình huống thực tế cần giải quyết...")
    p_sc.font.name = "Arial"
    p_sc.font.size = Pt(11.5)
    p_sc.font.color.rgb = COLOR_TEXT_MAIN

    for r in data.get("requirements", []):
        pr = tf_p.add_paragraph()
        pr.text = f"• {r}"
        pr.font.name = "Arial"
        pr.font.size = Pt(11)
        pr.font.color.rgb = COLOR_TEXT_MAIN
        pr.space_before = Pt(6)

    cx_right = Inches(6.78)
    card_s = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx_right, Inches(1.48), cw, Inches(4.50))
    card_s.adjustments[0] = 0.04
    card_s.fill.solid()
    card_s.fill.fore_color.rgb = COLOR_CARD_BG
    card_s.line.color.rgb = COLOR_CARD_LINE
    card_s.line.width = Pt(1)

    hdr_s = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx_right, Inches(1.48), cw, Inches(0.65))
    hdr_s.adjustments[0] = 0.12
    hdr_s.fill.solid()
    hdr_s.fill.fore_color.rgb = COLOR_TEAL_ACC
    hdr_s.line.fill.background()
    p_s = hdr_s.text_frame.paragraphs[0]
    p_s.text = "HƯỚNG DẪN XỬ LÝ & KẾT QUẢ ĐẦU RA"
    p_s.font.name = "Arial"
    p_s.font.size = Pt(11)
    p_s.font.bold = True
    p_s.font.color.rgb = COLOR_WHITE

    tb_s = shapes.add_textbox(cx_right + Inches(0.25), Inches(2.25), cw - Inches(0.50), Inches(3.50))
    tf_s = tb_s.text_frame
    tf_s.word_wrap = True
    for idx, st in enumerate(data.get("solution_steps", [])):
        pst = tf_s.paragraphs[0] if idx == 0 else tf_s.add_paragraph()
        pst.text = f"{idx+1}. {st}"
        pst.font.name = "Arial"
        pst.font.size = Pt(11)
        pst.font.bold = True
        pst.font.color.rgb = COLOR_NAVY_DARK
        if idx > 0:
            pst.space_before = Pt(8)

    crit = data.get("evaluation_criteria", "")
    if crit:
        box_c = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(6.12), Inches(12.13), Inches(0.72))
        box_c.fill.solid()
        box_c.fill.fore_color.rgb = COLOR_AMBER_BG
        box_c.line.color.rgb = RGBColor(0xFD, 0xE6, 0x8A)
        box_c.line.width = Pt(1)

        vbar = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(6.12), Inches(0.08), Inches(0.72))
        vbar.fill.solid()
        vbar.fill.fore_color.rgb = COLOR_AMBER
        vbar.line.fill.background()

        tb_c = shapes.add_textbox(Inches(0.85), Inches(6.22), Inches(11.70), Inches(0.50))
        tf_c = tb_c.text_frame
        tf_c.word_wrap = True
        p = tf_c.paragraphs[0]
        r1 = p.add_run()
        r1.text = "TIÊU CHUẨN ĐÁNH GIÁ ĐẠT: "
        r1.font.name = "Arial"
        r1.font.size = Pt(10.5)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_AMBER

        r2 = p.add_run()
        r2.text = crit
        r2.font.name = "Arial"
        r2.font.size = Pt(10.5)
        r2.font.color.rgb = COLOR_NAVY_DARK

    add_speaker_notes(slide, data.get("speaker_notes", ""))


# ==========================================
# 7. SLIDE TỔNG KẾT & HỎI ĐÁP (Summary & Q&A)
# ==========================================
def build_summary_qa_slide(prs, data, page_num, course_name):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    title = data.get("title", "Tổng kết khóa học & Hỏi đáp (Q&A)")
    sub = data.get("subtitle", "Ghi nhớ các giá trị cốt lõi và hướng dẫn hỗ trợ giải đáp sau khóa học")
    add_header(slide, title, sub, tag_text="TỔNG KẾT & Q&A")
    add_footer(slide, page_num, course_name)

    cx_l = Inches(0.60)
    cw = Inches(5.95)
    card_l = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx_l, Inches(1.48), cw, Inches(5.35))
    card_l.adjustments[0] = 0.04
    card_l.fill.solid()
    card_l.fill.fore_color.rgb = COLOR_CARD_BG
    card_l.line.color.rgb = COLOR_CARD_LINE
    card_l.line.width = Pt(1)

    hdr_l = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx_l, Inches(1.48), cw, Inches(0.65))
    hdr_l.adjustments[0] = 0.12
    hdr_l.fill.solid()
    hdr_l.fill.fore_color.rgb = COLOR_NAVY_DARK
    hdr_l.line.fill.background()
    p = hdr_l.text_frame.paragraphs[0]
    p.text = "TỔNG KẾT CÁC NỘI DUNG CỐT LÕI"
    p.font.name = "Arial"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    tb_l = shapes.add_textbox(cx_l + Inches(0.25), Inches(2.25), cw - Inches(0.50), Inches(4.40))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True
    for idx, pt in enumerate(data.get("summary_points", [])):
        p_pt = tf_l.paragraphs[0] if idx == 0 else tf_l.add_paragraph()
        p_pt.text = f"✔  {pt}"
        p_pt.font.name = "Arial"
        p_pt.font.size = Pt(11.5)
        p_pt.font.color.rgb = COLOR_TEXT_MAIN
        if idx > 0:
            p_pt.space_before = Pt(12)

    cx_r = Inches(6.78)
    card_r = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx_r, Inches(1.48), cw, Inches(5.35))
    card_r.adjustments[0] = 0.04
    card_r.fill.solid()
    card_r.fill.fore_color.rgb = COLOR_CARD_BG
    card_r.line.color.rgb = COLOR_CARD_LINE
    card_r.line.width = Pt(1)

    hdr_r = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx_r, Inches(1.48), cw, Inches(0.65))
    hdr_r.adjustments[0] = 0.12
    hdr_r.fill.solid()
    hdr_r.fill.fore_color.rgb = COLOR_TEAL_ACC
    hdr_r.line.fill.background()
    p_r = hdr_r.text_frame.paragraphs[0]
    p_r.text = "KÊNH HỎI ĐÁP & HỖ TRỢ KỸ THUẬT"
    p_r.font.name = "Arial"
    p_r.font.size = Pt(11)
    p_r.font.bold = True
    p_r.font.color.rgb = COLOR_WHITE

    tb_r = shapes.add_textbox(cx_r + Inches(0.25), Inches(2.25), cw - Inches(0.50), Inches(4.40))
    tf_r = tb_r.text_frame
    tf_r.word_wrap = True
    contacts = data.get("contacts", [
        "Đặt câu hỏi trực tiếp trong phần thảo luận",
        "Gửi thắc mắc qua email chuyên môn của ban giảng huấn",
        "Tra cứu tài liệu hướng dẫn bổ trợ và kho bài giảng điện tử",
    ])
    for idx, c in enumerate(contacts):
        p_c = tf_r.paragraphs[0] if idx == 0 else tf_r.add_paragraph()
        p_c.text = f"💬  {c}"
        p_c.font.name = "Arial"
        p_c.font.size = Pt(11.5)
        p_c.font.color.rgb = COLOR_NAVY_DARK
        if idx > 0:
            p_c.space_before = Pt(12)

    add_speaker_notes(slide, data.get("speaker_notes", ""))


# ==========================================
# XUẤT ĐỀ CƯƠNG & KỊCH BẢN BÀI GIẢNG MARKDOWN
# ==========================================
def export_lecture_script_md(manifest, out_md_path, pptx_filename):
    lines = []
    course_name = manifest.get("course_name", "Chương trình Đào tạo & Bồi dưỡng Kỹ năng")
    cov = manifest.get("cover", {})
    lines.append(f"# KỊCH BẢN & ĐỀ CƯƠNG BÀI GIẢNG: {cov.get('title', course_name).upper()}")
    lines.append(f"- **Khóa học:** {course_name}")
    lines.append(f"- **File trình chiếu:** `{pptx_filename}`\n---\n")

    slide_no = 1
    if "cover" in manifest:
        lines.append(f"## Slide {slide_no:02d}: Trang bìa khóa học")
        lines.append(f"- **Chủ đề:** {cov.get('title', '')}")
        lines.append(f"- **Giảng viên:** {cov.get('speaker', '')} | **Đơn vị:** {cov.get('organization', '')}\n")
        slide_no += 1

    if "outcomes" in manifest:
        lines.append(f"## Slide {slide_no:02d}: Mục tiêu đầu ra (Thang Bloom)")
        for oc in manifest["outcomes"].get("outcomes", []):
            lines.append(f"- **{oc.get('level', '')} ({oc.get('title', '')})**: " + "; ".join(oc.get("points", [])))
        lines.append("")
        slide_no += 1

    if "roadmap" in manifest:
        lines.append(f"## Slide {slide_no:02d}: Lộ trình đào tạo")
        for m in manifest["roadmap"].get("modules", []):
            lines.append(f"- **Chuyên đề {m.get('index', '')}**: {m.get('title', '')} — *{m.get('desc', '')}*")
        lines.append("")
        slide_no += 1

    for mod in manifest.get("modules", []):
        if mod.get("show_divider", True):
            lines.append(f"## Slide {slide_no:02d}: Chuyên đề {mod.get('index', '')} – {mod.get('title', '')}")
            lines.append(f"- **Trọng tâm:** {mod.get('desc', '')}\n")
            slide_no += 1
        for les in mod.get("lessons", []):
            lines.append(f"### Slide {slide_no:02d}: {les.get('title', '')}")
            for kp in les.get("key_points", []):
                if isinstance(kp, (list, tuple)) and len(kp) >= 2:
                    lines.append(f"  - **{kp[0]}**: {kp[1]}")
                elif isinstance(kp, dict):
                    lines.append(f"  - **{kp.get('title', '')}**: {kp.get('desc', '')}")
            if les.get("takeaway"):
                lines.append(f"  - 💡 **Điểm cốt lõi cần nhớ:** *{les['takeaway']}*")
            lines.append("")
            slide_no += 1
        if "practice" in mod:
            pr = mod["practice"]
            lines.append(f"### Slide {slide_no:02d}: Thực hành – {pr.get('title', '')}")
            lines.append(f"  - **Tình huống:** {pr.get('scenario', '')}")
            lines.append(f"  - **Tiêu chuẩn đạt:** {pr.get('evaluation_criteria', '')}\n")
            slide_no += 1

    if "summary" in manifest:
        lines.append(f"## Slide {slide_no:02d}: Tổng kết & Hỏi đáp (Q&A)")
        for sp in manifest["summary"].get("summary_points", []):
            lines.append(f"- ✔ {sp}")

    out_dir = os.path.dirname(os.path.abspath(out_md_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"-> [THÀNH CÔNG] Đã xuất kịch bản bài giảng Markdown: {out_md_path}")


# ==========================================
# CƠ CHẾ LƯU FILE AN TOÀN (Safe Saving Fallback)
# ==========================================
def save_presentation_safely(prs, target_path):
    """
    Tự động lưu file an toàn, tránh lỗi PermissionError khi file đang được mở trong PowerPoint.
    """
    out_dir = os.path.dirname(os.path.abspath(target_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    try:
        prs.save(target_path)
        print(f"-> [THÀNH CÔNG] Đã lưu file PowerPoint: {target_path} ({len(prs.slides)} slides)")
        return target_path
    except PermissionError:
        base, ext = os.path.splitext(target_path)
        for v in range(2, 20):
            fallback = f"{base}_v{v}{ext}"
            try:
                prs.save(fallback)
                print(f"-> [CHÚ Ý] File '{target_path}' đang bị mở. Đã lưu sang: {fallback} ({len(prs.slides)} slides)")
                return fallback
            except PermissionError:
                continue
        raise RuntimeError("Không thể ghi file vì tất cả các phiên bản đều đang bị khóa!")


# ==========================================
# TRÌNH DỰNG TOÀN BỘ SLIDE TỪ MANIFEST JSON
# ==========================================
def build_deck_from_manifest(manifest_path, output_pptx=None, export_script=None):
    with open(manifest_path, "r", encoding="utf-8-sig") as f:
        manifest = json.load(f)

    base_dir = os.path.dirname(os.path.abspath(manifest_path))
    course_name = manifest.get("course_name", "Chương trình Đào tạo & Bồi dưỡng Kỹ năng")
    if not output_pptx:
        output_pptx = manifest.get("output_pptx", "Bai_Giang_Dao_Tao.pptx")

    prs = init_presentation()
    page_num = 1

    if "cover" in manifest:
        build_cover_slide(prs, manifest["cover"])
        page_num += 1

    if "outcomes" in manifest:
        section = manifest["outcomes"]
        items = section.get("outcomes", [])
        for start in range(0, max(1, len(items)), 3):
            page = dict(section, outcomes=items[start:start + 3])
            if len(items) > 3:
                title = section.get("title", "Mục tiêu học tập")
                page["title"] = f"{title} ({start // 3 + 1}/{(len(items) + 2) // 3})"
            build_learning_outcomes_slide(prs, page, page_num, course_name, first_index=start)
            page_num += 1

    if "roadmap" in manifest:
        build_curriculum_roadmap_slide(prs, manifest["roadmap"], page_num, course_name)
        page_num += 1

    modules = manifest.get("modules", [])
    for mod in modules:
        if mod.get("show_divider", True):
            build_module_divider_slide(prs, mod, page_num)
            page_num += 1

        for lesson in mod.get("lessons", []):
            build_lesson_concept_slide(prs, lesson, page_num, course_name, base_dir=base_dir)
            page_num += 1

        if "practice" in mod:
            build_practice_case_slide(prs, mod["practice"], page_num, course_name)
            page_num += 1

    if "summary" in manifest:
        build_summary_qa_slide(prs, manifest["summary"], page_num, course_name)
        page_num += 1

    saved_path = save_presentation_safely(prs, output_pptx)
    if export_script:
        export_lecture_script_md(manifest, export_script, os.path.basename(saved_path))
    return saved_path


def demo_manifest_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "sample_lecture_manifest.json")


def generate_demo_manifest():
    with open(demo_manifest_path(), encoding="utf-8") as source:
        return json.load(source)


def main():
    parser = argparse.ArgumentParser(description="Tạo slide đào tạo / bài giảng chuẩn sư phạm từ Manifest JSON")
    parser.add_argument("--config", help="Đường dẫn file manifest JSON cấu hình bài giảng")
    parser.add_argument("--output", help="Đường dẫn file PowerPoint xuất ra (.pptx)")
    parser.add_argument("--export-script", help="Đường dẫn xuất thêm file Kịch bản bài giảng (.md)")
    parser.add_argument("--demo", action="store_true", help="Tự động tạo file demo bài giảng mẫu để kiểm tra")

    args = parser.parse_args()

    if args.demo:
        args.config = demo_manifest_path()
        args.output = args.output or "Demo_Bai_Giang_Chuan_Su_Pham.pptx"

    if not args.config:
        print("Vui lòng cung cấp file manifest với --config <file.json> hoặc dùng cờ --demo.")
        return

    build_deck_from_manifest(args.config, args.output, export_script=args.export_script)


if __name__ == "__main__":
    main()
