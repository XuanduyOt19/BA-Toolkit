#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bước 2 (Audio-Driven Pipeline): Sinh Audio từng bước bằng edge-tts & Đo thời lượng chính xác (duration_ms).
Đầu vào: storyboard.json (chứa danh sách steps với id, action, subtitle_text, tts_text).
Đầu ra:
  - build/audio/step_01.mp3, step_02.mp3...
  - build/manifest.json (gắn thêm audio_file và audio_duration_ms chính xác từng ms cho mỗi step).
"""

import os
import re
import sys
import json
import hashlib
import tempfile
import shutil
import asyncio
import argparse
import subprocess
from pathlib import Path

try:
    import edge_tts
except ImportError:
    sys.exit("Thiếu thư viện edge-tts. Vui lòng cài đặt: pip install edge-tts")

def get_ffmpeg_exe():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def get_ffprobe_exe():
    exe = shutil.which("ffprobe")
    if exe:
        return exe
    return None


def measure_duration_ms(audio_path: Path) -> int:
    """
    Đo chính xác thời lượng thực tế (milliseconds) của file âm thanh bằng ffprobe (fallback sang ffmpeg).
    Tuyệt đối không ước lượng theo số từ.
    """
    ffprobe = get_ffprobe_exe()
    if ffprobe:
        cmd = [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
        if res.returncode == 0 and res.stdout.strip():
            try:
                return int(round(float(res.stdout.strip()) * 1000))
            except ValueError:
                pass

    # Fallback đọc từ stderr của ffmpeg nếu máy chỉ có ffmpeg (vd qua imageio-ffmpeg)
    ffmpeg = get_ffmpeg_exe()
    res = subprocess.run([ffmpeg, "-i", str(audio_path)], capture_output=True, text=True, errors="replace")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res.stderr)
    if m:
        sec = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        return int(round(sec * 1000))
    raise RuntimeError(f"Không thể đo thời lượng của file audio: {audio_path}")


async def synthesize_step_audio(text: str, out_mp3: Path, voice: str, rate: str, force: bool = False):
    clean_text = re.sub(r"\s+", " ", str(text).strip())
    key = json.dumps([clean_text, voice, rate], ensure_ascii=False).encode("utf-8")
    cache_file = out_mp3.with_name(f"{out_mp3.stem}-{hashlib.sha256(key).hexdigest()}.mp3")
    if not force and cache_file.is_file() and cache_file.stat().st_size > 1000:
        return cache_file

    for attempt in range(5):
        with tempfile.NamedTemporaryFile(dir=cache_file.parent, suffix=".mp3", delete=False) as temp:
            pending = Path(temp.name)
        try:
            comm = edge_tts.Communicate(clean_text, voice, rate=rate)
            await comm.save(str(pending))
            if pending.stat().st_size > 1000:
                pending.replace(cache_file)
                return cache_file
        except Exception as e:
            print(f"  [RETRY {attempt+1}/5] {out_mp3.name}: {e}")
            await asyncio.sleep(1.2)
        finally:
            pending.unlink(missing_ok=True)
    raise RuntimeError(f"Tạo giọng đọc thất bại sau 5 lần thử: {out_mp3.name}")


async def prepare_audio(storyboard_path: Path, build_dir: Path, voice_override=None, rate_override=None, force=False):
    with open(storyboard_path, "r", encoding="utf-8-sig") as f:
        storyboard = json.load(f)

    audio_dir = build_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    tts_cfg = storyboard.get("tts", {})
    voice = voice_override or tts_cfg.get("voice", "vi-VN-HoaiMyNeural")
    rate = rate_override or tts_cfg.get("rate", "+0%")

    steps = storyboard.get("steps", [])
    if not steps:
        raise ValueError("File storyboard.json không có bước nào trong 'steps'.")

    print("=" * 65)
    print(f" BƯỚC 2 (PREPARE AUDIO): Sinh giọng đọc {voice} ({rate}) cho {len(steps)} bước...")
    print("=" * 65)

    manifest_steps = []
    for idx, step in enumerate(steps, start=1):
        step_id = step.get("id") or f"step_{idx:02d}"
        mp3_path = audio_dir / f"{step_id}.mp3"
        tts_text = step.get("tts_text") or step.get("subtitle_text", "")
        if not tts_text:
            raise ValueError(f"Bước {step_id} thiếu 'tts_text' và 'subtitle_text'.")

        cached = await synthesize_step_audio(tts_text, mp3_path, voice=voice, rate=rate, force=force)
        dur_ms = measure_duration_ms(cached)
        # Keep the public step_01.mp3 path; the manifest pins the exact narration used.
        with tempfile.NamedTemporaryFile(dir=audio_dir, delete=False) as temp:
            alias = Path(temp.name)
        try:
            shutil.copyfile(cached, alias)
            alias.replace(mp3_path)
        finally:
            alias.unlink(missing_ok=True)

        print(f"  [✓] {step_id}: {dur_ms} ms ({dur_ms/1000:.2f}s) -> {mp3_path.name}")
        manifest_steps.append({
            **step,
            "id": step_id,
            "index": idx,
            "audio_file": str(cached.resolve()),
            "audio_duration_ms": dur_ms,
            "post_pad_ms": int(step.get("post_pad_ms", 400)),
        })

    manifest = {
        **storyboard,
        "storyboard_source": str(storyboard_path.resolve()),
        "build_dir": str(build_dir.resolve()),
        "tts": {"voice": voice, "rate": rate},
        "steps": manifest_steps,
    }

    manifest_path = build_dir / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"-> [THÀNH CÔNG] Đã lưu manifest kèm thời lượng thực tế: {manifest_path.resolve()}")
    return manifest_path


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Sinh audio edge-tts từng bước và đo duration_ms vào manifest.json")
    parser.add_argument("--storyboard", required=True, help="Đường dẫn file storyboard.json")
    parser.add_argument("--build-dir", default="build", help="Thư mục lưu audio và manifest.json (mặc định: build)")
    parser.add_argument("--voice", default=None, help="Giọng đọc (mặc định: vi-VN-HoaiMyNeural)")
    parser.add_argument("--rate", default=None, help="Tốc độ đọc (vd: +0%, +5%)")
    parser.add_argument("--force", action="store_true", help="Bắt buộc tạo lại toàn bộ file MP3")

    args = parser.parse_args()
    asyncio.run(
        prepare_audio(
            Path(args.storyboard),
            Path(args.build_dir),
            voice_override=args.voice,
            rate_override=args.rate,
            force=args.force,
        )
    )


if __name__ == "__main__":
    main()

