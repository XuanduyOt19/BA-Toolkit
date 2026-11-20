#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bước 4 & Bước 5 (Audio-Driven Pipeline):
- Bước 4 (generate_srt): Đọc build/timeline.json vừa sinh sau khi chạy Playwright,
  tính start_time = actual_start_ms và end_time = actual_start_ms + audio_duration_ms,
  xuất ra build/subtitles.srt khớp 100% từng ms.
- Bước 5 (render_final): Dùng FFmpeg:
  + Chuẩn hóa raw.webm sang 1920x1080 30fps (libx264, yuv420p, crf 18).
  + Đặt từng file step_XX.mp3 vào đúng actual_start_ms bằng adelay và trộn bằng amix (normalize=0).
  + Tùy chọn trộn thêm nhạc nền nhẹ (--bgm, volume=0.08).
  + Burn-in cứng subtitles.srt với force_style hộp đen bán trong suốt dễ đọc.
"""

import os
import sys
import json
import shutil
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


def ms_to_srt_time(ms: int) -> str:
    ms = max(0, int(round(ms)))
    hours = ms // 3600000
    rem = ms % 3600000
    minutes = rem // 60000
    rem = rem % 60000
    seconds = rem // 1000
    millis = rem % 1000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def generate_srt(timeline_data: dict, srt_path: Path) -> Path:
    """Bước 4: Sinh file phụ đề chuẩn từng millisecond từ timeline.json."""
    blocks = []
    for idx, step in enumerate(timeline_data.get("steps", []), start=1):
        start_ms = int(step["actual_start_ms"])
        dur_ms = int(step["audio_duration_ms"])
        end_ms = start_ms + dur_ms
        sub_text = step.get("subtitle_text", "").strip()
        if not sub_text:
            continue
        blocks.append(f"{idx}\n{ms_to_srt_time(start_ms)} --> {ms_to_srt_time(end_ms)}\n{sub_text}\n")

    srt_path.write_text("\n".join(blocks), encoding="utf-8")
    print(f"-> [BƯỚC 4] Đã sinh phụ đề chuẩn ms: {srt_path.resolve()} ({len(blocks)} câu)")
    return srt_path


def render_final_mp4(
    timeline_path: Path,
    output_mp4: Path,
    bgm_path: Path = None,
    bgm_volume: float = 0.08,
    clean_temp: bool = False,
):
    with open(timeline_path, "r", encoding="utf-8-sig") as f:
        timeline = json.load(f)

    build_dir = timeline_path.parent.resolve()
    raw_webm = Path(timeline.get("raw_video") or (build_dir / "raw.webm"))
    if not raw_webm.is_absolute():
        raw_webm = (build_dir / raw_webm).resolve()
    if not raw_webm.exists():
        raise FileNotFoundError(f"Không tìm thấy file video thô: {raw_webm}")

    srt_path = build_dir / "subtitles.srt"
    generate_srt(timeline, srt_path)

    steps = timeline.get("steps", [])
    if not steps:
        raise ValueError("timeline.json không có bước nào trong 'steps'.")

    ffmpeg = get_ffmpeg_exe()
    cmd = [ffmpeg, "-y", "-i", str(raw_webm)]

    # Nạp tất cả file audio của từng bước (input 1 .. N)
    for st in steps:
        cmd.extend(["-i", str(Path(st["audio_file"]).resolve())])

    has_bgm = bool(bgm_path and Path(bgm_path).exists())
    if has_bgm:
        cmd.extend(["-stream_loop", "-1", "-i", str(Path(bgm_path).resolve())])

    filter_parts = []
    # 1. Đặt từng audio vào đúng actual_start_ms bằng adelay
    for i, st in enumerate(steps, start=1):
        delay_ms = max(0, int(st["actual_start_ms"]))
        filter_parts.append(
            f"[{i}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay={delay_ms}|{delay_ms}[a{i}]"
        )

    mix_inputs = "".join(f"[a{i}]" for i in range(1, len(steps) + 1))
    filter_parts.append(
        f"{mix_inputs}amix=inputs={len(steps)}:duration=longest:dropout_transition=0:normalize=0[voice_mix]"
    )

    # 2. Tùy chọn trộn thêm nhạc nền nhẹ (volume=0.08)
    if has_bgm:
        bgm_idx = len(steps) + 1
        filter_parts.append(
            f"[{bgm_idx}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={bgm_volume}[bgm_a];"
            f"[voice_mix][bgm_a]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,apad[aout]"
        )
    else:
        filter_parts.append("[voice_mix]apad[aout]")

    # 3. Chuẩn hóa video 1920x1080 30fps & Burn-in phụ đề subtitles.srt
    force_style = (
        "FontName=Arial,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,"
        "BackColour=&H80000000,BorderStyle=4,Outline=0,Shadow=0,Alignment=2,MarginV=32"
    )
    filter_parts.append(
        f"[0:v]fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,"
        f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,subtitles='{srt_path.name}':force_style='{force_style}'[vout]"
    )

    output_mp4 = output_mp4.resolve()
    output_mp4.parent.mkdir(parents=True, exist_ok=True)

    cmd.extend([
        "-filter_complex",
        ";".join(filter_parts),
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        str(output_mp4),
    ])

    print("=" * 65)
    print(" BƯỚC 5 (FFMPEG RENDER): Ghép Audio theo actual_start_ms & Burn-in Phụ đề...")
    print("=" * 65)
    # Chạy trong cwd=build_dir để bộ lọc subtitles='subtitles.srt' không bị lỗi đường dẫn Windows
    res = subprocess.run(cmd, cwd=str(build_dir), capture_output=True, text=True, errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg render thất bại:\n{res.stderr[-1000:]}")

    sz_mb = output_mp4.stat().st_size / (1024 * 1024)
    print(f"-> [HOÀN TẤT] Đã xuất video thành phẩm: {output_mp4} ({sz_mb:.2f} MB)")

    if clean_temp:
        if raw_webm.exists():
            raw_webm.unlink()
        shutil.rmtree(build_dir / "audio", ignore_errors=True)
        print("-> Đã dọn dẹp file tạm (raw.webm, audio/).")

    return output_mp4


def main():
    parser = argparse.ArgumentParser(description="Sinh subtitles.srt từ timeline.json và render MP4 cuối cùng")
    parser.add_argument("--timeline", default="build/timeline.json", help="Đường dẫn file timeline.json")
    parser.add_argument("--output", default="output/final_hdsd.mp4", help="Đường dẫn file MP4 thành phẩm")
    parser.add_argument("--bgm", default=None, help="Đường dẫn file nhạc nền không lời (tùy chọn)")
    parser.add_argument("--bgm-volume", type=float, default=0.08, help="Âm lượng nhạc nền (mặc định: 0.08)")
    parser.add_argument("--clean-temp", action="store_true", help="Xóa raw.webm và audio/ sau khi xuất MP4")

    args = parser.parse_args()
    render_final_mp4(
        Path(args.timeline),
        Path(args.output),
        bgm_path=Path(args.bgm) if args.bgm else None,
        bgm_volume=args.bgm_volume,
        clean_temp=args.clean_temp,
    )


if __name__ == "__main__":
    main()

