#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Helper script (Bước 1): Khảo sát video quay màn hình thao tác Mobile App.
- Tự động đo kích thước (width x height), thời lượng (giây & HH:MM:SS) của video đầu vào.
- Tạo bộ ảnh lưới Contact Sheet có gắn sẵn mốc thời gian (MM:SS) để AI đọc hiểu trực quan
  từng màn hình, thao tác chạm, đường dẫn điều hướng và tự động viết kịch bản thuyết minh.
- Xuất file video_survey.json và khung draft_video_manifest.json.
"""

import os
import re
import sys
import json
import math
import shutil
import argparse
import subprocess
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("Thiếu thư viện Pillow. Vui lòng cài đặt: pip install Pillow")

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def get_ffmpeg_exe():
    """Tìm đường dẫn ffmpeg từ PATH hệ thống hoặc fallback qua imageio-ffmpeg."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def probe_video_info(video_path):
    """Đo thời lượng (giây) và kích thước (width, height) của video."""
    cmd = [get_ffmpeg_exe(), "-i", str(video_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    stderr = res.stderr

    dur = 0.0
    m_dur = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", stderr)
    if m_dur:
        dur = int(m_dur.group(1)) * 3600 + int(m_dur.group(2)) * 60 + float(m_dur.group(3))

    w, h = 0, 0
    m_res = re.search(r"Video:.*?,\s*(\d{2,5})x(\d{2,5})(?:\s|,|\[)", stderr)
    if m_res:
        w, h = int(m_res.group(1)), int(m_res.group(2))

    return {"duration_sec": round(dur, 2), "width": w, "height": h}


def format_mmss(seconds):
    """Chuyển số giây sang MM:SS (hoặc HH:MM:SS nếu >= 1 giờ)."""
    seconds = max(0, int(round(seconds)))
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def generate_survey_sheets(video_path, output_dir, interval=4.0, cols=5, rows=4, thumb_w=240):
    """
    Tạo lưới ảnh Contact Sheet có in mốc thời gian để AI và người dùng rà soát toàn bộ thao tác trong video.
    """
    video_path = Path(video_path)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    thumbs_dir = out_dir / "_thumbs_tmp"
    thumbs_dir.mkdir(parents=True, exist_ok=True)

    info = probe_video_info(video_path)
    duration = info["duration_sec"]
    if duration <= 0:
        raise RuntimeError(f"Không xác định được thời lượng của video: {video_path}")

    orig_w = info["width"] or 720
    orig_h = info["height"] or 1560
    scaled_w = int(round((orig_w * 1080.0 / orig_h) / 2.0)) * 2

    timestamps = []
    t = 0.5
    while t < duration:
        timestamps.append(t)
        t += interval

    print(f"-> Video: {video_path.name} ({orig_w}x{orig_h}, thời lượng {duration:.2f}s / {format_mmss(duration)})")
    print(f"-> Khi dựng 16:9 (cao 1080px), video dọc chiếm bề rộng: {scaled_w}px bên trái.")
    print(f"-> Đang trích xuất {len(timestamps)} khung hình khảo sát (mỗi {interval}s)...")

    ffmpeg = get_ffmpeg_exe()
    temp_thumbs = []
    for idx, ts in enumerate(timestamps):
        t_str = format_mmss(ts)
        raw_thumb = thumbs_dir / f"thumb_{idx+1:04d}.jpg"
        cmd = [
            ffmpeg,
            "-y",
            "-ss",
            f"{ts:.2f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            "-vf",
            f"scale={thumb_w}:-1",
            "-q:v",
            "4",
            str(raw_thumb),
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if raw_thumb.exists():
            temp_thumbs.append((ts, t_str, raw_thumb))

    if not temp_thumbs:
        raise RuntimeError("Không thể trích xuất khung hình khảo sát từ video.")

    with Image.open(temp_thumbs[0][2]) as sample_im:
        tw, th = sample_im.size

    per_sheet = cols * rows
    num_sheets = math.ceil(len(temp_thumbs) / per_sheet)
    sheet_paths = []
    pad = 12
    label_h = 28

    for s_idx in range(num_sheets):
        batch = temp_thumbs[s_idx * per_sheet : (s_idx + 1) * per_sheet]
        canvas_w = pad + cols * (tw + pad)
        canvas_h = pad + rows * (th + label_h + pad)
        sheet = Image.new("RGB", (canvas_w, canvas_h), (15, 23, 42))
        draw = ImageDraw.Draw(sheet)

        for b_idx, (ts, t_str, t_path) in enumerate(batch):
            r = b_idx // cols
            c = b_idx % cols
            x = pad + c * (tw + pad)
            y = pad + r * (th + label_h + pad)

            with Image.open(t_path) as im:
                sheet.paste(im.convert("RGB"), (x, y))

            draw.rectangle([(x, y + th), (x + tw, y + th + label_h)], fill=(30, 41, 59))
            draw.text((x + 8, y + th + 6), f"{t_str} ({int(round(ts))}s)", fill=(96, 165, 250))

        sheet_file = out_dir / f"sheet_{s_idx+1:02d}.jpg"
        sheet.save(sheet_file, "JPEG", quality=88)
        sheet_paths.append(str(sheet_file.resolve()))
        print(f"  [✓] Đã tạo Contact Sheet {s_idx+1}/{num_sheets}: {sheet_file}")

    # Dọn dẹp thư mục ảnh nhỏ tạm
    shutil.rmtree(thumbs_dir, ignore_errors=True)

    survey_data = {
        "video_path": str(video_path.resolve()),
        "duration_sec": duration,
        "duration_mmss": format_mmss(duration),
        "width": orig_w,
        "height": orig_h,
        "scaled_1080_width": scaled_w,
        "interval_sec": interval,
        "contact_sheets": sheet_paths,
    }
    survey_json = out_dir / "video_survey.json"
    with open(survey_json, "w", encoding="utf-8") as f:
        json.dump(survey_data, f, ensure_ascii=False, indent=2)

    # Tạo bản nháp manifest để AI điền nhanh phần thoại
    draft_manifest = {
        "video_path": str(video_path),
        "output_video": f"HD_HuongDan_{video_path.stem}.mp4",
        "work_dir": str(out_dir.parent / f"temp_video_{video_path.stem}"),
        "category_label": "HƯỚNG DẪN TÍNH NĂNG ỨNG DỤNG",
        "card_label": "LỜI THOẠI HƯỚNG DẪN",
        "intro": {
            "enabled": True,
            "duration": 10.0,
            "title_top": "HƯỚNG DẪN SỬ DỤNG",
            "title_main": "ỨNG DỤNG DI ĐỘNG (MOBILE APP)",
            "subtitle": "PHẦN 1: HƯỚNG DẪN THAO TÁC CÁC CHỨC NĂNG CHÍNH",
            "footer_note": "TÀI LIỆU VIDEO HƯỚNG DẪN THỰC HÀNH TRỰC QUAN",
            "voice_text": "Chào mừng quý vị và các bạn đến với video Hướng dẫn sử dụng ứng dụng di động.",
        },
        "tts": {
            "voice": "vi-VN-HoaiMyNeural",
            "gap_sec": 0.25,
            "max_speedup_pct": 30,
        },
        "parts": [
            {
                "part": 1,
                "title": "Tên phân hệ thứ nhất",
                "breadcrumb": "Đường dẫn: Trang chủ > Menu chính",
                "start": "00:00",
                "end": format_mmss(duration),
                "subs": [
                    {
                        "start": "00:00",
                        "end": format_mmss(min(20, duration)),
                        "text": "Điền lời thoại mô tả thao tác dựa trên Contact Sheet...",
                    }
                ],
            }
        ],
    }
    draft_path = out_dir / "draft_video_manifest.json"
    with open(draft_path, "w", encoding="utf-8") as f:
        json.dump(draft_manifest, f, ensure_ascii=False, indent=2)

    print(f"-> Đã lưu thông tin khảo sát: {survey_json}")
    print(f"-> Đã tạo khung manifest mẫu: {draft_path}")
    return survey_data


def main():
    parser = argparse.ArgumentParser(description="Khảo sát video màn hình điện thoại để tạo kịch bản lồng tiếng")
    parser.add_argument("--video", required=True, help="Đường dẫn file video quay màn hình (.mp4, .mov)")
    parser.add_argument("--output-dir", default="temp_video_survey", help="Thư mục lưu Contact Sheets và file khảo sát")
    parser.add_argument("--interval", type=float, default=4.0, help="Khoảng cách giây giữa các khung hình khảo sát (mặc định: 4.0s)")
    parser.add_argument("--cols", type=int, default=5, help="Số cột trên mỗi Contact Sheet (mặc định: 5)")
    parser.add_argument("--rows", type=int, default=4, help="Số hàng trên mỗi Contact Sheet (mặc định: 4)")

    args = parser.parse_args()
    generate_survey_sheets(
        args.video,
        args.output_dir,
        interval=args.interval,
        cols=args.cols,
        rows=args.rows,
    )


if __name__ == "__main__":
    main()

