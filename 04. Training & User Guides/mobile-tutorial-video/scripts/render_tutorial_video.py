#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Helper script (Bước 3): Kết xuất Video Hướng dẫn 16:9 (1920x1080) từ Video màn hình dọc + Manifest JSON.
- Cảnh 1 (Intro 10s tùy chọn): Màn hình tiêu đề tối giản sang trọng, tự động dùng textfile UTF-8 tránh lỗi escape.
- Cảnh 2 (Main Demo):
  + Tự động đo tỷ lệ video dọc để tính đúng chiều rộng khi scale cao 1080px (tương thích mọi điện thoại iOS/Android).
  + Khung thẻ nội dung bên phải hiển thị: Category, Huy hiệu PHẦN X (xanh dương), Tiêu đề phân hệ (tím nhạt),
    Thanh Đường dẫn ("Đường dẫn: ...") và Khối Lời thoại hướng dẫn đồng bộ từng giây với giọng đọc AI via libass (.ass).
  + Tùy chọn bật khung viền highlight vàng tại tọa độ chạm nếu cấu hình 'highlights' được cung cấp.
- Hỗ trợ --test-seconds N để xuất nhanh đoạn test kiểm tra bố cục và --verify-frame để chụp ảnh kiểm chứng.
"""

import os
import re
import sys
import json
import time
import shutil
import textwrap
import argparse
import subprocess
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def get_ffmpeg_exe():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def find_bold_font():
    """Tìm font chữ hỗ trợ tiếng Việt tốt nhất trên hệ thống."""
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return ""


def probe_video_info(video_path):
    cmd = [get_ffmpeg_exe(), "-i", str(video_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    stderr = res.stderr
    dur = 0.0
    m_dur = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", stderr)
    if m_dur:
        dur = int(m_dur.group(1)) * 3600 + int(m_dur.group(2)) * 60 + float(m_dur.group(3))
    w, h = 720, 1560
    m_res = re.search(r"Video:.*?,\s*(\d{2,5})x(\d{2,5})(?:\s|,|\[)", stderr)
    if m_res:
        w, h = int(m_res.group(1)), int(m_res.group(2))
    return {"duration_sec": dur, "width": w, "height": h}


def parse_time_val(val):
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    parts = s.split(":")
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    return float(s)


def sec_to_ass_time(sec):
    sec = max(0.0, float(sec))
    hours = int(sec // 3600)
    minutes = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        cs = 99
    return f"{hours}:{minutes:02d}:{s:02d}.{cs:02d}"


def escape_ffmpeg_path(p):
    """Escape đường dẫn cho FFmpeg filter trên Windows."""
    s = str(Path(p).resolve()).replace("\\", "/")
    return s.replace(":", r"\:")


def resolve_video_path(video_str, manifest_dir):
    p = Path(video_str)
    if p.is_absolute() and p.exists():
        return p
    cand = manifest_dir / video_str
    if cand.exists():
        return cand
    return p


def generate_ass_overlay(manifest, timeline_data, ass_path, scaled_w, total_duration):
    """
    Tạo file phụ đề ASS chứa toàn bộ huy hiệu Phân hệ, Đường dẫn và Khối Lời thoại hướng dẫn.
    Tự động căn tọa độ bên phải dựa trên bề rộng scaled_w của video màn hình dọc.
    """
    card_x = max(scaled_w + 80, 560)
    card_w = 1920 - card_x - 80
    text_x = card_x + 55
    bread_x = card_x + 22

    # Ước lượng số ký tự/dòng an toàn theo bề rộng thẻ thoại (mỗi ký tự 34pt ~ 17px)
    wrap_chars = max(36, int((card_w - 110) / 17.5))

    category_label = manifest.get("category_label", "HƯỚNG DẪN TÍNH NĂNG ỨNG DỤNG")
    card_label = manifest.get("card_label", "LỜI THOẠI HƯỚNG DẪN")
    total_time_str = sec_to_ass_time(total_duration)

    header = f"""[Script Info]
Title: {manifest.get('intro', {}).get('title_main', 'Mobile App Tutorial Video')}
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Category,Segoe UI,20,&H008B7464,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: PartBadge,Segoe UI,26,&H00FFFFFF,&H000000FF,&H00C06515,&H00C06515,1,0,0,0,100,100,0,0,3,10,0,7,0,0,0,1
Style: TitleBadge,Segoe UI,24,&H00AF401E,&H000000FF,&H00FEAEDB,&H00FEAEDB,1,0,0,0,100,100,0,0,3,10,0,7,0,0,0,1
Style: Breadcrumb,Segoe UI,22,&H008A3A1E,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CardLabel,Segoe UI,18,&H008B7464,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Narration,Segoe UI,34,&H002A170F,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,{total_time_str},Category,,0,0,0,,{{\\pos({card_x},125)}}{category_label}
Dialogue: 0,0:00:00.00,{total_time_str},CardLabel,,0,0,0,,{{\\pos({text_x},355)}}{card_label}
"""

    events = []
    parts = manifest.get("parts", [])
    for p_idx, p in enumerate(parts):
        p_num = int(p["part"])
        p_title = p["title"].strip()
        p_bread = p.get("breadcrumb", "").strip()
        if p_bread and not p_bread.lower().startswith("đường dẫn"):
            p_bread = f"Đường dẫn: {p_bread}"

        st_val = parse_time_val(p["start"])
        if p_idx + 1 < len(parts):
            en_val = parse_time_val(p.get("end", parts[p_idx + 1]["start"]))
        else:
            en_val = total_duration

        st_str = sec_to_ass_time(st_val)
        en_str = sec_to_ass_time(en_val)

        # Tránh đè Badge tiêu đề khi số phần có 2 chữ số (vd: PHẦN 10+)
        title_badge_x = card_x + (182 if p_num >= 10 else 165)
        events.append(f"Dialogue: 1,{st_str},{en_str},PartBadge,,0,0,0,,{{\\pos({card_x},175)}}  PHẦN {p_num}  ")
        events.append(f"Dialogue: 1,{st_str},{en_str},TitleBadge,,0,0,0,,{{\\pos({title_badge_x},178)}}  {p_title.upper()}  ")
        if p_bread:
            events.append(f"Dialogue: 1,{st_str},{en_str},Breadcrumb,,0,0,0,,{{\\pos({bread_x},246)}}{p_bread}")

    # Danh sách lời thoại (ưu tiên mốc play_start từ timeline_resolved nếu có)
    flat_subs = []
    if timeline_data and timeline_data.get("subs"):
        for s in timeline_data["subs"]:
            flat_subs.append({
                "start": float(s.get("play_start", s["orig_start"])),
                "text": s["text"],
            })
    else:
        for p in parts:
            for s in p.get("subs", []):
                flat_subs.append({
                    "start": parse_time_val(s["start"]),
                    "text": s["text"],
                })

    for i, s in enumerate(flat_subs):
        st_val = s["start"]
        en_val = flat_subs[i + 1]["start"] if i + 1 < len(flat_subs) else total_duration
        if en_val <= st_val:
            en_val = min(total_duration, st_val + 2.0)

        wrapped_lines = textwrap.wrap(s["text"], width=wrap_chars)
        joiner = r"\N\N" if len(wrapped_lines) <= 5 else r"\N"
        ass_text = joiner.join(wrapped_lines)
        events.append(
            f"Dialogue: 2,{sec_to_ass_time(st_val)},{sec_to_ass_time(en_val)},Narration,,0,0,0,,{{\\pos({text_x},410)}}{ass_text}"
        )

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")

    print(f"-> Đã tạo file overlay ASS ({len(events)} sự kiện): {ass_path}")
    return card_x, card_w


def render_intro_clip(manifest, work_dir, intro_audio_path, intro_out_path):
    """Render màn hình giới thiệu Intro (mặc định 10s)."""
    intro_cfg = manifest.get("intro", {})
    dur = float(intro_cfg.get("duration", 10.0))
    font_path = find_bold_font()
    font_arg = f"fontfile='{escape_ffmpeg_path(font_path)}':" if font_path else "font='Arial':"

    t1_file = work_dir / "intro_t1.txt"
    t2_file = work_dir / "intro_t2.txt"
    t3_file = work_dir / "intro_t3.txt"
    t4_file = work_dir / "intro_t4.txt"

    t1_file.write_text(intro_cfg.get("title_top", "HƯỚNG DẪN SỬ DỤNG"), encoding="utf-8")
    t2_file.write_text(intro_cfg.get("title_main", "MOBILE APP"), encoding="utf-8")
    t3_file.write_text(f"  {intro_cfg.get('subtitle', 'TỔNG QUAN CÁC CHỨC NĂNG CHÍNH')}  ", encoding="utf-8")
    t4_file.write_text(intro_cfg.get("footer_note", "HỆ THỐNG HƯỚNG DẪN THỰC HÀNH TRỰC QUAN"), encoding="utf-8")

    filters = [
        f"color=c=0xF8FAFC:s=1920x1080:d={dur}[bg]",
        "[bg]drawbox=x=210:y=160:w=1500:h=760:color=white:t=fill[c1]",
        "[c1]drawbox=x=210:y=160:w=1500:h=760:color=0xCBD5E1:t=2[c2]",
        "[c2]drawbox=x=210:y=160:w=1500:h=12:color=0x1565C0:t=fill[c3]",
        f"[c3]drawtext={font_arg}textfile='{t1_file.name}':fontsize=36:fontcolor=0x1565C0:x=(w-text_w)/2:y=310[t1]",
        f"[t1]drawtext={font_arg}textfile='{t2_file.name}':fontsize=54:fontcolor=0x0F172A:x=(w-text_w)/2:y=410[t2]",
        "[t2]drawbox=x=810:y=510:w=300:h=4:color=0x2563EB:t=fill[div]",
        f"[div]drawtext={font_arg}textfile='{t3_file.name}':fontsize=30:fontcolor=0x1E40AF:box=1:boxcolor=0xDBEAFE:boxborderw=16:x=(w-text_w)/2:y=580[t3]",
        f"[t3]drawtext={font_arg}textfile='{t4_file.name}':fontsize=20:fontcolor=0x64748B:x=(w-text_w)/2:y=760[vout]",
    ]

    ffmpeg = get_ffmpeg_exe()
    has_audio = intro_audio_path and Path(intro_audio_path).exists()
    if has_audio:
        audio_filter = "[1:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=800|800,apad[aout]"
        cmd = [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", f"color=c=0xF8FAFC:s=1920x1080:d={dur}:r=30",
            "-i", str(Path(intro_audio_path).resolve()),
            "-filter_complex", ";".join(filters) + ";" + audio_filter,
            "-map", "[vout]", "-map", "[aout]",
        ]
    else:
        cmd = [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", f"color=c=0xF8FAFC:s=1920x1080:d={dur}:r=30",
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
            "-filter_complex", ";".join(filters),
            "-map", "[vout]", "-map", "1:a",
        ]

    cmd.extend([
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}",
        str(intro_out_path.resolve()),
    ])

    print(f" -> Đang render Intro ({dur}s)...")
    res = subprocess.run(cmd, cwd=str(work_dir), capture_output=True, text=True, errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Lỗi render Intro:\n{res.stderr[-800:]}")
    print(f" [✓] Đã tạo Intro: {intro_out_path.name}")


def render_main_demo_clip(
    manifest,
    video_path,
    master_audio_path,
    ass_path,
    work_dir,
    main_out_path,
    scaled_w,
    card_x,
    card_w,
    test_seconds=None,
):
    """Render video demo chính chuẩn 16:9 (Video dọc bên trái + Thẻ thuyết minh ASS bên phải)."""
    hl_filters = []
    for hl in manifest.get("highlights", []):
        en = f"between(t,{hl['start']},{hl['end']})"
        hl_filters.append(
            f"drawbox=x={hl['x']}:y={hl['y']}:w={hl['w']}:h={hl['h']}:color=yellow:t=4:enable='{en}'"
        )
    hl_chain = (",".join(hl_filters) + ",") if hl_filters else ""

    filter_chain = (
        f"scale=-2:1080,"
        f"pad=1920:1080:0:0:color=0xF8FAFC,"
        f"{hl_chain}"
        f"drawbox=x={scaled_w}:y=0:w=2:h=1080:color=0xCBD5E1:t=fill,"
        f"drawbox=x={card_x}:y=230:w={card_w}:h=52:color=0xEFF6FF:t=fill,"
        f"drawbox=x={card_x}:y=230:w={card_w}:h=52:color=0xBFDBFE:t=1,"
        f"drawbox=x={card_x}:y=230:w=6:h=52:color=0x2563EB:t=fill,"
        f"drawbox=x={card_x}:y=310:w={card_w}:h=600:color=white:t=fill,"
        f"drawbox=x={card_x}:y=310:w={card_w}:h=600:color=0xCBD5E1:t=2,"
        f"drawbox=x={card_x}:y=310:w=8:h=600:color=0x1565C0:t=fill,"
        f"subtitles='{ass_path.name}'"
    )

    ffmpeg = get_ffmpeg_exe()
    has_audio = master_audio_path and Path(master_audio_path).exists()
    cmd = [ffmpeg, "-y", "-i", str(video_path.resolve())]
    if has_audio:
        cmd.extend(["-i", str(Path(master_audio_path).resolve())])
    else:
        cmd.extend(["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"])

    cmd.extend([
        "-vf", filter_chain,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-r", "30",
    ])
    if test_seconds:
        cmd.extend(["-t", str(test_seconds)])
    else:
        cmd.append("-shortest")
    cmd.append(str(main_out_path.resolve()))

    print(" -> Đang render Main Demo Video...")
    t0 = time.time()
    res = subprocess.run(cmd, cwd=str(work_dir), capture_output=True, text=True, errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Lỗi render Main Demo:\n{res.stderr[-1000:]}")
    print(f" [✓] Đã render Main Demo trong {time.time()-t0:.1f}s: {main_out_path.name}")


def concat_intro_and_main(intro_video, main_video, final_output):
    """Ghép nối Intro + Main Video thành file Master 16:9 hoàn chỉnh."""
    ffmpeg = get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y",
        "-i", str(intro_video.resolve()),
        "-i", str(main_video.resolve()),
        "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        str(final_output.resolve()),
    ]
    print(" -> Đang ghép nối Intro + Main thành Video Master...")
    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Lỗi ghép nối video:\n{res.stderr[-800:]}")
    sz_mb = final_output.stat().st_size / (1024 * 1024)
    print(f"-> [HOÀN TẤT] Đã xuất Video HDSD 16:9: {final_output.resolve()} ({sz_mb:.2f} MB)")


def export_verify_frame(video_path, sec, out_jpg):
    cmd = [
        get_ffmpeg_exe(), "-y",
        "-ss", str(sec),
        "-i", str(video_path.resolve()),
        "-frames:v", "1", "-q:v", "2",
        str(out_jpg.resolve()),
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if out_jpg.exists():
        print(f"-> [KIỂM TRA] Đã xuất khung hình kiểm chứng tại {sec}s: {out_jpg.resolve()}")


def main():
    parser = argparse.ArgumentParser(description="Kết xuất Video HDSD Mobile App 16:9 có lồng tiếng AI & thẻ ASS")
    parser.add_argument("--config", required=True, help="Đường dẫn file video_manifest.json")
    parser.add_argument("--output", default=None, help="Đường dẫn file MP4 đầu ra")
    parser.add_argument("--skip-intro", action="store_true", help="Bỏ qua màn hình Intro 10s")
    parser.add_argument("--test-seconds", type=float, default=None, help="Chỉ render nhanh N giây đầu của phần demo để kiểm tra")
    parser.add_argument("--verify-frame", type=float, default=None, help="Xuất thêm 1 ảnh JPG tại giây thứ X trên video thành phẩm")

    args = parser.parse_args()
    manifest_path = Path(args.config).resolve()
    manifest_dir = manifest_path.parent
    with open(manifest_path, "r", encoding="utf-8-sig") as f:
        manifest = json.load(f)

    video_path = resolve_video_path(manifest["video_path"], manifest_dir)
    info = probe_video_info(video_path)
    total_dur = info["duration_sec"]
    if total_dur <= 0:
        raise RuntimeError(f"Không xác định được thời lượng video: {video_path}")

    scaled_w = int(round((info["width"] * 1080.0 / info["height"]) / 2.0)) * 2
    work_dir = Path(manifest.get("work_dir") or (manifest_dir / f"temp_video_{video_path.stem}"))
    if not work_dir.is_absolute():
        work_dir = (manifest_dir / work_dir).resolve()
    work_dir.mkdir(parents=True, exist_ok=True)

    timeline_json = work_dir / "timeline_resolved.json"
    timeline_data = None
    if timeline_json.exists():
        with open(timeline_json, "r", encoding="utf-8") as f:
            timeline_data = json.load(f)

    master_audio = (
        Path(timeline_data["master_audio"])
        if timeline_data and timeline_data.get("master_audio")
        else work_dir / "voiceover_main.aac"
    )
    intro_audio = (
        Path(timeline_data["intro_audio"])
        if timeline_data and timeline_data.get("intro_audio")
        else work_dir / "intro_voice.mp3"
    )

    ass_path = work_dir / "master_overlay.ass"
    eff_dur = min(total_dur, args.test_seconds) if args.test_seconds else total_dur
    card_x, card_w = generate_ass_overlay(manifest, timeline_data, ass_path, scaled_w, eff_dur)

    if args.output:
        final_output = Path(args.output)
        if not final_output.is_absolute():
            final_output = (Path.cwd() / final_output).resolve()
    else:
        out_name = manifest.get("output_video", f"HD_HuongDan_{video_path.stem}.mp4")
        final_output = Path(out_name)
        if not final_output.is_absolute():
            final_output = (manifest_dir / final_output).resolve()
    final_output.parent.mkdir(parents=True, exist_ok=True)

    use_intro = (not args.skip_intro) and manifest.get("intro", {}).get("enabled", True)
    main_video = work_dir / "main_demo.mp4"
    render_main_demo_clip(
        manifest,
        video_path,
        master_audio,
        ass_path,
        work_dir,
        main_video,
        scaled_w,
        card_x,
        card_w,
        test_seconds=args.test_seconds,
    )

    if use_intro:
        intro_video = work_dir / "intro_10s.mp4"
        render_intro_clip(manifest, work_dir, intro_audio, intro_video)
        concat_intro_and_main(intro_video, main_video, final_output)
    else:
        shutil.copy2(main_video, final_output)
        print(f"-> [HOÀN TẤT] Đã xuất Video (không Intro): {final_output}")

    if args.verify_frame is not None:
        export_verify_frame(final_output, args.verify_frame, work_dir / f"verify_t{int(args.verify_frame)}.jpg")


if __name__ == "__main__":
    main()
