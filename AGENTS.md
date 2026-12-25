# Làm việc trong BA Toolkit

Chọn skill theo [danh mục skill](README.md#danh-mục-skill) và agent theo [bảng agent](README.md#agent). Trước khi dùng script hoặc biểu mẫu, đọc bản gốc của skill trong sáu nhóm nghiệp vụ hoặc hồ sơ trong [agents/](agents/). Theo đường dẫn riêng của từng skill để mở tài nguyên đi kèm.

- Đặc tả và SRS dùng [nhóm đặc tả](<01. Requirements & Analysis/ba-epic-studio/SKILL.md>). Các mẫu dùng chung nằm trong [thư mục biểu mẫu](<01. Requirements & Analysis/ba-epic-studio/shared/>).
- Khi được giao nghiệm thu, dùng [nhóm UAT](<02. Validation & UAT/ba-uat/SKILL.md>). Ghi phiên bản đặc tả và điều kiện quan sát thực tế khi báo cáo kết quả.
- Yêu cầu đầu ra Word, Excel, PowerPoint hoặc PDF dùng [nhóm Documentation](<03. Documentation/>).
- HDSD, bài giảng và video dùng [nhóm đào tạo](<01. Requirements & Analysis/usecase-planner/references/training-guide.md>). Giữ mã UC và quy tắc từ đặc tả đã được giao.
- Sequence, swimlane, class và sơ đồ hệ thống dùng [nhóm Diagrams](<06. Diagrams/README.md>) hoặc giao cho [ba-diagram-agent](agents/diagrams/ba-diagram-agent.md). Sơ đồ thuộc bộ Epic theo [mẫu của ba-epic-studio](<01. Requirements & Analysis/ba-epic-studio/shared/templates/>).

Chỉ sửa bản gốc. Các tệp trong `.claude/skills/`, `.claude/agents/`, `.codex/agents/`, `.agents/skills/` và `.agents/agents/` được sinh tự động. Sau khi thêm, di chuyển, đổi tên hoặc đổi mô tả skill hay agent, cập nhật README, chạy `python tools/sync_registry.py` rồi chạy `python -m unittest discover -s tests`.
