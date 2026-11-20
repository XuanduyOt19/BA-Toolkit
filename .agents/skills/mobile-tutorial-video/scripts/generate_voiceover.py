#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Helper script (Bước 2): Tạo toàn bộ giọng đọc AI tiếng Việt (edge-tts) từ Video Manifest JSON.
Tính năng:
- Tự động chuẩn hóa văn bản đọc (loại bỏ dấu ngoặc đơn/vuông/nháy gây ngắt nghỉ gượng).
- Tự động đo thời lượng giọng đọc từng phân đoạn: nếu đọc dài hơn khung thời gian trên video,
  tự động tăng tốc độ đọc vừa đủ (tối đa +30%) để khớp nhịp thao tác trên màn hình.
- Thuật toán Smart Timeline chống chồng lấn: đảm bảo câu sau chỉ phát sau khi câu trước dứt ít nhất gap_sec (0.25s).
- Cơ chế retry 5 lần & cache thông minh (không phải gen lại các câu đã tạo thành công).
- Trộn (mix) toàn bộ phân đoạn thành voiceover_main.aac và xuất timeline_resolved.json để đồng bộ 100% với ASS.
"""

import os
import re
import sys
import json
import shutil
import asyncio
import argparse
import subprocess
from pathlib import Path

try:
    import edge_tts
except ImportError:
    sys.exit("Thiếu thư viện edge-tts. Vui lòng cài đặt: pip install edge-tts")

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


def parse_time_val(val):
    """Chuyển đổi 'MM:SS', 'HH:MM:SS' hoặc số thành float giây."""
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    parts = s.split(":")
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    return float(s)


def get_media_duration(file_path):
    """Đo thời lượng file âm thanh/video bằng ffmpeg."""
    cmd = [get_ffmpeg_exe(), "-i", str(file_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res.stderr)
    if m:
        return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    return 0.0


def sanitize_tts_text(text):
    """Làm sạch ký tự đặc biệt để giọng đọc edge-tts tự nhiên, mượt mà."""
    t = text.replace("'", " ").replace('"', " ").replace("“", " ").replace("”", " ")
    t = re.sub(r"[\[\]\(\)]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


async def gen_single_tts(text, out_path, voice="vi-VN-HoaiMyNeural", rate="+0%", force=False):
    """Sinh 1 file MP3 bằng edge-tts với cơ chế retry và kiểm tra cache."""
    out_path = Path(out_path)
    if not force and out_path.exists() and out_path.stat().st_size > 2000:
        return False

    clean = sanitize_tts_text(text)
    for attempt in range(5):
        try:
            if out_path.exists():
                out_path.unlink()
            tts = edge_tts.Communicate(clean, voice, rate=rate)
            await tts.save(str(out_path))
            if out_path.exists() and out_path.stat().st_size > 1000:
                return True
        except Exception as e:
            print(f"  [RETRY {attempt+1}/5] {out_path.name}: {e}")
            await asyncio.sleep(1.5)

    raise RuntimeError(f"Không thể tạo TTS cho {out_path.name} sau 5 lần thử.")


def resolve_video_path(video_str, manifest_dir):
    p = Path(video_str)
    if p.is_absolute() and p.exists():
        return p
    cand = manifest_dir / video_str
    if cand.exists():
        return cand
    return p


async def run_voiceover_pipeline(manifest_path, voice_override=None, force=False):
    manifest_path = Path(manifest_path).resolve()
    manifest_dir = manifest_path.parent
    with open(manifest_path, "r", encoding="utf-8-sig") as f:
        manifest = json.load(f)

    video_path = resolve_video_path(manifest["video_path"], manifest_dir)
    video_dur = get_media_duration(video_path)
    if video_dur <= 0:
        raise RuntimeError(f"Không đọc được thời lượng video: {video_path}")

    work_dir = Path(manifest.get("work_dir") or (manifest_dir / f"temp_video_{video_path.stem}"))
    if not work_dir.is_absolute():
        work_dir = (manifest_dir / work_dir).resolve()
    subs_tts_dir = work_dir / "subs_tts"
    work_dir.mkdir(parents=True, exist_ok=True)
    subs_tts_dir.mkdir(parents=True, exist_ok=True)

    tts_cfg = manifest.get("tts", {})
    voice = voice_override or tts_cfg.get("voice", "vi-VN-HoaiMyNeural")
    gap_sec = float(tts_cfg.get("gap_sec", 0.25))
    max_speedup = int(tts_cfg.get("max_speedup_pct", 30))

    # 1. Tạo âm thanh Intro nếu bật
    intro_cfg = manifest.get("intro", {})
    intro_mp3 = work_dir / "intro_voice.mp3"
    if intro_cfg.get("enabled", True):
        print("=" * 65)
        print(" BƯỚC 1: Tạo giọng đọc màn hình Giới thiệu (Intro)...")
        print("=" * 65)
        intro_text = intro_cfg.get(
            "voice_text",
            f"Chào mừng quý vị đến với video {intro_cfg.get('title_main', 'Hướng dẫn sử dụng ứng dụng di động')}.",
        )
        await gen_single_tts(intro_text, intro_mp3, voice=voice, rate="+5%", force=force)
        intro_dur = get_media_duration(intro_mp3)
        print(f" -> Intro Audio ({voice}): {intro_dur:.2f}s -> {intro_mp3.name}")

    # 2. Tạo từng câu thuyết minh theo kịch bản
    print("\n" + "=" * 65)
    print(f" BƯỚC 2: Tổng hợp giọng đọc AI ({voice}) cho các phân đoạn...")
    print("=" * 65)

    all_flat = []
    parts = manifest.get("parts", [])
    for p in parts:
        p_num = int(p["part"])
        p_title = p["title"]
        p_bread = p.get("breadcrumb", "")
        p_start = parse_time_val(p["start"])
        p_end = parse_time_val(p.get("end", video_dur))

        for idx, s in enumerate(p.get("subs", [])):
            sub_id = f"p{p_num:02d}_s{idx+1:02d}"
            target_mp3 = subs_tts_dir / f"{sub_id}.mp3"
            s_start = parse_time_val(s["start"])
            s_end = parse_time_val(s["end"])
            slot_dur = max(1.0, s_end - s_start)

            created = await gen_single_tts(s["text"], target_mp3, voice=voice, rate="+0%", force=force)
            dur = get_media_duration(target_mp3)

            if created and dur > slot_dur:
                needed_pct = int(round(((dur / slot_dur) - 1.0) * 100)) + 5
                applied_pct = min(needed_pct, max_speedup)
                if applied_pct >= 5:
                    rate_str = f"+{applied_pct}%"
                    print(f"  [*] {sub_id}: {dur:.2f}s > slot {slot_dur:.1f}s -> tăng tốc {rate_str}")
                    await gen_single_tts(s["text"], target_mp3, voice=voice, rate=rate_str, force=True)
                    dur = get_media_duration(target_mp3)

            print(f"  [✓] {sub_id} [{s['start']} - {s['end']}] (slot: {slot_dur:.1f}s | audio: {dur:.2f}s)")
            all_flat.append({
                "sub_id": sub_id,
                "part": p_num,
                "part_title": p_title,
                "breadcrumb": p_bread,
                "part_start": p_start,
                "part_end": p_end,
                "sub_idx": idx + 1,
                "orig_start": s_start,
                "orig_end": s_end,
                "slot_dur": slot_dur,
                "tts_dur": dur,
                "audio_file": str(target_mp3.resolve()),
                "text": s["text"],
            })

    if not all_flat:
        raise RuntimeError("Manifest không có câu thuyết minh nào trong mục 'parts'.")

    # 3. Tính toán Smart Timeline chống đè tiếng
    prev_finish = 0.0
    for item in all_flat:
        start = max(item["orig_start"], prev_finish + gap_sec) if prev_finish > 0 else item["orig_start"]
        item["play_start"] = round(start, 3)
        item["play_finish"] = round(start + item["tts_dur"], 3)
        prev_finish = item["play_finish"]

    # 4. Mix toàn bộ audio thành voiceover_main.aac
    print("\n" + "=" * 65)
    print(" BƯỚC 3: Trộn Master Audio chống chồng lấn (FFmpeg amix)...")
    print("=" * 65)

    master_aac = work_dir / "voiceover_main.aac"
    ffmpeg = get_ffmpeg_exe()
    cmd = [ffmpeg, "-y"]
    for item in all_flat:
        cmd.extend(["-i", item["audio_file"]])

    filter_chains = []
    for idx, item in enumerate(all_flat):
        ms = int(round(item["play_start"] * 1000))
        filter_chains.append(
            f"[{idx}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay={ms}|{ms}[a{idx}]"
        )

    inputs_str = "".join(f"[a{idx}]" for idx in range(len(all_flat)))
    filter_chains.append(
        f"{inputs_str}amix=inputs={len(all_flat)}:duration=longest:dropout_transition=0:normalize=0[amixed];"
        f"[amixed]apad[aout]"
    )

    target_dur = max(video_dur, all_flat[-1]["play_finish"] + 0.5)
    cmd.extend([
        "-filter_complex",
        ";".join(filter_chains),
        "-map",
        "[aout]",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-t",
        f"{target_dur:.2f}",
        str(master_aac),
    ])

    res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg mix Master Audio thất bại:\n{res.stderr[-800:]}")

    final_aac_dur = get_media_duration(master_aac)
    timeline_data = {
        "video_path": str(video_path.resolve()),
        "video_duration": video_dur,
        "master_audio": str(master_aac.resolve()),
        "master_audio_duration": final_aac_dur,
        "intro_audio": str(intro_mp3.resolve()) if intro_mp3.exists() else "",
        "voice": voice,
        "subs": all_flat,
    }
    timeline_json = work_dir / "timeline_resolved.json"
    with open(timeline_json, "w", encoding="utf-8") as f:
        json.dump(timeline_data, f, ensure_ascii=False, indent=2)

    print(f"-> [THÀNH CÔNG] Master Audio: {master_aac} ({final_aac_dur:.2f}s)")
    print(f"-> [THÀNH CÔNG] Timeline đồng bộ: {timeline_json}")
    return timeline_data


def main():
    parser = argparse.ArgumentParser(description="Tạo giọng đọc AI edge-tts và Master Audio chống chồng lấn")
    parser.add_argument("--config", required=True, help="Đường dẫn file video_manifest.json")
    parser.add_argument("--voice", default=None, help="Ghi đè giọng đọc (vd: vi-VN-HoaiMyNeural, vi-VN-NamMinhNeural)")
    parser.add_argument("--force", action="store_true", help="Bắt buộc tạo lại toàn bộ file âm thanh, bỏ qua cache")

    args = parser.parse_args()
    asyncio.run(run_voiceover_pipeline(args.config, voice_override=args.voice, force=args.force))


if __name__ == "__main__":
    main()
