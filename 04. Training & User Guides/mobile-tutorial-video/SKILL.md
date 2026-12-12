---
name: mobile-tutorial-video
description: >-
  Dựng video hướng dẫn từ bản quay màn hình ứng dụng di động. Dùng khi BA cần chia cảnh theo thao tác, thêm phụ đề, giọng đọc tiếng Việt và xuất MP4.
---

# Mobile Tutorial Video

Dựng video hướng dẫn sử dụng chuẩn 16:9 (`1920x1080`) từ video quay màn hình điện thoại (`.mp4`, `.mov`): đặt video thao tác dọc ở bên trái, hiển thị huy hiệu phần, đường dẫn và thẻ lời thoại đồng bộ (`libass`) ở bên phải, kèm giọng đọc AI tiếng Việt (`edge-tts`) và màn hình Intro 10s.

## Khi nào dùng
- **Chỉ có video màn hình thô:** Người dùng chỉ gửi video quay màn hình app di động (`.mp4`, `.mov`), skill tự khảo sát Contact Sheet để viết kịch bản, lồng tiếng và xuất MP4 `1920x1080`.
- **Video + kịch bản từ nhiều nguồn:** Người dùng gửi video kèm kịch bản thô hoặc nhận trực tiếp `video_manifest.json` / `KICH_BAN_THAO_TAC.md` từ `usecase-planner` để lồng tiếng AI chống đè tiếng và đồng bộ thẻ chữ.

## Cấu trúc thư mục
```text
04. Training & User Guides/mobile-tutorial-video/
├── SKILL.md
├── scripts/
│   ├── survey_video.py          # Bước 1: Đo video & tạo Contact Sheet gắn timestamp
│   ├── generate_voiceover.py    # Bước 2: Tạo giọng đọc edge-tts & mix audio chống đè tiếng
│   └── render_tutorial_video.py # Bước 3: Sinh file .ass, render Intro + Demo 16:9 & ghép MP4
├── examples/
│   └── sample_video_manifest.json
└── references/
    ├── layout_and_ass_specs.md  # Thông số tọa độ 1920x1080 & style ASS
    ├── script_writing_guide.md  # Cách đọc Contact Sheet & viết lời thoại khớp nhịp TTS
    └── custom_tts_guide.md      # Cách nối giọng đọc ngoài (ElevenLabs, OpenAI TTS...)
```

## Quy trình thực hiện

### 1. Khảo sát video bằng Contact Sheet
Chạy [survey_video.py](scripts/survey_video.py) để lấy độ phân giải, thời lượng và xuất lưới ảnh có gắn mốc thời gian `MM:SS`:
```bash
python "04. Training & User Guides/mobile-tutorial-video/scripts/survey_video.py" --video "screen_record.mov" --output-dir "temp_video_survey" --interval 4.0
```
Mở các file `sheet_01.jpg`, `sheet_02.jpg`... để xem thao tác trên màn hình, chia các phân hệ (`parts`), ghi đường dẫn (`breadcrumb`), mốc thời gian và viết lời thoại vào `video_manifest.json` (dựa theo `draft_video_manifest.json` và [references/script_writing_guide.md](references/script_writing_guide.md)).

### 2. Tạo giọng đọc AI (`edge-tts`) & trộn Master Audio
Chạy [generate_voiceover.py](scripts/generate_voiceover.py):
```bash
python "04. Training & User Guides/mobile-tutorial-video/scripts/generate_voiceover.py" --config "video_manifest.json"
```
- Mặc định dùng giọng `vi-VN-HoaiMyNeural` (có thể đổi bằng `--voice vi-VN-NamMinhNeural`). Nếu muốn dùng giọng từ **ElevenLabs** hoặc dịch vụ TTS khác, xem hướng dẫn tại [references/custom_tts_guide.md](references/custom_tts_guide.md).
- Câu nào đọc dài hơn khung giờ sẽ tự tăng tốc vừa đủ (tối đa `+30%`) và đẩy lùi mốc phát để không bao giờ đè tiếng câu trước (`gap_sec = 0.25s`).
- Kết quả tạo ra `voiceover_main.aac` và `timeline_resolved.json` để bước sau đồng bộ chữ đúng lúc giọng nói vang lên. Dùng `--force` nếu muốn tạo lại toàn bộ audio bỏ qua cache.

### 3. Render Video 16:9 (`1920x1080`)
Dùng [render_tutorial_video.py](scripts/render_tutorial_video.py):

- **Render thử 20 giây đầu + chụp 1 ảnh kiểm tra bố cục** (khuyến nghị chạy trước khi render cả video dài):
  ```bash
  python "04. Training & User Guides/mobile-tutorial-video/scripts/render_tutorial_video.py" --config "video_manifest.json" --test-seconds 20 --verify-frame 15 --output "test_preview_video.mp4"
  ```
  Mở `verify_t15.jpg` trong thư mục làm việc để kiểm tra căn lề video trái và thẻ thoại phải.

- **Render toàn bộ video hoàn chỉnh** (thêm `--skip-intro` nếu không muốn có 10s Intro đầu):
  ```bash
  python "04. Training & User Guides/mobile-tutorial-video/scripts/render_tutorial_video.py" --config "video_manifest.json" --output "HD_HuongDan_MobileApp.mp4" --verify-frame 15
  ```
