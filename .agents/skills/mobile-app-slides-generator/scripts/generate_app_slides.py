#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Helper script: Tự động sinh file PowerPoint bài giảng / HDSD Mobile App từ dữ liệu cấu hình JSON.
Các bố cục trình bày có thể tái sử dụng:
1. Slide Trang bìa (Cover Slide - Hỗ trợ chuẩn Nền Trắng Logo căn giữa hoặc Nền Navy)
2. Slide Tổng quan & Mục tiêu ứng dụng (Overview Slide - 4 thẻ đối xứng hỗ trợ Bullets in đậm & Mô tả)
3. Slide Mục lục phẳng 2 cột (Flat Table of Contents - 11-12 mục trực diện không chia khối cứng nhắc)
4. Slide Phân cách chuyên đề (Section Divider - Số thứ tự Pt 72 Vàng Gold, thanh ngang Gold & Logo mờ)
5. Slide Hướng dẫn thao tác từng bước (Step-by-step với Phone Mockup 1/4 trái, chia khoảng cách bước động chống tràn)
6. Slide Kết thúc & Hỗ trợ kỹ thuật (Closing Slide)
Hỗ trợ thêm:
- Xuất riêng 1 slide Mục lục (--only-toc) hoặc 1 slide Bước thao tác lẻ (--only-step).
- Tự động nhúng Speaker Notes vào từng slide và xuất Kịch bản thuyết trình Markdown (--export-script).
- Cơ chế Safe Saving tự động chuyển sang _v2, _v3 nếu file đang mở trong PowerPoint.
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

# Bảng màu mặc định của bộ slide
COLOR_NAVY_DARK  = RGBColor(0x14, 0x2C, 0x63)   # #142C63 - Primary Deep Navy
COLOR_GOLD       = RGBColor(0xF2, 0xB1, 0x0C)   # #F2B10C - Accent Gold
COLOR_RED        = RGBColor(0xC8, 0x10, 0x2E)   # #C8102E - Accent Red / Step Badge
COLOR_NAVY_TAG   = RGBColor(0x1E, 0x40, 0x8A)   # #1E408A - Category Pill Tag
COLOR_CARD_BG    = RGBColor(0xEE, 0xF2, 0xF8)   # #EEF2F8 - Card Light Blue
COLOR_TOC_BG     = RGBColor(0xF4, 0xF7, 0xFB)   # #F4F7FB - Soft Light TOC Card
COLOR_CARD_LINE  = RGBColor(0xC7, 0xD0, 0xE0)   # #C7D0E0 - Card Border
COLOR_DIVIDER    = RGBColor(0xD9, 0xDE, 0xE8)   # #D9DEE8 - Subtle Footer Line
COLOR_TEXT_DARK  = RGBColor(0x1F, 0x29, 0x37)   # #1F2937 - Main Dark Text
COLOR_TEXT_GRAY  = RGBColor(0x6B, 0x72, 0x80)   # #6B7280 - Breadcrumb & Footer
COLOR_WHITE      = RGBColor(0xFF, 0xFF, 0xFF)   # #FFFFFF
COLOR_TIP_BG     = RGBColor(0xFF, 0xFB, 0xEB)   # #FFFBEB - Amber Warning Light
COLOR_TIP_BORDER = RGBColor(0xFD, 0xE6, 0x8A)   # #FDE68A
COLOR_TIP_BAR    = RGBColor(0xD9, 0x77, 0x06)   # #D97706 - Amber Bar
COLOR_TIP_TEXT   = RGBColor(0x92, 0x40, 0x0E)   # #92400E


def init_presentation():
    """Khởi tạo presentation tỷ lệ 16:9 Full HD"""
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.50)
    return prs


def resolve_asset_path(path_str, base_dir="", shots_dir=""):
    """Tìm đường dẫn file ảnh linh hoạt theo thư mục manifest, shots_dir hoặc thư mục hiện tại."""
    if not path_str:
        return ""
    if os.path.isabs(path_str) and os.path.exists(path_str):
        return path_str
    candidates = [
        path_str,
        os.path.join(base_dir, path_str) if base_dir else "",
        os.path.join(shots_dir, path_str) if shots_dir else "",
        os.path.join(base_dir, shots_dir, os.path.basename(path_str)) if (base_dir and shots_dir) else "",
        os.path.join("real_shots", os.path.basename(path_str)),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return path_str


def add_speaker_notes(slide, notes_text):
    """Nhúng ghi chú thuyết trình (Speaker Notes) vào slide PowerPoint."""
    if not notes_text:
        return
    try:
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = notes_text
    except Exception:
        pass


def add_header(slide, title_text, breadcrumb="", emblem_path=None, tag_label="MOBILE APP"):
    """Header chuẩn hóa cho các trang nội dung"""
    shapes = slide.shapes
    tb = shapes.add_textbox(Inches(0.60), Inches(0.36), Inches(9.10), Inches(0.46))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Arial"
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY_DARK

    if breadcrumb:
        tb_bc = shapes.add_textbox(Inches(0.60), Inches(0.85), Inches(9.10), Inches(0.28))
        tf_bc = tb_bc.text_frame
        tf_bc.word_wrap = True
        tf_bc.margin_left = tf_bc.margin_top = tf_bc.margin_right = tf_bc.margin_bottom = 0
        p_bc = tf_bc.paragraphs[0]
        p_bc.text = breadcrumb
        p_bc.font.name = "Arial"
        p_bc.font.size = Pt(10.5)
        p_bc.font.color.rgb = COLOR_TEXT_GRAY

    tag_sh = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.83), Inches(0.48), Inches(1.50), Inches(0.34))
    tag_sh.fill.solid()
    tag_sh.fill.fore_color.rgb = COLOR_NAVY_TAG
    tag_sh.line.fill.background()
    p_tag = tag_sh.text_frame.paragraphs[0]
    p_tag.alignment = PP_ALIGN.CENTER
    p_tag.text = tag_label
    p_tag.font.name = "Arial"
    p_tag.font.size = Pt(10)
    p_tag.font.bold = True
    p_tag.font.color.rgb = COLOR_WHITE

    if emblem_path and os.path.exists(emblem_path):
        shapes.add_picture(emblem_path, Inches(12.18), Inches(0.30), Inches(0.54), Inches(0.72))

    bar1 = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(1.18), Inches(9.46), Inches(0.06))
    bar1.fill.solid()
    bar1.fill.fore_color.rgb = COLOR_NAVY_DARK
    bar1.line.fill.background()

    bar2 = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(10.06), Inches(1.18), Inches(2.67), Inches(0.06))
    bar2.fill.solid()
    bar2.fill.fore_color.rgb = COLOR_GOLD
    bar2.line.fill.background()


def add_footer(slide, page_num, org_name="Hướng dẫn sử dụng", total_pages=None):
    """Footer chuẩn hóa hiển thị cơ quan phát hành và số trang"""
    shapes = slide.shapes
    div = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(7.00), Inches(12.13), Inches(0.02))
    div.fill.solid()
    div.fill.fore_color.rgb = COLOR_DIVIDER
    div.line.fill.background()

    tb1 = shapes.add_textbox(Inches(0.60), Inches(7.04), Inches(8.50), Inches(0.30))
    tf1 = tb1.text_frame
    tf1.margin_left = tf1.margin_top = tf1.margin_right = tf1.margin_bottom = 0
    p1 = tf1.paragraphs[0]
    p1.text = org_name
    p1.font.name = "Arial"
    p1.font.size = Pt(9)
    p1.font.color.rgb = COLOR_TEXT_GRAY

    tb2 = shapes.add_textbox(Inches(10.73), Inches(7.04), Inches(2.00), Inches(0.30))
    tf2 = tb2.text_frame
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    p2.alignment = PP_ALIGN.RIGHT
    p2.text = f"Trang {page_num} / {total_pages}" if total_pages else f"Trang {page_num}"
    p2.font.name = "Arial"
    p2.font.size = Pt(9)
    p2.font.color.rgb = COLOR_TEXT_GRAY


# ==========================================
# 1. SLIDE TRANG BÌA (Cover Slide)
# ==========================================
def build_cover_slide(prs, data, emblem_path=None):
    """
    Hỗ trợ 2 phong cách trang bìa:
    - style="white" (Mặc định): Nền trắng trang trọng, Logo căn giữa, dải Vàng-Đỏ đỉnh trang, chân trang Navy.
    - style="navy": Nền Dark Navy hiện đại kèm 3 thẻ thông tin ở đáy.
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes
    style = data.get("style", "white").lower()

    if style == "navy":
        bg = shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLOR_NAVY_DARK
        bg.line.fill.background()

        if emblem_path and os.path.exists(emblem_path):
            shapes.add_picture(emblem_path, Inches(1.20), Inches(1.10), Inches(1.00), Inches(1.33))
            title_x = Inches(2.40)
            title_w = Inches(9.80)
        else:
            title_x = Inches(1.20)
            title_w = Inches(11.00)

        strip = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.80), Inches(1.10), Inches(0.12), Inches(5.20))
        strip.fill.solid()
        strip.fill.fore_color.rgb = COLOR_GOLD
        strip.line.fill.background()

        tag_box = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, title_x, Inches(1.10), Inches(3.20), Inches(0.38))
        tag_box.fill.solid()
        tag_box.fill.fore_color.rgb = COLOR_GOLD
        tag_box.line.fill.background()
        p_tag = tag_box.text_frame.paragraphs[0]
        p_tag.text = data.get("badge", "TÀI LIỆU HƯỚNG DẪN SỬ DỤNG").upper()
        p_tag.alignment = PP_ALIGN.CENTER
        p_tag.font.name = "Arial"
        p_tag.font.size = Pt(10.5)
        p_tag.font.bold = True
        p_tag.font.color.rgb = COLOR_NAVY_DARK

        tb_title = shapes.add_textbox(title_x, Inches(1.70), title_w, Inches(2.30))
        tf_title = tb_title.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = data.get("title", "ỨNG DỤNG DI ĐỘNG (MOBILE APP)")
        p_title.font.name = "Arial"
        p_title.font.size = Pt(32)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_WHITE

        sub = data.get("subtitle", "")
        if sub:
            p_sub = tf_title.add_paragraph()
            p_sub.text = sub
            p_sub.font.name = "Arial"
            p_sub.font.size = Pt(15)
            p_sub.font.color.rgb = RGBColor(0xD1, 0xD5, 0xDB)
            p_sub.space_before = Pt(12)

        info_y = Inches(4.75)
        infos = [
            ("NỀN TẢNG HỖ TRỢ", data.get("platform", "iOS / Android · Định dạng chuẩn 16:9")),
            ("CƠ QUAN CHỦ QUẢN", data.get("agency", data.get("department", "Cơ quan phát triển & vận hành"))),
            ("PHIÊN BẢN / PHÁT HÀNH", data.get("release", "")),
        ]
        for i, (label, val) in enumerate(infos):
            ix = Inches(1.20) + i * Inches(3.80)
            c = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, ix, info_y, Inches(3.60), Inches(1.25))
            c.fill.solid()
            c.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x70)
            c.line.color.rgb = RGBColor(0x3B, 0x59, 0x98)
            c.line.width = Pt(1)

            tb = shapes.add_textbox(ix + Inches(0.20), info_y + Inches(0.16), Inches(3.20), Inches(0.90))
            tf = tb.text_frame
            tf.word_wrap = True
            p1 = tf.paragraphs[0]
            p1.text = label
            p1.font.name = "Arial"
            p1.font.size = Pt(9.5)
            p1.font.bold = True
            p1.font.color.rgb = COLOR_GOLD

            p2 = tf.add_paragraph()
            p2.text = val
            p2.font.name = "Arial"
            p2.font.size = Pt(11.5)
            p2.font.bold = True
            p2.font.color.rgb = COLOR_WHITE
            p2.space_before = Pt(4)
    else:
        # Thiết kế bìa nền trắng
        bg = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(-0.10), Inches(-0.10), Inches(13.53), Inches(7.70))
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLOR_WHITE
        bg.line.fill.background()

        bar_gold = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.00), Inches(0.00), Inches(6.67), Inches(0.06))
        bar_gold.fill.solid()
        bar_gold.fill.fore_color.rgb = COLOR_GOLD
        bar_gold.line.fill.background()

        bar_red = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.67), Inches(0.00), Inches(6.67), Inches(0.06))
        bar_red.fill.solid()
        bar_red.fill.fore_color.rgb = COLOR_RED
        bar_red.line.fill.background()

        bot = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.00), Inches(6.35), Inches(13.33), Inches(1.15))
        bot.fill.solid()
        bot.fill.fore_color.rgb = COLOR_NAVY_DARK
        bot.line.fill.background()

        if emblem_path and os.path.exists(emblem_path):
            shapes.add_picture(emblem_path, Inches(6.08), Inches(0.45), Inches(1.17), Inches(1.55))

        tb_dept = shapes.add_textbox(Inches(1.00), Inches(2.18), Inches(11.33), Inches(0.42))
        p = tb_dept.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = data.get("department", data.get("agency", "ĐƠN VỊ ĐÀO TẠO")).upper()
        p.font.name = "Arial"
        p.font.size = Pt(17)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY_DARK

        tb_sub = shapes.add_textbox(Inches(1.00), Inches(2.95), Inches(11.33), Inches(0.44))
        p = tb_sub.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = data.get("doc_type", data.get("badge", "TÀI LIỆU ĐÀO TẠO – HƯỚNG DẪN SỬ DỤNG")).upper()
        p.font.name = "Arial"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = COLOR_RED

        tag = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.37), Inches(3.50), Inches(4.60), Inches(0.44))
        tag.fill.solid()
        tag.fill.fore_color.rgb = COLOR_NAVY_TAG
        tag.line.fill.background()
        p = tag.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = data.get("platform_tag", "ỨNG DỤNG DI ĐỘNG (MOBILE APP)").upper()
        p.font.name = "Arial"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE

        tb_title = shapes.add_textbox(Inches(0.90), Inches(4.10), Inches(11.53), Inches(0.60))
        p = tb_title.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = data.get("title", "HƯỚNG DẪN SỬ DỤNG").upper()
        p.font.name = "Arial"
        p.font.size = Pt(30)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY_DARK

        tb_info = shapes.add_textbox(Inches(1.00), Inches(4.90), Inches(11.33), Inches(0.80))
        p = tb_info.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = data.get("subtitle", "Tài liệu hướng dẫn tra cứu, khai thác thông tin và tương tác nghiệp vụ trên nền tảng di động")
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = COLOR_TEXT_DARK

        audience_line = data.get("audience", "Dành cho người dân, doanh nghiệp và cán bộ, công chức cơ quan nhà nước các cấp")
        if audience_line:
            p2 = tb_info.text_frame.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.text = audience_line
            p2.font.name = "Arial"
            p2.font.size = Pt(12)
            p2.font.color.rgb = COLOR_TEXT_GRAY

        tb_date = shapes.add_textbox(Inches(0.00), Inches(6.58), Inches(13.33), Inches(0.60))
        p = tb_date.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = data.get("release", "")
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.color.rgb = COLOR_WHITE

    add_speaker_notes(slide, data.get("speaker_notes", ""))


# ==========================================
# 2. SLIDE TỔNG QUAN (Overview & Objectives)
# ==========================================
def build_overview_slide(prs, data, page_num, emblem_path=None, org_name="Hướng dẫn sử dụng"):
    """
    Tạo slide Tổng quan 4 thẻ đối xứng (2x2).
    Mỗi thẻ hỗ trợ danh sách `bullets` (cặp [in_đậm, nội_dung_thường]) hoặc chuỗi `desc`.
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    title = data.get("title", "Thông tin tổng quan · Mục tiêu & Đối tượng sử dụng")
    sub = data.get("subtitle", "Tổng quan ứng dụng Mobile App và định hướng khai thác hiệu quả")
    add_header(slide, title, sub, emblem_path)
    add_footer(slide, page_num, org_name)

    cards = data.get("cards", [
        {
            "title": "MỤC TIÊU TÀI LIỆU",
            "bullets": [
                ["• Trang bị kiến thức và kỹ năng thực hành:", " Giúp cán bộ nghiệp vụ, doanh nghiệp và người dân nắm vững quy trình tra cứu và tương tác trên di động."],
                ["• Hướng dẫn thao tác chuẩn xác:", " Từng bước hướng dẫn rõ ràng từ cài đặt, đăng nhập VNeID đến khai thác toàn bộ phân hệ."],
                ["• Tối ưu hóa hiệu quả làm việc:", " Khai thác tối đa các tiện ích thông minh, cá nhân hóa thông tin và cấu hình thông báo."],
            ],
        },
        {
            "title": "ĐỐI TƯỢNG SỬ DỤNG",
            "bullets": [
                ["• Người dân & Doanh nghiệp:", " Tra cứu chính sách, pháp luật mọi lúc mọi nơi; gửi phản ánh kiến nghị; góp ý dự thảo."],
                ["• Cán bộ, công chức cơ quan nhà nước:", " Tra cứu thẩm quyền phân cấp, phân quyền; tiếp nhận xử lý phản ánh kiến nghị."],
                ["• Luật sư & Chuyên gia tư vấn:", " Kết nối giải đáp thắc mắc pháp lý; cung cấp dịch vụ trợ giúp pháp lý và đóng góp hiến kế."],
            ],
        },
        {
            "title": "ĐẶC ĐIỂM NỀN TẢNG DI ĐỘNG",
            "bullets": [
                ["• Thiết kế hiện đại, tinh gọn:", " Tối ưu hóa hoàn toàn cho trải nghiệm vuốt chạm trên cả hai hệ điều hành iOS & Android."],
                ["• Tra cứu đa chiều, tức thì:", " Hỗ trợ tóm tắt thuộc tính, bản text điều khoản, sơ đồ quan hệ pháp lý và PDF gốc."],
                ["• Xác thực mạnh mẽ qua VNeID:", " Tích hợp Hệ thống Định danh và Xác thực điện tử quốc gia, bảo mật và tự động hóa hồ sơ."],
            ],
        },
        {
            "title": "LỢI ÍCH & HIỆU QUẢ ỨNG DỤNG",
            "bullets": [
                ["• Tiếp cận dịch vụ 24/7:", " Xóa bỏ rào cản không gian và thời gian trong việc tìm hiểu, tiếp cận thông tin."],
                ["• Tương tác chính quyền số hai chiều:", " Kênh thông tin chính thống trực tiếp giữa cơ quan quản lý với cộng đồng xã hội."],
                ["• Nâng cao nhận thức & Tuân thủ:", " Lan tỏa văn hóa thượng tôn pháp luật và hỗ trợ thiết thực cho doanh nghiệp."],
            ],
        },
    ])

    positions = [
        (Inches(0.70), Inches(1.50)),  # Top Left
        (Inches(6.84), Inches(1.50)),  # Top Right
        (Inches(0.70), Inches(4.25)),  # Bottom Left
        (Inches(6.84), Inches(4.25)),  # Bottom Right
    ]
    bar_colors = [COLOR_GOLD, COLOR_GOLD, COLOR_RED, COLOR_RED]
    cw = Inches(5.79)
    ch = Inches(2.55)

    for idx, (left, top) in enumerate(positions[: len(cards)]):
        c_data = cards[idx]
        bar_col = bar_colors[idx % len(bar_colors)]

        card = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, cw, ch)
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_CARD_BG
        card.line.color.rgb = COLOR_CARD_LINE
        card.line.width = Pt(1)

        bar = shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, Inches(0.09), ch)
        bar.fill.solid()
        bar.fill.fore_color.rgb = bar_col
        bar.line.fill.background()

        tb_t = shapes.add_textbox(left + Inches(0.30), top + Inches(0.16), cw - Inches(0.40), Inches(0.34))
        tf_t = tb_t.text_frame
        tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
        p = tf_t.paragraphs[0]
        p.text = c_data.get("title", f"NỘI DUNG {idx+1}")
        p.font.name = "Arial"
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY_DARK

        tb_b = shapes.add_textbox(left + Inches(0.30), top + Inches(0.55), cw - Inches(0.45), ch - Inches(0.65))
        tf_b = tb_b.text_frame
        tf_b.word_wrap = True
        tf_b.margin_left = tf_b.margin_top = tf_b.margin_right = tf_b.margin_bottom = 0

        bullets = c_data.get("bullets", [])
        if bullets:
            for b_idx, b_item in enumerate(bullets):
                p = tf_b.paragraphs[0] if b_idx == 0 else tf_b.add_paragraph()
                p.space_after = Pt(5)
                if isinstance(b_item, (list, tuple)) and len(b_item) >= 2:
                    b_bold, b_norm = b_item[0], b_item[1]
                elif isinstance(b_item, dict):
                    b_bold, b_norm = b_item.get("lead", ""), b_item.get("text", "")
                else:
                    b_bold, b_norm = "• ", str(b_item)

                r1 = p.add_run()
                r1.text = b_bold if b_bold.startswith("•") else f"• {b_bold}"
                r1.font.name = "Arial"
                r1.font.size = Pt(11.5)
                r1.font.bold = True
                r1.font.color.rgb = COLOR_NAVY_DARK

                r2 = p.add_run()
                r2.text = b_norm if b_norm.startswith(" ") else f" {b_norm}"
                r2.font.name = "Arial"
                r2.font.size = Pt(11.5)
                r2.font.color.rgb = COLOR_TEXT_DARK
        else:
            p_d = tf_b.paragraphs[0]
            p_d.text = c_data.get("desc", "")
            p_d.font.name = "Arial"
            p_d.font.size = Pt(11.5)
            p_d.font.color.rgb = COLOR_TEXT_DARK

    add_speaker_notes(slide, data.get("speaker_notes", ""))


# ==========================================
# 3. SLIDE MỤC LỤC PHẲNG 2 CỘT (Flat Table of Contents)
# ==========================================
def build_flat_toc(
    prs,
    items_list,
    page_num,
    emblem_path=None,
    org_name="Hướng dẫn sử dụng",
    total_pages=None,
    toc_subtitle="Lộ trình hướng dẫn sử dụng và khai thác hệ sinh thái ứng dụng di động",
):
    """
    Tạo slide Mục lục 2 cột phẳng, không chia khối hộp cứng nhắc, phân bổ đều từ 01 đến N.
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide,
        f"Mục lục chương trình · {len(items_list)} Nội dung trọng tâm",
        toc_subtitle,
        emblem_path,
    )
    add_footer(slide, page_num, org_name, total_pages=total_pages)
    shapes = slide.shapes

    mid = (len(items_list) + 1) // 2
    col1_items = items_list[:mid]
    col2_items = items_list[mid:]

    card_w = Inches(5.95)
    max_rows = max(len(col1_items), len(col2_items), 1)
    avail_h = Inches(5.40)
    step_y = min(Inches(0.89), avail_h / max_rows)
    card_h = min(Inches(0.80), step_y - Inches(0.08))
    y_start = Inches(1.42)

    for col_idx, col_items in enumerate([col1_items, col2_items]):
        left_pos = Inches(0.60) if col_idx == 0 else Inches(6.78)
        for idx, item in enumerate(col_items):
            top_pos = y_start + idx * step_y
            raw_idx = item.get("index", idx + 1 if col_idx == 0 else mid + idx + 1)
            num_str = f"{int(raw_idx):02d}" if str(raw_idx).isdigit() else str(raw_idx)
            title_str = item.get("title", "")
            desc_str = item.get("desc", "")

            if col_idx == 0:
                bar_color = COLOR_GOLD if idx == len(col_items) - 1 else COLOR_NAVY_DARK
            else:
                bar_color = COLOR_RED

            card = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_pos, top_pos, card_w, card_h)
            card.fill.solid()
            card.fill.fore_color.rgb = COLOR_TOC_BG
            card.line.color.rgb = COLOR_CARD_LINE
            card.line.width = Pt(1)

            bar = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_pos, top_pos, Inches(0.09), card_h)
            bar.fill.solid()
            bar.fill.fore_color.rgb = bar_color
            bar.line.fill.background()

            badge_h = min(Inches(0.44), card_h - Inches(0.16))
            badge_y = top_pos + (card_h - badge_h) / 2
            badge = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_pos + Inches(0.18), badge_y, Inches(0.48), badge_h)
            badge.fill.solid()
            badge.fill.fore_color.rgb = COLOR_NAVY_DARK
            badge.line.fill.background()
            tf_b = badge.text_frame
            tf_b.word_wrap = False
            tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
            p = tf_b.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            p.text = num_str
            p.font.name = "Arial"
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = COLOR_WHITE

            tb_c = shapes.add_textbox(left_pos + Inches(0.76), top_pos + Inches(0.06), card_w - Inches(0.88), card_h - Inches(0.12))
            tf_c = tb_c.text_frame
            tf_c.word_wrap = True
            tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0

            p1 = tf_c.paragraphs[0]
            p1.text = title_str
            p1.font.name = "Arial"
            p1.font.size = Pt(11)
            p1.font.bold = True
            p1.font.color.rgb = COLOR_NAVY_DARK

            p2 = tf_c.add_paragraph()
            p2.text = desc_str
            p2.font.name = "Arial"
            p2.font.size = Pt(9.5)
            p2.font.color.rgb = COLOR_TEXT_DARK


# ==========================================
# 4. SLIDE CHUYÊN ĐỀ (Section Divider)
# ==========================================
def build_section_divider_slide(prs, data, page_num, emblem_path=None):
    """
    Slide phân cách chuyên đề chuẩn thiết kế mới nhất:
    - Nền Navy Dark (#142C63), dải Vàng Gold dọc bên trái (0.28").
    - Số thứ tự chuyên đề cực lớn Pt(72) màu Vàng Gold.
    - Thanh ngang Vàng Gold + dòng chữ "NỘI DUNG TRỌNG TÂM".
    - Logo / Logo ở góc dưới phải.
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    bg = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(-0.10), Inches(-0.10), Inches(13.53), Inches(7.70))
    bg.fill.solid()
    bg.fill.fore_color.rgb = COLOR_NAVY_DARK
    bg.line.fill.background()

    vbar = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.00), Inches(0.00), Inches(0.28), Inches(7.50))
    vbar.fill.solid()
    vbar.fill.fore_color.rgb = COLOR_GOLD
    vbar.line.fill.background()

    if emblem_path and os.path.exists(emblem_path):
        shapes.add_picture(emblem_path, Inches(11.33), Inches(5.10), Inches(1.21), Inches(1.60))

    sec_num = data.get("index", data.get("part_num", 1))
    tb_num = shapes.add_textbox(Inches(1.10), Inches(2.00), Inches(8.00), Inches(1.30))
    p_num = tb_num.text_frame.paragraphs[0]
    p_num.text = f"{int(sec_num):02d}" if str(sec_num).isdigit() else str(sec_num)
    p_num.font.name = "Arial"
    p_num.font.size = Pt(72)
    p_num.font.bold = True
    p_num.font.color.rgb = COLOR_GOLD

    hbar = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.20), Inches(3.45), Inches(2.40), Inches(0.05))
    hbar.fill.solid()
    hbar.fill.fore_color.rgb = COLOR_GOLD
    hbar.line.fill.background()

    tb_lbl = shapes.add_textbox(Inches(1.15), Inches(3.60), Inches(9.80), Inches(0.40))
    p_lbl = tb_lbl.text_frame.paragraphs[0]
    p_lbl.text = data.get("label", "NỘI DUNG TRỌNG TÂM").upper()
    p_lbl.font.name = "Arial"
    p_lbl.font.size = Pt(13)
    p_lbl.font.bold = True
    p_lbl.font.color.rgb = COLOR_GOLD

    tb_title = shapes.add_textbox(Inches(1.15), Inches(4.05), Inches(9.80), Inches(1.80))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p_title = tf_t.paragraphs[0]
    p_title.text = data.get("title", data.get("part_title", "TÊN PHÂN HỆ CHỨC NĂNG"))
    p_title.font.name = "Arial"
    p_title.font.size = Pt(28)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_WHITE

    desc = data.get("desc", "")
    if desc:
        p_desc = tf_t.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = "Arial"
        p_desc.font.size = Pt(14)
        p_desc.font.color.rgb = RGBColor(0xD1, 0xD5, 0xDB)
        p_desc.space_before = Pt(10)

    tb_p = shapes.add_textbox(Inches(10.73), Inches(7.04), Inches(2.00), Inches(0.30))
    p_f = tb_p.text_frame.paragraphs[0]
    p_f.alignment = PP_ALIGN.RIGHT
    p_f.text = f"Trang {page_num}"
    p_f.font.name = "Arial"
    p_f.font.size = Pt(9)
    p_f.font.color.rgb = RGBColor(0xC9, 0xD3, 0xE8)


# ==========================================
# 5. SLIDE HƯỚNG DẪN THAO TÁC (Step Slide)
# ==========================================
def build_step_slide(
    prs,
    step_data,
    page_num,
    emblem_path=None,
    org_name="Hướng dẫn sử dụng",
    base_dir="",
    shots_dir="",
):
    """
    Tạo slide hướng dẫn thao tác:
    - Cột trái (1/4): Phone mockup bo tròn góc
    - Cột phải (3/4): Khối tóm tắt mục đích, các bước thao tác đánh số (tự động co giãn chiều cao theo số bước để không bao giờ tràn đè lên Tip Box), và Hộp lưu ý nghiệp vụ ở đáy.
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes

    title = step_data.get("title", "")
    breadcrumb = step_data.get("breadcrumb", "")
    raw_mockup = step_data.get("mockup_path") or step_data.get("img_name", "")
    mockup_path = resolve_asset_path(raw_mockup, base_dir=base_dir, shots_dir=shots_dir)
    summary_title = step_data.get("summary_title", "MỤC ĐÍCH & Ý NGHĨA")
    summary_text = step_data.get("summary_text", "")
    steps = step_data.get("steps", [])
    tip_text = step_data.get("tip", "")

    add_header(slide, title, breadcrumb, emblem_path)
    add_footer(slide, page_num, org_name)

    # 1. Khung điện thoại bên trái (1/4)
    if mockup_path and os.path.exists(mockup_path):
        mockup_w = Inches(2.63)
        mockup_h = Inches(5.55)
        shapes.add_picture(mockup_path, Inches(0.72), Inches(1.38), mockup_w, mockup_h)

    # 2. Khung nội dung hướng dẫn bên phải (3/4)
    r_left = Inches(3.60)
    r_w = Inches(9.10)

    # Thẻ tóm tắt Mục đích & Ý nghĩa
    card_sum = shapes.add_shape(MSO_SHAPE.RECTANGLE, r_left, Inches(1.38), r_w, Inches(1.22))
    card_sum.fill.solid()
    card_sum.fill.fore_color.rgb = COLOR_CARD_BG
    card_sum.line.color.rgb = COLOR_CARD_LINE
    card_sum.line.width = Pt(1)

    bar_sum = shapes.add_shape(MSO_SHAPE.RECTANGLE, r_left, Inches(1.38), Inches(0.08), Inches(1.22))
    bar_sum.fill.solid()
    bar_sum.fill.fore_color.rgb = COLOR_GOLD
    bar_sum.line.fill.background()

    tb_st = shapes.add_textbox(r_left + Inches(0.25), Inches(1.46), r_w - Inches(0.40), Inches(0.28))
    tf_st = tb_st.text_frame
    tf_st.margin_left = tf_st.margin_top = tf_st.margin_right = tf_st.margin_bottom = 0
    p = tf_st.paragraphs[0]
    p.text = summary_title
    p.font.name = "Arial"
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY_DARK

    tb_sc = shapes.add_textbox(r_left + Inches(0.25), Inches(1.76), r_w - Inches(0.40), Inches(0.76))
    tf_sc = tb_sc.text_frame
    tf_sc.word_wrap = True
    tf_sc.margin_left = tf_sc.margin_top = tf_sc.margin_right = tf_sc.margin_bottom = 0
    p = tf_sc.paragraphs[0]
    p.text = summary_text
    p.font.name = "Arial"
    p.font.size = Pt(11)
    p.font.color.rgb = COLOR_TEXT_DARK

    # Tiêu đề các bước + Đường kẻ phân cách mảnh
    tb_hd = shapes.add_textbox(r_left, Inches(2.72), r_w, Inches(0.28))
    tf_hd = tb_hd.text_frame
    tf_hd.margin_left = tf_hd.margin_top = tf_hd.margin_right = tf_hd.margin_bottom = 0
    p = tf_hd.paragraphs[0]
    p.text = step_data.get("steps_header", "CÁC BƯỚC THỰC HIỆN")
    p.font.name = "Arial"
    p.font.size = Pt(12.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY_DARK

    bar_div = shapes.add_shape(MSO_SHAPE.RECTANGLE, r_left, Inches(3.02), r_w, Inches(0.015))
    bar_div.fill.solid()
    bar_div.fill.fore_color.rgb = COLOR_CARD_LINE
    bar_div.line.fill.background()

    # Danh sách các bước (Chia khoảng cách động thông minh để không tràn vào Tip Box)
    num_steps = len(steps)
    if num_steps > 0:
        step_avail_h = Inches(3.08) if tip_text else Inches(3.75)
        step_spacing = step_avail_h / num_steps
        y_start = Inches(3.14)

        for idx, step_item in enumerate(steps):
            y_curr = y_start + idx * step_spacing
            if isinstance(step_item, (list, tuple)) and len(step_item) >= 2:
                b_title, b_desc = step_item[0], step_item[1]
            elif isinstance(step_item, dict):
                b_title, b_desc = step_item.get("title", ""), step_item.get("desc", "")
            else:
                b_title, b_desc = f"Bước {idx+1}:", str(step_item)

            s_badge = shapes.add_shape(MSO_SHAPE.OVAL, r_left, y_curr + Inches(0.02), Inches(0.34), Inches(0.34))
            s_badge.fill.solid()
            s_badge.fill.fore_color.rgb = COLOR_RED
            s_badge.line.fill.background()
            tf_sb = s_badge.text_frame
            tf_sb.word_wrap = False
            tf_sb.margin_left = tf_sb.margin_right = tf_sb.margin_top = tf_sb.margin_bottom = 0
            p = tf_sb.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            p.text = str(idx + 1)
            p.font.name = "Arial"
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = COLOR_WHITE

            tb_step = shapes.add_textbox(
                r_left + Inches(0.48),
                y_curr,
                r_w - Inches(0.55),
                step_spacing - Inches(0.05),
            )
            tf_step = tb_step.text_frame
            tf_step.word_wrap = True
            tf_step.margin_left = tf_step.margin_top = tf_step.margin_right = tf_step.margin_bottom = 0

            p1 = tf_step.paragraphs[0]
            p1.text = b_title
            p1.font.name = "Arial"
            p1.font.size = Pt(11.5) if num_steps <= 3 else Pt(11)
            p1.font.bold = True
            p1.font.color.rgb = COLOR_NAVY_DARK

            p2 = tf_step.add_paragraph()
            p2.text = b_desc
            p2.font.name = "Arial"
            p2.font.size = Pt(10.5) if num_steps <= 3 else Pt(10)
            p2.font.color.rgb = COLOR_TEXT_DARK

    # Hộp lưu ý nghiệp vụ (Tip Box) ở đáy
    if tip_text:
        tip_box = shapes.add_shape(MSO_SHAPE.RECTANGLE, r_left, Inches(6.28), r_w, Inches(0.62))
        tip_box.fill.solid()
        tip_box.fill.fore_color.rgb = COLOR_TIP_BG
        tip_box.line.color.rgb = COLOR_TIP_BORDER
        tip_box.line.width = Pt(1)

        tip_bar = shapes.add_shape(MSO_SHAPE.RECTANGLE, r_left, Inches(6.28), Inches(0.07), Inches(0.62))
        tip_bar.fill.solid()
        tip_bar.fill.fore_color.rgb = COLOR_TIP_BAR
        tip_bar.line.fill.background()

        tb_tip = shapes.add_textbox(r_left + Inches(0.20), Inches(6.32), r_w - Inches(0.35), Inches(0.52))
        tf_tip = tb_tip.text_frame
        tf_tip.word_wrap = True
        tf_tip.margin_left = tf_tip.margin_top = tf_tip.margin_right = tf_tip.margin_bottom = 0
        p = tf_tip.paragraphs[0]
        r1 = p.add_run()
        r1.text = "LƯU Ý NGHIỆP VỤ: "
        r1.font.name = "Arial"
        r1.font.size = Pt(10)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_TIP_TEXT

        r2 = p.add_run()
        r2.text = tip_text
        r2.font.name = "Arial"
        r2.font.size = Pt(10)
        r2.font.color.rgb = COLOR_TIP_TEXT

    # Nhúng Speaker Notes
    notes = step_data.get("speaker_notes", "")
    if not notes:
        step_lines = []
        for idx, s in enumerate(steps):
            st = s[0] if isinstance(s, (list, tuple)) else (s.get("title", "") if isinstance(s, dict) else str(s))
            sd = s[1] if isinstance(s, (list, tuple)) and len(s) > 1 else (s.get("desc", "") if isinstance(s, dict) else "")
            step_lines.append(f"{idx+1}. {st} {sd}".strip())
        notes = f"[{title}]\n- { breadcrumb }\n- Mục đích: {summary_text}\n- Thao tác:\n  " + "\n  ".join(step_lines)
        if tip_text:
            notes += f"\n- Lưu ý: {tip_text}"
    add_speaker_notes(slide, notes)


# ==========================================
# 6. SLIDE KẾT THÚC (Closing Slide)
# ==========================================
def build_closing_slide(prs, data, page_num, emblem_path=None):
    """
    Hỗ trợ cả 2 kiểu trang kết thúc:
    - Kiểu trang trọng Logo trung tâm (mặc định, đồng bộ với generate_final_slides.py)
    - Kiểu 3 thẻ thông tin liên hệ hỗ trợ (khi style="cards")
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    shapes = slide.shapes
    style = data.get("style", "emblem").lower()

    bg = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(-0.10), Inches(-0.10), Inches(13.53), Inches(7.70))
    bg.fill.solid()
    bg.fill.fore_color.rgb = COLOR_NAVY_DARK
    bg.line.fill.background()

    if style == "cards":
        strip = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.80), Inches(1.50), Inches(0.12), Inches(4.50))
        strip.fill.solid()
        strip.fill.fore_color.rgb = COLOR_GOLD
        strip.line.fill.background()

        tb_c = shapes.add_textbox(Inches(1.20), Inches(1.50), Inches(11.00), Inches(1.20))
        tf_c = tb_c.text_frame
        p1 = tf_c.paragraphs[0]
        p1.text = data.get("title", "TRÂN TRỌNG CẢM ƠN QUÝ ĐẠI BIỂU & NGƯỜI DÙNG")
        p1.font.name = "Arial"
        p1.font.size = Pt(28)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_WHITE

        p2 = tf_c.add_paragraph()
        p2.text = data.get("subtitle", "Hệ sinh thái ứng dụng di động sẵn sàng đồng hành và phục vụ 24/7.")
        p2.font.name = "Arial"
        p2.font.size = Pt(14)
        p2.font.color.rgb = RGBColor(0xD1, 0xD5, 0xDB)
        p2.space_before = Pt(8)

        info_y = Inches(3.40)
        supports = [
            ("TỔNG ĐÀI HỖ TRỢ KỸ THUẬT", data.get("hotline", ""), "Tư vấn & giải đáp thắc mắc người dùng"),
            ("HỘP THƯ ĐIỆN TỬ HỖ TRỢ", data.get("email", ""), "Tiếp nhận phản ánh & góp ý chức năng"),
            ("CỔNG THÔNG TIN HƯỚNG DẪN", data.get("website", ""), "Tra cứu video & tài liệu PDF chi tiết"),
        ]
        for idx, (label, val, note) in enumerate(row for row in supports if row[1]):
            ix = Inches(1.20) + idx * Inches(3.80)
            c = shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, ix, info_y, Inches(3.60), Inches(2.20))
            c.fill.solid()
            c.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x70)
            c.line.color.rgb = RGBColor(0x3B, 0x59, 0x98)
            c.line.width = Pt(1)

            tb = shapes.add_textbox(ix + Inches(0.20), info_y + Inches(0.25), Inches(3.20), Inches(1.70))
            tf = tb.text_frame
            tf.word_wrap = True
            p1 = tf.paragraphs[0]
            p1.text = label
            p1.font.name = "Arial"
            p1.font.size = Pt(10)
            p1.font.bold = True
            p1.font.color.rgb = COLOR_GOLD

            p2 = tf.add_paragraph()
            p2.text = val
            p2.font.name = "Arial"
            p2.font.size = Pt(13)
            p2.font.bold = True
            p2.font.color.rgb = COLOR_WHITE
            p2.space_before = Pt(8)

            p3 = tf.add_paragraph()
            p3.text = note
            p3.font.name = "Arial"
            p3.font.size = Pt(10)
            p3.font.color.rgb = RGBColor(0xD1, 0xD5, 0xDB)
            p3.space_before = Pt(8)
    else:
        bar_gold = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.00), Inches(7.44), Inches(6.67), Inches(0.06))
        bar_gold.fill.solid()
        bar_gold.fill.fore_color.rgb = COLOR_GOLD
        bar_gold.line.fill.background()

        bar_red = shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.67), Inches(7.44), Inches(6.67), Inches(0.06))
        bar_red.fill.solid()
        bar_red.fill.fore_color.rgb = COLOR_RED
        bar_red.line.fill.background()

        if emblem_path and os.path.exists(emblem_path):
            shapes.add_picture(emblem_path, Inches(5.91), Inches(1.50), Inches(1.51), Inches(2.00))

        tb_thx = shapes.add_textbox(Inches(1.00), Inches(3.85), Inches(11.33), Inches(0.90))
        p = tb_thx.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = data.get("title", "Trân trọng cảm ơn!")
        p.font.name = "Arial"
        p.font.size = Pt(34)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE

        tb_unit = shapes.add_textbox(Inches(1.00), Inches(4.85), Inches(11.33), Inches(0.90))
        p = tb_unit.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = data.get("unit", "NHÓM HƯỚNG DẪN").upper()
        p.font.name = "Arial"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = COLOR_GOLD

        sub_line = data.get(
            "subtitle",
            " | ".join(f"{label}: {data[key]}" for key, label in (("hotline", "Tổng đài"), ("website", "Website")) if data.get(key)),
        )
        p2 = tb_unit.text_frame.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = sub_line
        p2.font.name = "Arial"
        p2.font.size = Pt(12)
        p2.font.color.rgb = RGBColor(0xC9, 0xD3, 0xE8)

    tb_p = shapes.add_textbox(Inches(10.73), Inches(7.04), Inches(2.00), Inches(0.30))
    p_f = tb_p.text_frame.paragraphs[0]
    p_f.alignment = PP_ALIGN.RIGHT
    p_f.text = f"Trang {page_num}"
    p_f.font.name = "Arial"
    p_f.font.size = Pt(9)
    p_f.font.color.rgb = RGBColor(0xC9, 0xD3, 0xE8)


# ==========================================
# XUẤT KỊCH BẢN THUYẾT TRÌNH MARKDOWN
# ==========================================
def export_training_script_md(manifest, out_md_path, pptx_filename):
    """
    Tự động sinh file Kịch bản thuyết trình đào tạo (.md) khớp từng slide với bộ PowerPoint.
    """
    lines = []
    cov = manifest.get("cover", {})
    title = cov.get("title", "ỨNG DỤNG DI ĐỘNG (MOBILE APP)")
    dept = cov.get("department", cov.get("agency", "ĐƠN VỊ ĐÀO TẠO"))

    lines.append("# KỊCH BẢN THUYẾT TRÌNH ĐÀO TẠO · TẬP HUẤN NGHIỆP VỤ")
    lines.append(f"## HƯỚNG DẪN KHAI THÁC & SỬ DỤNG {title.upper()}")
    lines.append(f"### {dept.upper()}\n")
    lines.append("> **Thông tin giáo trình:**")
    lines.append(f"> - **Tài liệu trình chiếu đi kèm:** `{pptx_filename}`")
    lines.append("> - **Quy ước ký hiệu:** 🎬 Hành động · 🗣️ Lời thoại giảng viên · 💡 Lưu ý nghiệp vụ · ⏱️ Thời lượng\n")
    lines.append("---\n")

    slide_no = 1
    if "cover" in manifest:
        lines.append(f"### SLIDE {slide_no:02d}: TRANG BÌA CHƯƠNG TRÌNH")
        lines.append("* 🎬 **[Hành động]:** Giảng viên chào mừng đại biểu và học viên, giới thiệu chủ đề buổi tập huấn.")
        lines.append("* ⏱️ **[Thời lượng]:** 2 phút.")
        lines.append(f"* 🗣️ **[Lời thoại gợi ý]:** *\"Kính chào quý vị đại biểu và các anh chị học viên! Hôm nay chúng ta sẽ cùng nhau tìm hiểu và thực hành khai thác {title} trên thiết bị di động.\"*")
        lines.append("\n---\n")
        slide_no += 1

    if "overview" in manifest:
        ov = manifest["overview"]
        lines.append(f"### SLIDE {slide_no:02d}: {ov.get('title', 'TỔNG QUAN & MỤC TIÊU').upper()}")
        lines.append("* 🎬 **[Hành động]:** Điểm qua 4 khối thông tin tổng quan trên màn hình.")
        lines.append("* ⏱️ **[Thời lượng]:** 2.5 phút.")
        lines.append("* 🗣️ **[Lời thoại gợi ý]:** *\"Toàn bộ dữ liệu và phân hệ chức năng trên Mobile App được đồng bộ thời gian thực, tối ưu hóa cho trải nghiệm thao tác một chạm trên điện thoại thông minh.\"*")
        lines.append("\n---\n")
        slide_no += 1

    if "toc" in manifest:
        toc = manifest["toc"]
        lines.append(f"### SLIDE {slide_no:02d}: MỤC LỤC CHƯƠNG TRÌNH ({len(toc)} NỘI DUNG TRỌNG TÂM)")
        lines.append("* 🎬 **[Hành động]:** Giới thiệu lộ trình các phân hệ trên 2 cột mục lục.")
        for item in toc:
            lines.append(f"  - **{item.get('index', '')}. {item.get('title', '')}**: {item.get('desc', '')}")
        lines.append("\n---\n")
        slide_no += 1

    for sec in manifest.get("sections", []):
        sec_idx = sec.get("index", sec.get("part_num", 1))
        sec_title = sec.get("title", sec.get("part_title", ""))
        if sec.get("show_divider", True):
            lines.append(f"### SLIDE {slide_no:02d}: PHÂN HỆ {int(sec_idx):02d} – {sec_title.upper()}")
            lines.append(f"* 🗣️ **[Lời thoại chuyển phần]:** *\"Xin mời các anh chị chuyển sang Phần {sec_idx}: {sec_title}.\"*\n")
            slide_no += 1

        steps_list = sec.get("steps_slides") or sec.get("steps_data", [])
        for st in steps_list:
            st_title = st.get("title", "")
            st_bc = st.get("breadcrumb", "")
            st_sum = st.get("summary_text", "")
            st_tip = st.get("tip", "")
            lines.append(f"#### 🎬 Slide {slide_no:02d}: {st_title}")
            if st_bc:
                lines.append(f"* 📍 **[{st_bc}]**")
            if st_sum:
                lines.append(f"* 🗣️ **[Mục đích & Ý nghĩa]:** {st_sum}")
            lines.append("* **Các bước hướng dẫn học viên thao tác:**")
            for idx, s in enumerate(st.get("steps", [])):
                if isinstance(s, (list, tuple)) and len(s) >= 2:
                    lines.append(f"  {idx+1}. **{s[0]}** {s[1]}")
                elif isinstance(s, dict):
                    lines.append(f"  {idx+1}. **{s.get('title', '')}** {s.get('desc', '')}")
                else:
                    lines.append(f"  {idx+1}. {s}")
            if st_tip:
                lines.append(f"* 💡 **[Lưu ý nghiệp vụ]:** *{st_tip}*")
            lines.append("")
            slide_no += 1
        lines.append("---\n")

    if "closing" in manifest:
        lines.append(f"### SLIDE {slide_no:02d}: BẾ MẠC & THÔNG TIN HỖ TRỢ")
        lines.append("* 🗣️ **[Lời thoại kết thúc]:** *\"Trân trọng cảm ơn quý vị đại biểu và các anh chị học viên đã theo dõi và thực hành!\"*\n")

    out_dir = os.path.dirname(os.path.abspath(out_md_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"-> [THÀNH CÔNG] Đã xuất kịch bản thuyết trình Markdown: {out_md_path}")
    return out_md_path


# ==========================================
# CƠ CHẾ LƯU FILE AN TOÀN
# ==========================================
def save_presentation_safely(prs, target_path):
    """
    Lưu presentation với cơ chế tự động chuyển sang _v2, _v3 nếu file đang bị mở bởi PowerPoint.
    """
    out_dir = os.path.dirname(os.path.abspath(target_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    try:
        prs.save(target_path)
        print(f"-> [THÀNH CÔNG] Đã lưu file: {target_path} ({len(prs.slides)} slides)")
        return target_path
    except PermissionError:
        base, ext = os.path.splitext(target_path)
        for v in range(2, 20):
            fallback = f"{base}_v{v}{ext}"
            try:
                prs.save(fallback)
                print(f"-> [CHÚ Ý] File '{target_path}' đang bị khóa. Đã lưu sang: {fallback} ({len(prs.slides)} slides)")
                return fallback
            except PermissionError:
                continue
        raise RuntimeError("Không thể ghi file do tất cả các phiên bản đều đang bị khóa.")


# ==========================================
# TRÌNH BIÊN DỊCH TỪ MANIFEST JSON
# ==========================================
def build_deck_from_manifest(
    manifest_path,
    output_pptx=None,
    only_toc=False,
    only_step=None,
    export_script=None,
):
    with open(manifest_path, "r", encoding="utf-8-sig") as f:
        manifest = json.load(f)

    base_dir = os.path.dirname(os.path.abspath(manifest_path))
    shots_dir = manifest.get("shots_dir", "real_shots")
    emblem_path = resolve_asset_path(manifest.get("emblem_path", ""), base_dir=base_dir)
    org_name = manifest.get("org_name", "Hướng dẫn sử dụng")

    if not output_pptx:
        output_pptx = manifest.get("output_pptx", "HDSD_Mobile_App.pptx")

    prs = init_presentation()

    # Chế độ 1: Chỉ xuất 1 slide Mục lục phẳng 2 cột (--only-toc)
    if only_toc:
        toc_items = manifest.get("toc", [])
        build_flat_toc(prs, toc_items, page_num=1, emblem_path=emblem_path, org_name=org_name, total_pages=1)
        return save_presentation_safely(prs, output_pptx)

    # Chế độ 2: Chỉ xuất 1 slide Bước thao tác cụ thể (--only-step "10:2" hoặc từ khóa tiêu đề)
    if only_step:
        target_step = None
        sections = manifest.get("sections", [])
        if ":" in only_step:
            s_part, st_part = only_step.split(":", 1)
            for sec in sections:
                sec_id = str(sec.get("index", sec.get("part_num", "")))
                if sec_id == s_part.strip():
                    steps_list = sec.get("steps_slides") or sec.get("steps_data", [])
                    st_idx = int(st_part.strip()) - 1
                    if 0 <= st_idx < len(steps_list):
                        target_step = steps_list[st_idx]
                        break
        else:
            kw = only_step.lower()
            for sec in sections:
                for st in sec.get("steps_slides") or sec.get("steps_data", []):
                    if kw in st.get("title", "").lower():
                        target_step = st
                        break
                if target_step:
                    break

        if not target_step:
            raise ValueError(f"Không tìm thấy slide bước thao tác khớp với: {only_step}")

        build_step_slide(
            prs,
            target_step,
            page_num=1,
            emblem_path=emblem_path,
            org_name=org_name,
            base_dir=base_dir,
            shots_dir=shots_dir,
        )
        return save_presentation_safely(prs, output_pptx)

    # Chế độ 3: Xuất toàn bộ bộ Slide HDSD hoàn chỉnh
    page_num = 1

    # 1. Slide bìa
    if "cover" in manifest:
        build_cover_slide(prs, manifest["cover"], emblem_path)
        page_num += 1

    # 2. Slide tổng quan
    if "overview" in manifest:
        build_overview_slide(prs, manifest["overview"], page_num, emblem_path, org_name=org_name)
        page_num += 1

    # 3. Slide mục lục phẳng 2 cột
    if "toc" in manifest:
        build_flat_toc(prs, manifest["toc"], page_num, emblem_path, org_name=org_name)
        page_num += 1

    # 4. Các phân hệ và slide thao tác
    sections = manifest.get("sections", [])
    for sec in sections:
        if sec.get("show_divider", True):
            build_section_divider_slide(prs, sec, page_num, emblem_path=emblem_path)
            page_num += 1

        steps_list = sec.get("steps_slides") or sec.get("steps_data", [])
        for step in steps_list:
            build_step_slide(
                prs,
                step,
                page_num,
                emblem_path,
                org_name=org_name,
                base_dir=base_dir,
                shots_dir=shots_dir,
            )
            page_num += 1

    # 5. Slide kết thúc
    if "closing" in manifest:
        build_closing_slide(prs, manifest["closing"], page_num, emblem_path)
        page_num += 1

    saved = save_presentation_safely(prs, output_pptx)

    if export_script:
        export_training_script_md(manifest, export_script, os.path.basename(saved))

    return saved


def demo_manifest_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "sample_app_manifest.json")


def generate_demo_manifest():
    with open(demo_manifest_path(), encoding="utf-8") as source:
        return json.load(source)


def main():
    parser = argparse.ArgumentParser(description="Tạo slide HDSD Mobile App từ Manifest JSON")
    parser.add_argument("--config", help="Đường dẫn file manifest JSON cấu hình slide")
    parser.add_argument("--output", help="Đường dẫn file PowerPoint xuất ra (.pptx)")
    parser.add_argument("--only-toc", action="store_true", help="Chỉ xuất riêng 1 slide Mục lục phẳng 2 cột")
    parser.add_argument("--only-step", help="Chỉ xuất riêng 1 slide Bước thao tác (vd: '10:2' hoặc từ khóa tiêu đề)")
    parser.add_argument("--export-script", help="Đường dẫn xuất thêm file Kịch bản thuyết trình đào tạo (.md)")
    parser.add_argument("--demo", action="store_true", help="Tạo file demo HDSD Mobile App để kiểm tra")

    args = parser.parse_args()

    if args.demo:
        args.config = demo_manifest_path()
        args.output = args.output or "Demo_HDSD_Mobile_App.pptx"

    if not args.config:
        print("Vui lòng cung cấp file manifest với --config <file.json> hoặc dùng cờ --demo.")
        return

    build_deck_from_manifest(
        args.config,
        args.output,
        only_toc=args.only_toc,
        only_step=args.only_step,
        export_script=args.export_script,
    )


if __name__ == "__main__":
    main()
