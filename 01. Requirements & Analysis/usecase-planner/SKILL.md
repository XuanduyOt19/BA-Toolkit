---
name: usecase-planner
description: >-
  Lập kịch bản hướng dẫn từ Excel Use Case, danh sách giao dịch hoặc SRS đã chốt. Dùng khi BA muốn có kịch bản thao tác và tệp đầu vào cho slide HDSD, bài giảng hoặc video.
---

# UseCase Planner

Phân tích file Excel danh sách Use Case & Transaction (`.xlsx`) để lập **Kịch bản thao tác (Scenario Plan)**, sau đó xuất ra file kịch bản đọc hiểu (`.md`) và các file cấu hình đầu vào cho 3 skill tạo Slide / Video.

## Khi nào dùng
- Người dùng đưa file Excel danh sách Use Case (cấu trúc nhóm, STT, Chức năng, Đối tượng thực hiện, Transaction, Mô tả) và muốn lập kế hoạch/kịch bản quay màn hình, kịch bản đào tạo hoặc tài liệu HDSD.
- Cần chuyển đổi kịch bản đã lập thành file manifest đầu vào cho `mobile-app-slides-generator`, `training-slides` `mobile-tutorial-video` hoặc `web-tutorial-video`.

## Cấu trúc thư mục
```text
01. Requirements & Analysis/usecase-planner/
├── SKILL.md
├── scripts/
│   ├── parse_uc_excel.py            # Bước 1: Đọc Excel UC & Transaction -> uc_parsed.json + uc_summary.md
│   └── export_scenario_outputs.py   # Bước 2: Từ scenario_plan.json -> KICH_BAN_THAO_TAC.md + manifest cho 4 skill
├── examples/
│   └── sample_scenario_plan.json    # Mẫu cấu trúc scenario_plan.json
└── references/
    ├── scenario_planning_guide.md   # Quy tắc gom nhóm UC thành luồng thao tác thực tế
    └── training-guide.md            # Cách chuyển kịch bản sang slide và video
```

## Nhận bàn giao từ nhóm đặc tả

Dùng phiên bản SRS hoặc UC đã được BA chỉ định. Giữ mã UC trong `uc_refs`, mã TRX, BR và AC trong `requirement_refs` ở từng kịch bản. Khi nguồn đã là [SRS](../gen-srs/SKILL.md) hoặc bộ Epic, có thể lập kịch bản trực tiếp rồi chuyển đến bước 2. Ghi rõ bước nào cần ảnh hoặc xác nhận trên môi trường thật. Việc sinh ca nghiệm thu thuộc [ba-uat](<../../02. Validation & UAT/ba-uat/SKILL.md>).

## Quy trình thực hiện

### 1. Bóc tách danh sách Use Case từ Excel
Chạy [parse_uc_excel.py](scripts/parse_uc_excel.py) (có thể lọc theo `--group` hoặc `--actor` nếu file Excel quá lớn):
```bash
python "01. Requirements & Analysis/usecase-planner/scripts/parse_uc_excel.py" --input "Usecase.xlsx" --output-dir "temp_uc_parsed"
```
*(Ví dụ lọc riêng 1 nhóm hoặc 1 tác nhân: thêm `--group "Hỏi đáp"` hoặc `--actor "Người dân"`).*

### 2. AI phân tích & lập `scenario_plan.json`
Mở `temp_uc_parsed/uc_summary.md` (hoặc `uc_parsed.json`), áp dụng quy tắc tại [references/scenario_planning_guide.md](references/scenario_planning_guide.md) để gom các UC liên quan thành từng phần thao tác hợp lý và ghi ra file `scenario_plan.json` theo mẫu [examples/sample_scenario_plan.json](examples/sample_scenario_plan.json).

### 3. Xuất Kịch bản thao tác & Đầu vào cho các Skill khác
Chạy [export_scenario_outputs.py](scripts/export_scenario_outputs.py):
```bash
python "01. Requirements & Analysis/usecase-planner/scripts/export_scenario_outputs.py" --plan "scenario_plan.json" --output-dir "scenario_outputs" --target-skill all
```
- `KICH_BAN_THAO_TAC.md`: bản kịch bản chi tiết cho QA/BA quay màn hình hoặc giảng viên thuyết trình.
- `app_manifest.json`: dùng cho `mobile-app-slides-generator`.
- `lecture_manifest.json`: dùng cho `training-slides`.
- `video_manifest.json`: dùng cho `mobile-tutorial-video` (khi đã có video quay màn hình dọc).
- `storyboard.json`: dùng cho `web-tutorial-video` (Playwright tự quay theo nhịp Audio-Driven).
*(Có thể chỉ định `--target-skill slides`, `training`, `video`, `storyboard` hoặc `md` nếu chỉ cần 1 loại đầu ra.)*

Excel cần cột tên chức năng/Use Case và cột `Transaction` hoặc `Luồng`. Nếu có cả `Mã UC` và `STT`, công cụ lấy mã UC, dùng STT khi ô mã trống. Nếu thiếu tiêu đề nhận diện được, kiểm tra lại sheet và tên cột trước khi lập kịch bản.
