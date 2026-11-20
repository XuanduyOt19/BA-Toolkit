#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Helper script: Tự động khảo sát và trích xuất các khung hình / slide trình chiếu / bảng biểu chính từ video bài giảng đào tạo.
Hỗ trợ:
1. Khảo sát toàn bộ video bằng Contact Sheet (lưới ảnh có gắn mốc thời gian HH:MM:SS).
2. Trích xuất chính xác theo mốc thời gian (Timestamps list hoặc File).
3. Tự động phát hiện chuyển cảnh bài giảng (Scene Detection thực thi đúng bộ lọc khoảng cách min_interval và ghi nhận timestamp).
4. Xuất file manifest JSON chứa danh sách ảnh đã trích xuất để nạp vào slide builder.
"""

import os
import re
import sys
import math
import json
import shutil
import argparse
import subprocess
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


def get_video_duration(video_path):
    """Lấy tổng thời lượng video (giây)."""
    cmd = [get_ffmpeg_exe(), "-i", video_path]
    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res.stderr)
    if m:
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    return 0.0


def format_timestamp(seconds):
    """Chuyển số giây sang chuỗi HH:MM:SS."""
    seconds = max(0, int(round(seconds)))
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def extract_keyframes_by_timestamps(video_path, timestamps_list, output_dir, prefix="slide_frame"):
    """
    Trích xuất các khung hình theo danh sách mốc thời gian chỉ định.
    timestamps_list: list các chuỗi "HH:MM:SS" hoặc số giây float.
    """
    os.makedirs(output_dir, exist_ok=True)
    extracted = []
    print(f"-> Bắt đầu trích xuất {len(timestamps_list)} mốc thời gian từ video...")
    for idx, ts in enumerate(timestamps_list):
        out_name = f"{prefix}_{idx+1:03d}.png"
        out_path = os.path.join(output_dir, out_name)
        cmd = [
            get_ffmpeg_exe(),
            "-y",
            "-i",
            video_path,
            "-ss",
            str(ts),
            "-frames:v",
            "1",
            out_path,
        ]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode == 0 and os.path.exists(out_path):
            extracted.append({
                "index": idx + 1,
                "timestamp": str(ts),
                "image_path": os.path.abspath(out_path),
                "filename": out_name,
            })
            print(f"  [✓] Khung hình {idx+1}/{len(timestamps_list)}: {ts} -> {out_name}")
        else:
            print(f"  [✗] Lỗi khi trích xuất tại mốc thời gian: {ts}")

    manifest_file = os.path.join(output_dir, "extracted_keyframes_manifest.json")
    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(extracted, f, ensure_ascii=False, indent=2)
    print(f"-> Đã ghi danh mục khung hình: {manifest_file}")
    return extracted


def detect_scene_changes(video_path, output_dir, threshold=0.35, min_interval=5.0):
    """
    Tự động dò tìm các vị trí chuyển đổi slide / bảng biểu trong video bài giảng.
    threshold: Độ biến thiên khung hình để coi là chuyển cảnh (0.3 - 0.4 thích hợp cho slide).
    min_interval: Khoảng thời gian tối thiểu (giây) giữa 2 cảnh để chống trùng lặp frame.
    """
    os.makedirs(output_dir, exist_ok=True)
    out_pattern = os.path.join(output_dir, "scene_%03d.png")

    # Kết hợp kiểm tra ngưỡng scene và khoảng cách thời gian tối thiểu min_interval + showinfo để lấy timestamp
    select_expr = (
        f"select='gt(scene\\,{threshold})*(isnan(prev_selected_t)+gte(t-prev_selected_t\\,{min_interval}))',"
        f"showinfo"
    )

    cmd = [
        get_ffmpeg_exe(),
        "-y",
        "-i",
        video_path,
        "-vf",
        select_expr,
        "-fps_mode",
        "vfr",
        out_pattern,
    ]
    print(f"-> Đang chạy phân tích chuyển cảnh tự động (ngưỡng={threshold}, khoảng cách tối thiểu={min_interval}s)...")
    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if res.returncode != 0:
        cmd[6] = "-vsync"
        res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")

    pts_times = [float(x) for x in re.findall(r"pts_time:(\d+(?:\.\d+)?)", res.stderr)]
    found = sorted([
        os.path.join(output_dir, f)
        for f in os.listdir(output_dir)
        if f.startswith("scene_") and f.endswith(".png")
    ])
    print(f"-> Đã phát hiện và xuất {len(found)} khung hình chuyển cảnh.")

    manifest_data = []
    for idx, fpath in enumerate(found):
        ts_sec = pts_times[idx] if idx < len(pts_times) else 0.0
        manifest_data.append({
            "index": idx + 1,
            "timestamp": format_timestamp(ts_sec),
            "timestamp_sec": round(ts_sec, 2),
            "image_path": os.path.abspath(fpath),
            "filename": os.path.basename(fpath),
        })

    manifest_file = os.path.join(output_dir, "extracted_keyframes_manifest.json")
    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, ensure_ascii=False, indent=2)
    print(f"-> Đã lưu danh sách cảnh vào: {manifest_file}")
    return manifest_data


def generate_contact_sheets(video_path, output_dir, interval=10.0, cols=4, rows=4, thumb_w=320):
    """
    Tạo lưới ảnh Contact Sheet có in mốc thời gian để giảng viên / AI rà soát nhanh nội dung bài giảng.
    """
    os.makedirs(output_dir, exist_ok=True)
    duration = get_video_duration(video_path)
    if duration <= 0:
        raise RuntimeError(f"Không xác định được thời lượng của video: {video_path}")

    timestamps = []
    t = 1.0
    while t < duration:
        timestamps.append(t)
        t += interval

    print(f"-> Thời lượng video: {duration:.1f}s. Đang trích xuất {len(timestamps)} khung hình khảo sát (mỗi {interval}s)...")
    temp_thumbs = []
    for idx, ts in enumerate(timestamps):
        t_str = format_timestamp(ts)
        raw_thumb = os.path.join(output_dir, f"thumb_{idx+1:03d}_{t_str.replace(':', '-')}.jpg")
        cmd = [
            get_ffmpeg_exe(),
            "-y",
            "-ss",
            str(ts),
            "-i",
            video_path,
            "-frames:v",
            "1",
            "-vf",
            f"scale={thumb_w}:-1",
            "-q:v",
            "4",
            raw_thumb,
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(raw_thumb):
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
        sheet = Image.new("RGB", (canvas_w, canvas_h), (15, 42, 74))
        draw = ImageDraw.Draw(sheet)

        for b_idx, (ts, t_str, t_path) in enumerate(batch):
            r = b_idx // cols
            c = b_idx % cols
            x = pad + c * (tw + pad)
            y = pad + r * (th + label_h + pad)

            with Image.open(t_path) as im:
                sheet.paste(im.convert("RGB"), (x, y))

            draw.rectangle([(x, y + th), (x + tw, y + th + label_h)], fill=(10, 25, 47))
            draw.text((x + 8, y + th + 6), f"{t_str} ({int(ts)}s)", fill=(20, 184, 166))

        sheet_file = os.path.join(output_dir, f"lecture_contact_sheet_{s_idx+1:02d}.jpg")
        sheet.save(sheet_file, "JPEG", quality=88)
        sheet_paths.append(os.path.abspath(sheet_file))
        print(f"  [✓] Đã tạo Contact Sheet {s_idx+1}/{num_sheets}: {sheet_file}")

    return sheet_paths


def main():
    parser = argparse.ArgumentParser(description="Khảo sát & trích xuất khung hình bài giảng từ video đào tạo")
    parser.add_argument("--video", required=True, help="Đường dẫn file video bài giảng (.mp4, .mov)")
    parser.add_argument("--output-dir", required=True, help="Thư mục lưu các ảnh trích xuất")
    parser.add_argument("--timestamps", default="", help="Chuỗi mốc thời gian cách nhau bằng dấu phẩy (vd: '00:00:15,00:02:40,00:05:10')")
    parser.add_argument("--timestamps-file", default="", help="Đường dẫn file text chứa danh sách timestamps (mỗi dòng 1 mốc)")
    parser.add_argument("--auto-scene", action="store_true", help="Bật tự động dò tìm chuyển cảnh có lọc khoảng cách min-interval")
    parser.add_argument("--threshold", type=float, default=0.35, help="Ngưỡng nhạy phát hiện chuyển cảnh (mặc định: 0.35)")
    parser.add_argument("--min-interval", type=float, default=5.0, help="Khoảng cách tối thiểu giữa 2 cảnh phát hiện (giây)")
    parser.add_argument("--contact-sheet", action="store_true", help="Tạo lưới ảnh Contact Sheet kèm timestamp để rà soát nhanh video")
    parser.add_argument("--interval", type=float, default=10.0, help="Khoảng cách giây khi tạo Contact Sheet (mặc định: 10.0s)")

    args = parser.parse_args()

    if args.contact_sheet:
        generate_contact_sheets(args.video, args.output_dir, interval=args.interval)
        return

    ts_list = []
    if args.timestamps:
        ts_list = [t.strip() for t in args.timestamps.split(",") if t.strip()]
    elif args.timestamps_file and os.path.exists(args.timestamps_file):
        with open(args.timestamps_file, "r", encoding="utf-8") as f:
            ts_list = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

    if ts_list:
        extract_keyframes_by_timestamps(args.video, ts_list, args.output_dir)
    elif args.auto_scene:
        detect_scene_changes(args.video, args.output_dir, threshold=args.threshold, min_interval=args.min_interval)
    else:
        print("Vui lòng chỉ định --timestamps, --timestamps-file, --auto-scene hoặc --contact-sheet.")


if __name__ == "__main__":
    main()
