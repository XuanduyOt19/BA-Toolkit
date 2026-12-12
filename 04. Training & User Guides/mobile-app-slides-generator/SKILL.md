---
name: mobile-app-slides-generator
metadata:
  author: Duy Xuan Nguyen
description: >-
  Tạo slide PowerPoint hướng dẫn sử dụng ứng dụng di động từ video, ảnh màn hình hoặc kịch bản. Dùng khi BA cần bộ HDSD, một slide thao tác hoặc lời dẫn có ghi chú thuyết trình.
---
# Mobile App Slides Generator

Tạo bộ slide PowerPoint (16:9) hướng dẫn sử dụng mobile app từ video quay màn hình (`.mp4`, `.mov`), kèm ảnh chụp lồng khung điện thoại bo góc và kịch bản thuyết trình.

## Khi nào dùng

- **Từ video / ảnh chụp màn hình:** Cần làm bộ slide HDSD hoặc tài liệu tập huấn từ video thao tác app iOS/Android (`.mp4`, `.mov`).
- **Từ kịch bản Use Case (`usecase-planner`):** Nhận trực tiếp file `app_manifest.json` hoặc `KICH_BAN_THAO_TAC.md` / `scenario_plan.json` để dựng khung slide trước (có thể ghép ảnh mockup thật sau).
- Cần xuất nhanh 1 slide lẻ (trang Mục lục 2 cột phẳng hoặc 1 slide hướng dẫn tính năng cụ thể).
- Cần xuất kèm kịch bản lời thoại giảng viên (`.md`) khớp từng slide.

## Cấu trúc thư mục

```text
04. Training & User Guides/mobile-app-slides-generator/
├── SKILL.md
├── scripts/
│   ├── extract_mockups.py       # Tạo Contact Sheet, cắt frame & ghép khung điện thoại
│   ├── generate_app_slides.py   # Sinh file .pptx (full, slide lẻ) & kịch bản .md
│   └── export_preview.ps1       # Xuất slide ra PNG 1920x1080 (PowerPoint COM)
├── examples/
│   ├── order.png                    # Ảnh màn hình đơn hàng mẫu
│   ├── sample_app_manifest.json     # File JSON mẫu
│   └── sample_mobile_app_guide.pptx # Bộ slide mẫu cho ứng dụng quản lý đơn hàng
└── references/
    ├── mockup_specifications.md # Thông số khung điện thoại & tọa độ đặt trên slide
    └── layout_templates.md      # Quy chuẩn 6 loại slide & cách xử lý tràn khung
```

## Quy trình thực hiện

### 1. Khảo sát video & lấy ảnh Phone Mockup

Dùng [extract_mockups.py](scripts/extract_mockups.py):

- **Tạo Contact Sheet để rà toàn bộ video trước khi cắt ảnh** (tránh cắt trúng lúc bàn phím che hoặc đang chuyển cảnh):
  ```bash
  python "04. Training & User Guides/mobile-app-slides-generator/scripts/extract_mockups.py" --video "video_input.mp4" --contact-sheet --interval 5.0 --output-dir "temp_contact_sheets"
  ```
- **Cắt 1 màn hình và ghép khung điện thoại**:
  ```bash
  python "04. Training & User Guides/mobile-app-slides-generator/scripts/extract_mockups.py" --video "video_input.mp4" --timestamp "00:01:30" --output "real_shots/sec02_vneid.png"
  ```
- **Cắt hàng loạt từ file `.txt` hoặc `.json`**:
  ```bash
  python "04. Training & User Guides/mobile-app-slides-generator/scripts/extract_mockups.py" --video "video_input.mp4" --batch-file "my_mockups_list.txt" --output-dir "real_shots"
  ```
- **Cắt riêng một vùng trên màn hình** (thêm `--no-mockup` nếu không cần khung điện thoại):
  ```bash
  python "04. Training & User Guides/mobile-app-slides-generator/scripts/extract_mockups.py" --video "video_input.mp4" --timestamp "00:00:25" --output "real_shots/quick_bar.png" --crop-region quick_access --no-mockup
  ```

### 2. Soạn file Manifest JSON

Tham khảo cấu trúc tại [examples/sample_app_manifest.json](examples/sample_app_manifest.json) và [references/layout_templates.md](references/layout_templates.md):

- `cover`: hỗ trợ `style: "white"` hoặc `style: "navy"`.
- `overview`: 4 thẻ đối xứng (dùng `bullets` hoặc `desc`).
- `toc`: danh sách các phân hệ, tự chia đều sang 2 cột phẳng.
- `sections`: từng phân hệ gồm slide chia phần (`show_divider`) và danh sách `steps_slides` (`title`, `breadcrumb`, `mockup_path`, `summary_text`, `steps`, `tip`).
- `closing`: trang kết thúc & thông tin liên hệ hỗ trợ.

### 3. Xuất PowerPoint & Kịch bản thuyết trình

Dùng [generate_app_slides.py](scripts/generate_app_slides.py):

- **Xuất đủ bộ slide + file kịch bản `.md`**:
  ```bash
  python "04. Training & User Guides/mobile-app-slides-generator/scripts/generate_app_slides.py" --config "app_manifest.json" --output "HDSD_Mobile_App.pptx" --export-script "KICH_BAN_DAO_TAO.md"
  ```
- **Chỉ xuất 1 slide Mục lục**:
  ```bash
  python "04. Training & User Guides/mobile-app-slides-generator/scripts/generate_app_slides.py" --config "app_manifest.json" --only-toc --output "Muc_Luc.pptx"
  ```
- **Chỉ xuất 1 slide bước thao tác** (theo `phân_hệ:bước` hoặc từ khóa tiêu đề):
  ```bash
  python "04. Training & User Guides/mobile-app-slides-generator/scripts/generate_app_slides.py" --config "app_manifest.json" --only-step "10:2" --output "Slide_Le.pptx"
  ```
- **Chạy thử bản demo**:
  ```bash
  python "04. Training & User Guides/mobile-app-slides-generator/scripts/generate_app_slides.py" --demo
  ```

*(Lưu ý: Nếu file `.pptx` đích đang mở trong PowerPoint, script tự động lưu sang `_v2.pptx`, `_v3.pptx` để không bị lỗi ghi file.)*

### 4. Xuất ảnh kiểm tra bố cục

Dùng [export_preview.ps1](scripts/export_preview.ps1) (`-SlideIndex 0` để xuất toàn bộ, hoặc truyền số trang cụ thể):

```powershell
powershell -ExecutionPolicy Bypass -File "04. Training & User Guides/mobile-app-slides-generator/scripts/export_preview.ps1" -PptxPath "HDSD_Mobile_App.pptx" -OutputDir "preview_slides" -SlideIndex 1
```
