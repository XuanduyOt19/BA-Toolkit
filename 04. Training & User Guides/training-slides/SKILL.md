---
name: training-slides
description: >-
  Tạo bài giảng PowerPoint từ dàn ý, kịch bản nghiệp vụ hoặc video bài giảng. Dùng khi cần mục tiêu học tập, phần thực hành, ghi chú giảng viên và bản PDF để phát cho học viên.
---

# Training Slides

Chuyển video bài giảng, tập huấn nghiệp vụ hoặc hội thảo thành bộ slide PowerPoint (16:9) theo cấu trúc sư phạm (Mục tiêu Bloom, Lộ trình, Bài học 2 cột, Tình huống thực hành, Tổng kết & Q&A) kèm đề cương giảng viên.

## Khi nào dùng
- **Từ video bài giảng / hội thảo:** Cần biên soạn bộ slide đào tạo / giáo trình từ video và tự động dò chuyển cảnh hoặc cắt ảnh sơ đồ, biểu đồ, giao diện phần mềm.
- **Từ dàn ý hoặc kịch bản Use Case (`usecase-planner`):** Nhận trực tiếp `lecture_manifest.json` hoặc `KICH_BAN_THAO_TAC.md` / `scenario_plan.json` để dựng nhanh bộ slide bài giảng chuẩn sư phạm.

## Cấu trúc thư mục
```text
04. Training & User Guides/training-slides/
├── SKILL.md
├── scripts/
│   ├── extract_lecture_keyframes.py # Tạo Contact Sheet, cắt theo timestamp & dò chuyển cảnh
│   ├── build_training_deck.py       # Sinh file .pptx 7 loại slide & đề cương .md từ JSON
│   └── export_deck_pdf.ps1          # Xuất .pptx sang PDF và PNG 1920x1080
├── examples/
│   └── sample_lecture_manifest.json # File JSON mẫu
└── references/
    ├── pedagogical_framework.md     # Khung sư phạm 5 giai đoạn & thang Bloom
    └── visual_slide_patterns.md     # Quy chuẩn bố cục 2 cột, 3 cột & chống tràn khung
```

## Quy trình thực hiện

### 1. Khảo sát & trích xuất ảnh từ video
Dùng [extract_lecture_keyframes.py](scripts/extract_lecture_keyframes.py):

- **Tạo Contact Sheet để rà nhanh nội dung video**:
  ```bash
  python "04. Training & User Guides/training-slides/scripts/extract_lecture_keyframes.py" --video "video_lecture.mp4" --output-dir "lecture_assets" --contact-sheet --interval 10.0
  ```
- **Tự động dò chuyển cảnh** (lọc khoảng cách tối thiểu `--min-interval` để tránh trùng frame, xuất `extracted_keyframes_manifest.json` kèm mốc thời gian):
  ```bash
  python "04. Training & User Guides/training-slides/scripts/extract_lecture_keyframes.py" --video "video_lecture.mp4" --output-dir "lecture_assets" --auto-scene --threshold 0.35 --min-interval 5.0
  ```
- **Cắt theo mốc thời gian chỉ định** (hoặc dùng `--timestamps-file "my_timestamps.txt"`):
  ```bash
  python "04. Training & User Guides/training-slides/scripts/extract_lecture_keyframes.py" --video "video_lecture.mp4" --output-dir "lecture_assets" --timestamps "00:01:15,00:04:30,00:08:20"
  ```

### 2. Soạn Manifest JSON bài giảng
Dựa trên mẫu tại [examples/sample_lecture_manifest.json](examples/sample_lecture_manifest.json) và khung tại [references/pedagogical_framework.md](references/pedagogical_framework.md):
- `cover`: tiêu đề, phụ đề, giảng viên, đơn vị tổ chức, thời gian/địa điểm.
- `outcomes`: 3 cột mục tiêu theo thang Bloom + khối `target_audience`.
- `roadmap`: lộ trình chuyên đề 2 cột (tự co giãn chiều cao theo số lượng).
- `modules`: từng chuyên đề gồm slide chia phần, danh sách bài học 2 cột (`key_points`, `image_path`, `takeaway`) và bài tập tình huống (`practice`).
- `summary`: điểm cốt lõi cần nhớ & kênh Q&A.

### 3. Xuất PowerPoint & Đề cương bài giảng
Dùng [build_training_deck.py](scripts/build_training_deck.py):
```bash
python "04. Training & User Guides/training-slides/scripts/build_training_deck.py" --config "lecture_manifest.json" --output "Bai_Giang.pptx" --export-script "De_Cuong_Bai_Giang.md"
```
Chạy thử nhanh bản demo:
```bash
python "04. Training & User Guides/training-slides/scripts/build_training_deck.py" --demo
```
*(Nếu file `.pptx` đang mở trong PowerPoint, script tự động lưu sang `_v2.pptx`, `_v3.pptx`.)*

### 4. Xuất PDF & ảnh kiểm tra
Dùng [export_deck_pdf.ps1](scripts/export_deck_pdf.ps1) (bỏ `-ExportPngDir` nếu chỉ cần xuất PDF):
```powershell
powershell -ExecutionPolicy Bypass -File "04. Training & User Guides/training-slides/scripts/export_deck_pdf.ps1" -PptxPath "Bai_Giang.pptx" -ExportPngDir "preview_lecture_slides"
```

Mỗi slide mục tiêu học tập chứa tối đa ba mục tiêu. Khi có nhiều mục tiêu, công cụ chia thành các slide kế tiếp, giữ thứ tự trong manifest.
