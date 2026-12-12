#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bước 2 của skill usecase-planner:
Từ file Kịch bản thao tác chuẩn (scenario_plan.json) do AI lập dựa trên danh sách Use Case,
tự động xuất ra:
1. File Kịch bản thao tác chi tiết (.md) cho người quay màn hình / QA / giảng viên.
2. File cấu hình cho bốn skill tạo slide/video:
   - --target-skill slides  -> app_manifest.json (cho mobile-app-slides-generator)
   - --target-skill training -> lecture_manifest.json (cho training-slides)
   - --target-skill video   -> video_manifest.json (cho mobile-tutorial-video)
   - --target-skill storyboard -> storyboard.json (cho web-tutorial-video)
   - --target-skill all     -> Xuất toàn bộ các file trên vào thư mục đích.
"""

import os
import sys
import json
import argparse
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def export_scenario_markdown(plan, out_md_path):
    """Xuất Kịch bản thao tác & quay màn hình chi tiết dạng Markdown."""
    lines = [
        f"# KỊCH BẢN THAO TÁC & ĐÀO TẠO: {plan.get('app_name', 'HỆ THỐNG').upper()}",
        f"- **Mục tiêu:** {plan.get('goal', 'Hướng dẫn thao tác theo Use Case nghiệp vụ')}",
        f"- **Đối tượng áp dụng:** {plan.get('audience', 'Người dùng hệ thống')}",
        f"- **Tổng số phân hệ / kịch bản:** {len(plan.get('scenarios', []))} phần\n",
        "---\n",
    ]

    for sc in plan.get("scenarios", []):
        idx = sc.get("index", 1)
        lines.append(f"## Phần {idx:02d}: {sc.get('title', '')}")
        if sc.get("uc_refs"):
            lines.append(f"- **Use Case liên quan:** {', '.join(sc['uc_refs'])}")
        if sc.get("requirement_refs"):
            lines.append("– Quy tắc, giao dịch và tiêu chí: " + ", ".join(sc["requirement_refs"]))
        if sc.get("actor"):
            lines.append(f"- **Tác nhân thực hiện:** {sc['actor']}")
        if sc.get("breadcrumb"):
            lines.append(f"- **Đường dẫn thao tác:** `{sc['breadcrumb']}`")
        if sc.get("goal"):
            lines.append(f"- **Mục đích:** {sc['goal']}")

        lines.append("\n### Các bước thao tác (Action & Kết quả hệ thống):")
        for s_idx, step in enumerate(sc.get("steps", []), start=1):
            lines.append(f"{s_idx}. **{step.get('action', '')}**")
            if step.get("system_response"):
                lines.append(f"   - *Kết quả hệ thống:* {step['system_response']}")
            if step.get("narration"):
                lines.append(f"   - *Lời thoại gợi ý:* \"{step['narration']}\"")
            if step.get("shot_hint"):
                lines.append(f"   - *Gợi ý ảnh/cảnh quay:* `{step['shot_hint']}`")

        if sc.get("tip"):
            lines.append(f"\n> **Lưu ý nghiệp vụ:** {sc['tip']}")
        lines.append("\n---\n")

    with open(out_md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"-> [THÀNH CÔNG] Đã xuất Kịch bản thao tác Markdown: {out_md_path}")


def slide_pages(scenario, items):
    title = scenario.get("slide_title") or scenario.get("title", "")
    pages = [items[i:i + 4] for i in range(0, len(items), 4)] or [[]]
    for number, page in enumerate(pages, 1):
        yield (title if len(pages) == 1 else f"{title} ({number}/{len(pages)})"), page


def convert_to_slides_manifest(plan):
    """Chuyển scenario_plan.json sang app_manifest.json cho mobile-app-slides-generator."""
    app_name = plan.get("app_name", "ỨNG DỤNG DI ĐỘNG")
    toc = []
    sections = []

    for sc in plan.get("scenarios", []):
        idx = int(sc.get("index", len(toc) + 1))
        toc.append({
            "index": idx,
            "title": sc.get("title", f"Phân hệ {idx}"),
            "desc": sc.get("short_desc", sc.get("goal", "")),
        })

        steps_formatted = []
        for st in sc.get("steps", []):
            steps_formatted.append([
                st.get("action", ""),
                st.get("system_response", "") or st.get("narration", ""),
            ])

        sections.append({
            "index": idx,
            "title": sc.get("title", f"Phân hệ {idx}"),
            "show_divider": True,
            "steps_slides": [
                {
                    "title": page_title,
                    "breadcrumb": sc.get("breadcrumb", ""),
                    "mockup_path": sc.get("mockup_path", f"real_shots/sec{idx:02d}_01.png"),
                    "summary_title": "MỤC ĐÍCH & Ý NGHĨA",
                    "summary_text": sc.get("goal", ""),
                    "steps": chunk,
                    "tip": sc.get("tip", ""),
                }
                for page_title, chunk in slide_pages(sc, steps_formatted)
            ],
        })

    return {
        "output_pptx": f"HDSD_{plan.get('slug', 'MobileApp')}.pptx",
        "emblem_path": plan.get("emblem_path", ""),
        "org_name": plan.get("organization", "Tài liệu Hướng dẫn sử dụng"),
        "shots_dir": "real_shots",
        "cover": {
            "style": "white",
            "department": plan.get("organization", "ĐƠN VỊ CHỦ QUẢN"),
            "doc_type": "TÀI LIỆU ĐÀO TẠO – HƯỚNG DẪN SỬ DỤNG",
            "platform_tag": "ỨNG DỤNG DI ĐỘNG (MOBILE APP)",
            "title": app_name,
            "subtitle": plan.get("goal", "Tài liệu hướng dẫn thao tác chi tiết theo Use Case"),
            "audience": plan.get("audience", "Dành cho người dùng hệ thống"),
            "release": plan.get("release", ""),
        },
        "toc": toc,
        "sections": sections,
        "closing": {
            "style": "emblem",
            "title": "Trân trọng cảm ơn!",
            "unit": plan.get("organization", app_name).upper(),
        },
    }


def convert_to_training_manifest(plan):
    """Chuyển scenario_plan.json sang lecture_manifest.json cho training-slides."""
    app_name = plan.get("app_name", "CHƯƠNG TRÌNH ĐÀO TẠO")
    roadmap_mods = []
    modules = []

    for sc in plan.get("scenarios", []):
        idx = int(sc.get("index", len(roadmap_mods) + 1))
        roadmap_mods.append({
            "index": idx,
            "title": sc.get("title", ""),
            "desc": sc.get("short_desc", sc.get("goal", "")),
        })
        key_points = [
            [st.get("action", ""), st.get("system_response", "") or st.get("narration", "")]
            for st in sc.get("steps", [])
        ]
        modules.append({
            "index": idx,
            "title": sc.get("title", ""),
            "desc": sc.get("goal", ""),
            "show_divider": True,
            "lessons": [
                {
                    "title": page_title,
                    "breadcrumb": sc.get("breadcrumb", ""),
                    "key_points": chunk,
                    "image_path": sc.get("image_path", ""),
                    "takeaway": sc.get("tip", sc.get("goal", "")),
                }
                for page_title, chunk in slide_pages(sc, key_points)
            ],
        })

    return {
        "course_name": f"Đào tạo sử dụng: {app_name}",
        "output_pptx": f"Bai_Giang_{plan.get('slug', 'DaoTao')}.pptx",
        "cover": {
            "badge": "CHƯƠNG TRÌNH ĐÀO TẠO NGHIỆP VỤ",
            "title": app_name.upper(),
            "subtitle": plan.get("goal", ""),
            "speaker": plan.get("speaker", "Ban Giảng huấn Chuyên môn"),
            "organization": plan.get("organization", "Đơn vị Tổ chức"),
            "time_venue": plan.get("release", ""),
        },
        "roadmap": {
            "title": "Lộ trình đào tạo & Phân phối chương trình",
            "subtitle": f"Gồm {len(roadmap_mods)} chuyên đề theo danh sách Use Case",
            "modules": roadmap_mods,
        },
        "modules": modules,
        "summary": {
            "title": "Tổng kết khóa học & Hỏi đáp (Q&A)",
            "summary_points": [
                f"Nắm vững quy trình thao tác {len(modules)} phân hệ trọng tâm của {app_name}.",
                "Thực hiện đúng luồng nghiệp vụ theo từng tác nhân sử dụng.",
            ],
        },
    }


def convert_to_video_manifest(plan):
    """Chuyển scenario_plan.json sang video_manifest.json cho mobile-tutorial-video."""
    app_name = plan.get("app_name", "MOBILE APP")
    parts = []
    cursor_sec = 0.0

    for sc in plan.get("scenarios", []):
        idx = int(sc.get("index", len(parts) + 1))
        subs = []
        part_start = cursor_sec
        for st in sc.get("steps", []):
            dur = float(st.get("est_duration_sec", 15.0))
            s_start = cursor_sec
            s_end = cursor_sec + dur
            cursor_sec = s_end
            subs.append({
                "start": f"{int(s_start // 60):02d}:{int(s_start % 60):02d}",
                "end": f"{int(s_end // 60):02d}:{int(s_end % 60):02d}",
                "text": st.get("narration") or f"{st.get('action', '')}. {st.get('system_response', '')}".strip(),
            })

        parts.append({
            "part": idx,
            "title": sc.get("title", ""),
            "breadcrumb": sc.get("breadcrumb", ""),
            "start": f"{int(part_start // 60):02d}:{int(part_start % 60):02d}",
            "end": f"{int(cursor_sec // 60):02d}:{int(cursor_sec % 60):02d}",
            "subs": subs,
        })

    return {
        "video_path": plan.get("video_path", "screen_record.mov"),
        "output_video": f"HD_HuongDan_{plan.get('slug', 'MobileApp')}.mp4",
        "work_dir": f"temp_video_{plan.get('slug', 'MobileApp')}",
        "intro": {
            "enabled": True,
            "duration": 10.0,
            "title_top": "HƯỚNG DẪN SỬ DỤNG",
            "title_main": app_name.upper(),
            "subtitle": plan.get("goal", "HƯỚNG DẪN THAO TÁC CÁC CHỨC NĂNG CHÍNH"),
            "footer_note": plan.get("organization", "TÀI LIỆU VIDEO HƯỚNG DẪN"),
            "voice_text": f"Chào mừng quý vị đến với video Hướng dẫn sử dụng {app_name}.",
        },
        "tts": {"voice": "vi-VN-HoaiMyNeural", "gap_sec": 0.25, "max_speedup_pct": 30},
        "parts": parts,
    }


def convert_to_storyboard(plan):
    """Chuyển scenario_plan.json sang storyboard.json cho web-tutorial-video (Audio-Driven Playwright)."""
    steps = []
    counter = 1
    for sc in plan.get("scenarios", []):
        for st in sc.get("steps", []):
            step_id = f"step_{counter:02d}"
            counter += 1
            act_obj = st.get("playwright_action") or {
                "type": st.get("action_type", "click"),
                "selector": st.get("selector", ""),
                **({"value": st["value"]} if "value" in st else {}),
            }
            sub_txt = st.get("subtitle_text") or f"{st.get('action', '')} — {st.get('system_response', '')}".strip(" —")
            tts_txt = st.get("narration") or st.get("tts_text") or sub_txt
            steps.append({
                "id": step_id,
                "action": act_obj,
                "subtitle_text": sub_txt,
                "tts_text": tts_txt,
                "post_pad_ms": int(st.get("post_pad_ms", 400)),
            })

    return {
        "title": plan.get("goal", plan.get("app_name", "Tutorial Video")),
        "base_url": plan.get("base_url", ""),
        "browser": {
            "viewport": {"width": 1280, "height": 720},
            "recordSize": {"width": 1920, "height": 1080},
            "storageState": plan.get("storage_state", ""),
            "typingDelay": 70,
        },
        "tts": {"voice": "vi-VN-HoaiMyNeural", "rate": "+0%"},
        "steps": steps,
    }


def main():
    parser = argparse.ArgumentParser(description="Xuất Kịch bản thao tác (.md) & Manifest đầu vào cho các skill tạo Slide/Video")
    parser.add_argument("--plan", required=True, help="Đường dẫn file scenario_plan.json")
    parser.add_argument("--output-dir", default="scenario_outputs", help="Thư mục lưu các file đầu ra")
    parser.add_argument(
        "--target-skill",
        choices=["md", "slides", "training", "video", "storyboard", "all"],
        default="all",
        help="Chọn định dạng đầu ra cần xuất (mặc định: all)",
    )

    args = parser.parse_args()
    with open(args.plan, "r", encoding="utf-8-sig") as f:
        plan = json.load(f)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    export_scenario_markdown(plan, out_dir / "KICH_BAN_THAO_TAC.md")

    if args.target_skill in ("slides", "all"):
        p = out_dir / "app_manifest.json"
        p.write_text(json.dumps(convert_to_slides_manifest(plan), ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"-> [THÀNH CÔNG] Manifest cho mobile-app-slides-generator: {p}")

    if args.target_skill in ("training", "all"):
        p = out_dir / "lecture_manifest.json"
        p.write_text(json.dumps(convert_to_training_manifest(plan), ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"-> [THÀNH CÔNG] Manifest cho training-slides: {p}")

    if args.target_skill in ("video", "all"):
        p = out_dir / "video_manifest.json"
        p.write_text(json.dumps(convert_to_video_manifest(plan), ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"-> [THÀNH CÔNG] Manifest cho mobile-tutorial-video: {p}")

    if args.target_skill in ("storyboard", "all"):
        p = out_dir / "storyboard.json"
        p.write_text(json.dumps(convert_to_storyboard(plan), ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"-> [THÀNH CÔNG] Storyboard cho web-tutorial-video: {p}")


if __name__ == "__main__":
    main()

