#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Helper script: Khảo sát video, trích xuất khung hình chính xác và tạo Phone Mockup bo tròn góc.
Tự động thêm viền mỏng Titanium hiện đại và mask bo tròn góc màn hình điện thoại (alpha channel).
Hỗ trợ:
1. Khảo sát nhanh video bằng Contact Sheet (lưới ảnh có gắn mốc thời gian) để chọn đúng frame sạch.
2. Trích xuất đơn lẻ 1 timestamp (frame-accurate).
3. Trích xuất hàng loạt (Batch mode) từ file cấu hình JSON/TXT.
4. Cắt cúp phóng to vùng thao tác đặc thù (Zoom / Callout crop).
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
    from PIL import Image, ImageDraw, ImageFont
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
    """Lấy tổng thời lượng video (giây) bằng ffmpeg."""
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


def make_phone_mockup(screen_img_path, out_mockup_path, bezel=18, corner_r=72, screen_r=54):
    """
    Biến ảnh chụp màn hình điện thoại thành phone mockup cao cấp với viền bo góc mượt mà.
    """
    screen = Image.open(screen_img_path).convert("RGBA")
    sw, sh = screen.size

    w = sw + bezel * 2
    h = sh + bezel * 2

    mockup = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(mockup)

    # Khung viền ngoài Titanium tối màu
    draw.rounded_rectangle(
        [(0, 0), (w, h)],
        radius=corner_r,
        fill=(24, 28, 36, 255),
        outline=(55, 62, 75, 255),
        width=3,
    )
    draw.rounded_rectangle(
        [(4, 4), (w - 4, h - 4)],
        radius=corner_r - 4,
        outline=(10, 12, 16, 255),
        width=2,
    )

    # Mask bo góc màn hình bên trong
    screen_mask = Image.new("L", (sw, sh), 0)
    s_draw = ImageDraw.Draw(screen_mask)
    s_draw.rounded_rectangle([(0, 0), (sw, sh)], radius=screen_r, fill=255)
    screen.putalpha(screen_mask)

    # Ghép màn hình vào khung viền
    mockup.paste(screen, (bezel, bezel), screen)

    out_dir = os.path.dirname(os.path.abspath(out_mockup_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    mockup.save(out_mockup_path, "PNG")
    return out_mockup_path


def extract_frame_accurate(video_path, timestamp, out_raw_path):
    """
    Trích xuất đúng 1 frame tại vị trí timestamp bằng ffmpeg (frame-accurate seek).
    Lưu ý quan trọng: Đặt -i trước -ss để đảm bảo lấy chuẩn trạng thái màn hình không bị lệch keyframe.
    """
    out_dir = os.path.dirname(os.path.abspath(out_raw_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    cmd = [
        get_ffmpeg_exe(),
        "-y",
        "-i",
        video_path,
        "-ss",
        str(timestamp),
        "-frames:v",
        "1",
        out_raw_path,
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if res.returncode != 0 or not os.path.exists(out_raw_path):
        raise RuntimeError(f"FFmpeg thất bại khi trích xuất tại timestamp: {timestamp}")
    return out_raw_path


def crop_screen_region(img_path, out_crop_path, crop_box=None, region_preset=None):
    """
    Cắt vùng trọng tâm trên ảnh màn hình để làm ảnh Callout / Phóng to thao tác.
    crop_box: tuple (x1, y1, x2, y2) hoặc chuỗi 'x1,y1,x2,y2'
    region_preset: 'top', 'bottom', 'center', 'quick_access'
    """
    im = Image.open(img_path)
    w, h = im.size

    if crop_box:
        if isinstance(crop_box, str):
            parts = [float(x.strip()) for x in crop_box.split(",")]
            if all(0.0 <= p <= 1.0 for p in parts):
                box = (int(parts[0] * w), int(parts[1] * h), int(parts[2] * w), int(parts[3] * h))
            else:
                box = tuple(int(p) for p in parts)
        else:
            box = crop_box
    elif region_preset == "top":
        box = (0, 0, w, int(h * 0.35))
    elif region_preset == "bottom":
        box = (0, int(h * 0.65), w, h)
    elif region_preset == "center":
        box = (0, int(h * 0.25), w, int(h * 0.75))
    elif region_preset == "quick_access":
        box = (0, int(h * 0.32), w, int(h * 0.58))
    else:
        box = (0, 0, w, h)

    cropped = im.crop(box)
    out_dir = os.path.dirname(os.path.abspath(out_crop_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    cropped.save(out_crop_path)
    return out_crop_path


def generate_contact_sheets(video_path, output_dir, interval=5.0, cols=5, rows=4, thumb_w=240):
    """
    Tạo bộ ảnh lưới (Contact Sheets) có in sẵn mốc thời gian HH:MM:SS trên từng khung hình,
    giúp rà soát toàn bộ video và chọn đúng giây có giao diện sạch nhất trước khi trích xuất mockup.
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

    sample_im = Image.open(temp_thumbs[0][2])
    tw, th = sample_im.size
    sample_im.close()

    per_sheet = cols * rows
    num_sheets = math.ceil(len(temp_thumbs) / per_sheet)
    sheet_paths = []
    pad = 12
    label_h = 28

    for s_idx in range(num_sheets):
        batch = temp_thumbs[s_idx * per_sheet : (s_idx + 1) * per_sheet]
        canvas_w = pad + cols * (tw + pad)
        canvas_h = pad + rows * (th + label_h + pad)
        sheet = Image.new("RGB", (canvas_w, canvas_h), (20, 28, 44))
        draw = ImageDraw.Draw(sheet)

        for b_idx, (ts, t_str, t_path) in enumerate(batch):
            r = b_idx // cols
            c = b_idx % cols
            x = pad + c * (tw + pad)
            y = pad + r * (th + label_h + pad)

            with Image.open(t_path) as im:
                sheet.paste(im.convert("RGB"), (x, y))

            draw.rectangle([(x, y + th), (x + tw, y + th + label_h)], fill=(15, 23, 42))
            draw.text((x + 8, y + th + 6), f"{t_str} ({int(ts)}s)", fill=(242, 177, 12))

        sheet_file = os.path.join(output_dir, f"contact_sheet_{s_idx+1:02d}.jpg")
        sheet.save(sheet_file, "JPEG", quality=88)
        sheet_paths.append(os.path.abspath(sheet_file))
        print(f"  [✓] Đã tạo Contact Sheet {s_idx+1}/{num_sheets}: {sheet_file}")

    manifest_path = os.path.join(output_dir, "contact_sheets_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "video": os.path.abspath(video_path),
                "duration_sec": round(duration, 2),
                "interval_sec": interval,
                "contact_sheets": sheet_paths,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"-> Hoàn tất khảo sát video! Xem các file contact_sheet_*.jpg tại: {output_dir}")
    return sheet_paths


def process_batch(video_path, batch_file, output_dir, no_mockup=False):
    """
    Xử lý hàng loạt các khung hình từ file JSON hoặc file text.
    """
    os.makedirs(output_dir, exist_ok=True)
    items = []
    if batch_file.endswith(".json"):
        with open(batch_file, "r", encoding="utf-8") as f:
            items = json.load(f)
    else:
        with open(batch_file, "r", encoding="utf-8") as f:
            for idx, line in enumerate(f):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split(",")
                ts = parts[0].strip()
                name = parts[1].strip() if len(parts) > 1 else f"mockup_{idx+1:02d}.png"
                crop = parts[2].strip() if len(parts) > 2 else None
                items.append({"timestamp": ts, "filename": name, "crop_region": crop})

    print(f"-> Bắt đầu xử lý hàng loạt ({len(items)} mục)...")
    results = []
    for idx, item in enumerate(items):
        ts = item.get("timestamp")
        fname = item.get("filename", f"mockup_{idx+1:02d}.png")
        crop_reg = item.get("crop_region")
        crop_box = item.get("crop_box")
        out_path = os.path.join(output_dir, fname)
        temp_raw = out_path + ".temp.png"
        try:
            extract_frame_accurate(video_path, ts, temp_raw)
            if crop_reg or crop_box:
                crop_screen_region(temp_raw, temp_raw, crop_box=crop_box, region_preset=crop_reg)
            if no_mockup or item.get("no_mockup", False):
                os.replace(temp_raw, out_path)
            else:
                make_phone_mockup(temp_raw, out_path)
            results.append({
                "index": idx + 1,
                "timestamp": ts,
                "mockup_path": os.path.abspath(out_path),
            })
            print(f"  [✓] Đã tạo {idx+1}/{len(items)}: {ts} -> {fname}")
        finally:
            if os.path.exists(temp_raw):
                os.remove(temp_raw)

    manifest_path = os.path.join(output_dir, "batch_mockups_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"-> Hoàn thành hàng loạt. Đã lưu danh mục: {manifest_path}")
    return results


def main():
    parser = argparse.ArgumentParser(description="Khảo sát video, trích xuất và tạo Mockup điện thoại từ video")
    parser.add_argument("--video", required=True, help="Đường dẫn file video đầu vào (.mp4, .mov)")
    parser.add_argument("--timestamp", help="Timestamp cần trích xuất (vd: 00:01:25 hoặc 85)")
    parser.add_argument("--output", help="Đường dẫn file ảnh mockup xuất ra (.png)")
    parser.add_argument("--raw-out", default="", help="Tùy chọn lưu lại ảnh màn hình gốc chưa ghép khung")
    parser.add_argument("--batch-file", help="File cấu hình trích xuất hàng loạt (.json hoặc .txt)")
    parser.add_argument("--output-dir", default="real_shots", help="Thư mục xuất ảnh khi chạy chế độ hàng loạt hoặc khảo sát")
    parser.add_argument("--crop-region", choices=["top", "bottom", "center", "quick_access"], help="Tùy chọn cắt cúp vùng trọng tâm")
    parser.add_argument("--crop-box", help="Tọa độ cắt tùy chỉnh 'x1,y1,x2,y2' (pixel hoặc tỉ lệ 0..1)")
    parser.add_argument("--no-mockup", action="store_true", help="Chỉ trích xuất/cắt ảnh gốc, không ghép khung điện thoại")
    parser.add_argument("--contact-sheet", action="store_true", help="Tạo lưới ảnh Contact Sheet có gắn mốc thời gian để khảo sát toàn bộ video")
    parser.add_argument("--interval", type=float, default=5.0, help="Khoảng cách giây giữa các khung hình khi tạo Contact Sheet (mặc định: 5.0s)")

    args = parser.parse_args()

    # 1. Chế độ khảo sát video bằng Contact Sheet
    if args.contact_sheet:
        generate_contact_sheets(args.video, args.output_dir, interval=args.interval)
        return

    # 2. Chế độ trích xuất hàng loạt
    if args.batch_file and os.path.exists(args.batch_file):
        process_batch(args.video, args.batch_file, args.output_dir, no_mockup=args.no_mockup)
        return

    # 3. Chế độ trích xuất đơn lẻ
    if not args.timestamp or not args.output:
        print("Vui lòng chỉ định (--timestamp và --output), hoặc --batch-file, hoặc --contact-sheet.")
        return

    temp_raw = args.raw_out if args.raw_out else args.output + ".temp_raw.png"
    try:
        print(f"-> Đang trích xuất frame tại {args.timestamp} từ {args.video}...")
        extract_frame_accurate(args.video, args.timestamp, temp_raw)

        if args.crop_region or args.crop_box:
            crop_screen_region(temp_raw, temp_raw, crop_box=args.crop_box, region_preset=args.crop_region)

        if args.no_mockup:
            out_dir = os.path.dirname(os.path.abspath(args.output))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)
            if temp_raw != args.output:
                with Image.open(temp_raw) as im:
                    im.save(args.output)
            print(f"-> Đã trích xuất ảnh thành công: {args.output}")
        else:
            print("-> Đang ghép khung smartphone viền mỏng bo góc...")
            make_phone_mockup(temp_raw, args.output)
            print(f"-> Đã tạo thành công mockup: {args.output}")
    finally:
        if not args.raw_out and os.path.exists(temp_raw) and temp_raw != args.output:
            os.remove(temp_raw)


if __name__ == "__main__":
    main()
