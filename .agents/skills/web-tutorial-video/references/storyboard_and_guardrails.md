# Đặc tả `storyboard.json` & Quy tắc Kiểm soát (Guardrails)

## 1. Cấu trúc `storyboard.json` (Tách biệt `subtitle_text` và `tts_text`)

Mỗi bước trong mảng `steps` bắt buộc tách riêng 3 thành phần:
- `action`: Thao tác Playwright cần thực thi:
  - `{"type": "navigate", "url": "https://..."}`
  - `{"type": "click", "selector": "..."}`
  - `{"type": "fill", "selector": "...", "value": "..."}` (Hỗ trợ biến môi trường `${ENV_VAR}` để bảo mật tài khoản)
  - `{"type": "select", "selector": "...", "value": "..."}`
  - `{"type": "press", "selector": "...", "key": "Enter"}`
  - `{"type": "hover", "selector": "..."}`
  - `{"type": "scroll", "deltaY": 450}`
  - `{"type": "wait", "ms": 1000}`
- `subtitle_text`: Câu phụ đề hiển thị trên video — **giữ nguyên tên nút tiếng Anh/UI** để người xem dễ đối chiếu (ví dụ: *"Nhấn nút Checkout để thanh toán"*).
- `tts_text`: Câu cho AI đọc — **chuẩn hóa từ viết tắt, số hiệu, phiên âm từ tiếng Anh khó** và thêm dấu phẩy/chấm để ngắt nghỉ tự nhiên (ví dụ: *"Nhấn nút Chếch-ao để hoàn tất thanh toán."*).

---

## 2. Năm Quy tắc Bắt buộc (Guardrails)

1. **Không bao giờ tự đoán timestamp:**
   - Mọi mốc thời gian ghép audio (`adelay`) và phụ đề (`.srt`) bắt buộc lấy từ `ffprobe`/`ffmpeg` (`audio_duration_ms` trong `manifest.json`) kết hợp với `actual_start_ms` trong `timeline.json` đo được lúc Playwright chạy thật.
2. **Không dùng CSS zoom toàn trang (`document.body.style.zoom`):**
   - Để giao diện và chữ to, rõ nét mà không vỡ layout hay lệch tọa độ chuột, luôn cấu hình `viewport: { width: 1280, height: 720 }` kết hợp `deviceScaleFactor: 2` và `recordVideo.size: { width: 1920, height: 1080 }`.
3. **Bảo mật dữ liệu quay:**
   - Tuyệt đối không hardcode mật khẩu hoặc token thật trong `storyboard.json` hay script. Sử dụng cú pháp `"${APP_PASSWORD}"` trong `action.value` (script tự đọc từ biến môi trường) hoặc nạp sẵn phiên đăng nhập qua `--storage-state auth.json`.
4. **Phân tách 2 chế độ chạy (`debug` vs `render`):**
   - `--mode debug`: Mở trình duyệt (`headless: false`), chạy nhanh qua các bước để kiểm tra selector và hiệu ứng chuột, bỏ qua bước render FFmpeg.
   - `--mode render`: Chạy `headless: true`, quay chuẩn 1080p, chờ đủ `audio_duration_ms + 400ms` ở mỗi bước, sinh `.srt` và xuất `.mp4`.
5. **Tái sử dụng module:**
   - Giữ nguyên 3 thành phần lõi (`prepare_audio.py`, `visual_overlay.mjs`, `render_final.py`). Khi làm video cho tính năng mới, chỉ cần tạo file `storyboard.json` mới (hoặc xuất từ `usecase-planner`).

