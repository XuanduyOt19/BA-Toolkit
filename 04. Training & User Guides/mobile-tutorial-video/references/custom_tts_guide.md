# Kết nối Giọng đọc ngoài (ElevenLabs, OpenAI TTS, Vbee...)

Mặc định skill dùng `edge-tts` (miễn phí, không cần API key). Nếu muốn đổi sang giọng đọc tự nhiên hơn hoặc giọng nhân bản (voice cloning) từ **ElevenLabs** hay các dịch vụ TTS khác, bạn có 2 cách:

---

## Cách 1: Không cần sửa code (Dùng cơ chế Cache file `.mp3`)
Script `generate_voiceover.py` đọc sẵn các file âm thanh theo quy ước đặt tên trong `work_dir`:
- `work_dir/intro_voice.mp3` (giọng đọc màn hình Intro)
- `work_dir/subs_tts/p01_s01.mp3`, `p01_s02.mp3`, `p02_s01.mp3`... (tương ứng từng phần và từng câu)

**Thao tác:**
1. Xuất các file `.mp3` từ ElevenLabs (hoặc phần mềm thu âm khác) và lưu đúng tên vào `work_dir/subs_tts/`.
2. Chạy `generate_voiceover.py` **không có** cờ `--force`. Script sẽ bỏ qua bước gọi `edge-tts` cho những file đã tồn tại, tự đo thời lượng, tính lại Smart Timeline chống đè tiếng và trộn thành `voiceover_main.aac`.

---

## Cách 2: Tích hợp trực tiếp API ElevenLabs vào `generate_voiceover.py`
Trong `scripts/generate_voiceover.py`, toàn bộ logic tạo giọng đọc nằm gọn trong hàm `gen_single_tts(...)`. Để nối API ElevenLabs:

1. **Lưu API key qua biến môi trường** (không ghi trực tiếp key vào code trước khi push GitHub):
   ```powershell
   $env:ELEVENLABS_API_KEY="sk_..."
   ```
2. **Thêm cấu hình trong `video_manifest.json`**:
   ```json
   "tts": {
     "provider": "elevenlabs",
     "voice": "<VOICE_ID_CUA_BAN>",
     "model_id": "eleven_multilingual_v2",
     "gap_sec": 0.25,
     "max_speedup_pct": 30
   }
   ```
   *(Nên dùng model `eleven_multilingual_v2` hoặc `eleven_flash_v2_5` để đọc tốt tiếng Việt.)*
3. **Thay phần gọi `edge_tts.Communicate` trong `gen_single_tts`** bằng HTTP POST tới ElevenLabs:
   ```python
   import os, requests

   def gen_elevenlabs_tts(text, out_path, voice_id, model_id="eleven_multilingual_v2"):
       api_key = os.environ.get("ELEVENLABS_API_KEY")
       if not api_key:
           raise RuntimeError("Thiếu biến môi trường ELEVENLABS_API_KEY")
       url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
       headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
       payload = {
           "text": text,
           "model_id": model_id,
           "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}
       }
       resp = requests.post(url, json=payload, headers=headers, timeout=60)
       resp.raise_for_status()
       Path(out_path).write_bytes(resp.content)
   ```
4. **Xử lý tăng tốc khi câu đọc dài hơn khung giờ**: Nếu dùng ElevenLabs, thay vì gọi lại API với `rate="+X%"`, dùng `ffmpeg` với filter `-filter:a "atempo=1.15"` trên file `.mp3` vừa tải về để tiết kiệm quota API.

