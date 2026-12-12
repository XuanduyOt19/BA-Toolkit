# Làm việc trong BA Toolkit

Chọn skill và hồ sơ agent theo bảng trong [README](README.md). Trước khi dùng script hoặc biểu mẫu, đọc bản chính của skill trong [5 nhóm nghiệp vụ](README.md#danh-mục-skill-và-agent) hoặc hồ sơ trong [agents/](agents/). Theo đường dẫn riêng của từng skill để mở tài nguyên đi kèm.

- Đặc tả và SRS dùng [nhóm đặc tả](<01. Requirements & Analysis/ba-epic-studio/SKILL.md>). Các mẫu dùng chung nằm trong [thư mục biểu mẫu](<01. Requirements & Analysis/ba-epic-studio/shared/>).
- Khi được giao nghiệm thu, dùng [nhóm UAT](<02. Validation & UAT/ba-uat/SKILL.md>). Ghi phiên bản đặc tả và điều kiện quan sát thực tế khi báo cáo kết quả.
- Yêu cầu đầu ra Word, Excel, PowerPoint hoặc PDF dùng [nhóm Documentation](<03. Documentation/>).
- HDSD, bài giảng và video dùng [nhóm đào tạo](<01. Requirements & Analysis/usecase-planner/references/training-guide.md>). Giữ mã UC và quy tắc từ đặc tả đã được giao.

Chỉnh phần mô tả và nghiệp vụ ở bản chính. Sau khi thêm, di chuyển, đổi tên hoặc đổi mô tả skill hay agent, chạy `python tools/sync_registry.py` để đồng bộ các tệp trong `.agents/skills/` và `.claude/agents/`.
