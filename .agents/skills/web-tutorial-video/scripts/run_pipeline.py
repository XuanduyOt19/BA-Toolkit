#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrator chạy trọn gói Audio-Driven Pipeline (hoặc chế độ debug nhanh):
1. prepare_audio.py  -> Sinh MP3 từng bước & đo duration_ms vào build/manifest.json
2. record_video.mjs  -> Chạy Playwright (debug: mở trình duyệt kiểm tra; render: quay 1080p + ghi timeline.json)
3. render_final.py   -> (Chỉ chạy khi mode=render) Sinh subtitles.srt & ghép MP4 khớp tiếng-hình 100%.
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def run_cmd(cmd, cwd=None):
    res = subprocess.run(cmd, cwd=cwd)
    if res.returncode != 0:
        sys.exit(res.returncode)


def main():
    parser = argparse.ArgumentParser(description="Chạy trọn gói Audio-Driven Tutorial Video Pipeline")
    parser.add_argument("--storyboard", required=True, help="Đường dẫn file storyboard.json")
    parser.add_argument("--mode", choices=["debug", "render"], default="render", help="Chế độ chạy: debug (mở trình duyệt, bỏ qua FFmpeg) hoặc render (xuất MP4)")
    parser.add_argument("--build-dir", default="build", help="Thư mục tạm lưu audio, manifest, timeline")
    parser.add_argument("--output", default="output/final_hdsd.mp4", help="Đường dẫn file MP4 xuất ra (khi mode=render)")
    parser.add_argument("--voice", default=None, help="Giọng đọc edge-tts (vd: vi-VN-HoaiMyNeural)")
    parser.add_argument("--storage-state", default="", help="Đường dẫn file auth.json cho Playwright")
    parser.add_argument("--bgm", default=None, help="Đường dẫn file nhạc nền (tùy chọn)")
    parser.add_argument("--clean-temp", action="store_true", help="Xóa file tạm sau khi xuất MP4")

    args = parser.parse_args()
    scripts_dir = Path(__file__).resolve().parent
    build_dir = Path(args.build_dir).resolve()

    # Bước 2: Sinh Audio & đo duration_ms
    prep_cmd = [
        sys.executable,
        "-B",
        str(scripts_dir / "prepare_audio.py"),
        "--storyboard",
        args.storyboard,
        "--build-dir",
        str(build_dir),
    ]
    if args.voice:
        prep_cmd.extend(["--voice", args.voice])
    run_cmd(prep_cmd)

    # Bước 3: Playwright quay video theo nhịp Audio
    manifest_path = build_dir / "manifest.json"
    rec_cmd = [
        "node",
        str(scripts_dir / "record_video.mjs"),
        "--manifest",
        str(manifest_path),
        "--mode",
        args.mode,
    ]
    if args.storage_state:
        rec_cmd.extend(["--storage-state", args.storage_state])
    run_cmd(rec_cmd)

    if args.mode == "debug":
        print("\n-> [CHẾ ĐỘ DEBUG HOÀN TẤT] Đã kiểm tra xong thao tác Playwright (bỏ qua bước render FFmpeg).")
        return

    # Bước 4 & 5: Sinh SRT & Render MP4
    timeline_path = build_dir / "timeline.json"
    ren_cmd = [
        sys.executable,
        "-B",
        str(scripts_dir / "render_final.py"),
        "--timeline",
        str(timeline_path),
        "--output",
        args.output,
    ]
    if args.bgm:
        ren_cmd.extend(["--bgm", args.bgm])
    if args.clean_temp:
        ren_cmd.append("--clean-temp")
    run_cmd(ren_cmd)


if __name__ == "__main__":
    main()

