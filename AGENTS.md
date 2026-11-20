# Làm việc trong BA Toolkit

Chọn skill và hồ sơ agent theo bảng trong [README](README.md). Đọc bản hướng dẫn chính trong `.agents/skills/` hoặc `agents/` trước khi dùng script hoặc biểu mẫu. Theo đường dẫn riêng của từng skill để mở tài nguyên đi kèm.

- Đặc tả và SRS dùng [nhóm đặc tả](.agents/skills/ba-epic-studio/SKILL.md). Các mẫu dùng chung nằm trong [thư mục biểu mẫu](.agents/skills/ba-epic-studio/shared/).
- Khi được giao nghiệm thu, dùng [nhóm UAT](.agents/skills/ba-uat/SKILL.md). Ghi phiên bản đặc tả và điều kiện quan sát thực tế khi báo cáo kết quả.
- Yêu cầu đầu ra Word, Excel, PowerPoint hoặc PDF dùng [nhóm Office trong danh mục](README.md).
- HDSD, bài giảng và video dùng [nhóm đào tạo](.agents/skills/usecase-planner/references/huong-dan-dao-tao.md). Giữ mã UC và quy tắc từ đặc tả đã được giao.

Chỉnh phần mô tả và nghiệp vụ ở bản chính. Chạy `python tools/sync_registry.py` để cập nhật các điểm vào của client sau khi thêm, đổi tên hoặc đổi mô tả một agent.
