---
name: web-tutorial-video
description: >-
  Quay và dựng video hướng dẫn thao tác web từ storyboard. Dùng khi BA cần điều khiển trình duyệt theo kịch bản, đồng bộ giọng đọc và phụ đề rồi xuất video.
---

# Web Tutorial Video (Audio-Driven Playwright Pipeline)

Tự động quay và dựng video hướng dẫn sử dụng (`.mp4` Full HD) theo kiến trúc **"Audio dẫn nhịp Hình" (Audio-Driven)**: sinh giọng đọc trước để lấy độ dài chính xác từng mili-giây, sau đó Playwright tự động thao tác trên giao diện kèm hiệu ứng con trỏ mượt + highlight và chờ đủ thời lượng giọng đọc trước khi qua bước tiếp theo.

```text
[Kịch bản luồng thao tác / usecase-planner]
   │
   ▼ (1) Chuẩn hóa storyboard.json (tách action, subtitle_text & tts_text)
[prepare_audio.py: Sinh edge-tts từng bước + Đo duration_ms] ──► build/manifest.json
   │
   ▼ (2) Playwright đọc manifest.json & quay theo nhịp Audio
[record_video.mjs: Chuột mượt + Highlight 300ms + Chờ đủ audio_duration_ms] ──► raw.webm + timeline.json
   │
   ▼ (3) & (4) Sinh phụ đề chuẩn ms & FFmpeg Render
[render_final.py: Tạo subtitles.srt + adelay/amix Audio + Burn-in SRT + BGM] ──► output/final_hdsd.mp4
```

## Chạy storyboard mẫu

Mẫu dùng [màn hình duyệt đơn giả lập](examples/order.html). Từ gốc repo, chạy `python -m http.server 8765 --bind 127.0.0.1 --directory "04. Training & User Guides/web-tutorial-video/examples"` trong một cửa sổ. Các lệnh cài Playwright và khởi chạy pipeline có trong [hướng dẫn đào tạo](<../../01. Requirements & Analysis/usecase-planner/references/training-guide.md>). Với dự án thực tế, thay `base_url` và selector bằng giá trị trên bản được phép ghi hình.

## Khi nào dùng
- Người dùng đưa **kịch bản luồng thao tác ngắn gọn** trên web/ứng dụng (hoặc xuất từ `usecase-planner`) và muốn tự động quay màn hình + lồng tiếng + gắn phụ đề khớp 100%.
- Cần chạy kiểm thử luồng thao tác nhanh (`--mode debug`) trước khi xuất video chính thức (`--mode render`).

## Cấu trúc thư mục
```text
04. Training & User Guides/web-tutorial-video/
├── SKILL.md
├── scripts/
│   ├── prepare_audio.py             # Bước 2: Sinh audio/step_XX.mp3 & đo duration_ms -> manifest.json
│   ├── visual_overlay.mjs           # Helper: Con trỏ mượt (cubic-bezier), ripple click & highlight 300ms
│   ├── record_video.mjs             # Bước 3: Playwright runner (debug/render) -> raw.webm + timeline.json
│   ├── render_final.py              # Bước 4 & 5: Sinh subtitles.srt từ timeline.json & FFmpeg render MP4
│   └── run_pipeline.py              # Chạy trọn gói từ storyboard.json ra MP4
├── examples/
│   ├── order.html                   # Màn hình duyệt đơn giả lập
│   └── sample_storyboard.json       # Mẫu storyboard.json chuẩn
└── references/
    └── storyboard_and_guardrails.md # Đặc tả action, tách subtitle/tts & 5 quy tắc Guardrails
```

## Quy trình 5 bước thực hiện

### Bước 1: Chuẩn bị `storyboard.json`
Từ mô tả luồng thao tác ngắn gọn của người dùng (hoặc chuyển từ `usecase-planner` bằng lệnh `export_scenario_outputs.py --target-skill storyboard`), tạo file `storyboard.json` theo mẫu [examples/sample_storyboard.json](examples/sample_storyboard.json).
- Mỗi bước phải tách riêng:
  - `action`: thao tác Playwright (`navigate`, `click`, `fill`, `select`, `press`, `hover`, `scroll`, `wait`).
  - `subtitle_text`: chữ hiển thị phụ đề (giữ nguyên tên nút trên UI).
  - `tts_text`: câu đọc tự nhiên cho AI (phiên âm/viết rõ số hiệu, từ viết tắt).

### Bước 2: Sinh Audio trước & Đo thời lượng (`prepare_audio.py`)
```bash
python "04. Training & User Guides/web-tutorial-video/scripts/prepare_audio.py" --storyboard "storyboard.json" --build-dir "build"
```
Xuất `build/audio/step_01.mp3`, `step_02.mp3`... và đo chính xác `audio_duration_ms` vào `build/manifest.json`.

### Bước 3: Quay video bằng Playwright theo nhịp Audio (`record_video.mjs`)
- **Chế độ Debug (mở trình duyệt kiểm tra selector & chuột mượt, không render FFmpeg)**:
  ```bash
  node "04. Training & User Guides/web-tutorial-video/scripts/record_video.mjs" --manifest "build/manifest.json" --mode debug
  ```
- **Chế độ Render (chạy headless `1280x720` @ `scale=2`, xuất `raw.webm` `1920x1080` + `timeline.json`)**:
  ```bash
  node "04. Training & User Guides/web-tutorial-video/scripts/record_video.mjs" --manifest "build/manifest.json" --mode render
  ```
  *(Nếu bỏ qua bước đăng nhập, thêm `--storage-state auth.json`.)*

### Bước 4 & 5: Sinh `.srt` chuẩn từng ms & Render MP4 (`render_final.py`)
```bash
python "04. Training & User Guides/web-tutorial-video/scripts/render_final.py" --timeline "build/timeline.json" --output "output/final_hdsd.mp4"
```
*(Tuỳ chọn thêm nhạc nền nhỏ `volume=0.08`: `--bgm "bgm.mp3"`; xóa file tạm sau khi xong: `--clean-temp`.)*

---

### Lệnh chạy trọn gói 1 dòng (`run_pipeline.py`)
- **Chạy thử Debug:**
  ```bash
  python "04. Training & User Guides/web-tutorial-video/scripts/run_pipeline.py" --storyboard "storyboard.json" --mode debug
  ```
- **Chạy Production xuất MP4:**
  ```bash
  python "04. Training & User Guides/web-tutorial-video/scripts/run_pipeline.py" --storyboard "storyboard.json" --mode render --output "output/final_hdsd.mp4"
  ```

## Quy tắc bắt buộc (Guardrails)
Xem chi tiết tại [references/storyboard_and_guardrails.md](references/storyboard_and_guardrails.md):
1. **Không tự đoán timestamp:** Mọi mốc ghép tiếng và `.srt` đều lấy từ `audio_duration_ms` + `actual_start_ms` thực tế trong `timeline.json`.
2. **Không dùng CSS zoom toàn trang:** Dùng `viewport: 1280x720` + `deviceScaleFactor: 2` để chữ to nét và không lệch tọa độ chuột.
3. **Bảo mật thông tin:** Dùng biến môi trường `"${ENV_VAR}"` trong `action.value` hoặc `storageState` (`auth.json`), không hardcode mật khẩu thật.
4. **Luôn kiểm tra bằng `--mode debug` trước** khi chạy `--mode render` nếu trang web mới chưa rõ selector.

Khi sửa storyboard rồi chạy lại, audio được tái sử dụng theo nội dung lời đọc, giọng và tốc độ. Thay đổi một trong ba giá trị sẽ tạo MP3 tương ứng cho lần dựng mới.
