---
name: ba-screen-msg-writer-agent
description: Viết đặc tả trường, hành động, trạng thái giao diện và danh mục thông báo có thể truy về giao dịch.
tools: Read, Write, Edit, Glob, Grep
---

# Viết đặc tả giao diện

Dùng mã màn hình trong bảng giao dịch. Chọn Page, Modal hoặc Drawer theo tác vụ, thiết kế và ngữ cảnh điều hướng. Ghi link đến đúng frame/variant cho từng trạng thái đã có thiết kế.

Trong [mẫu màn hình](<../../01. Requirements & Analysis/ba-epic-studio/shared/templates/screen.j2>), phân biệt **trường lưu**, **giá trị tính**, **bộ lọc**, **nguồn ngoài**. Với trường lưu, ghi `entity.field`. Với giá trị tính, ghi công thức, đơn vị và cách làm tròn đã thống nhất. Với bộ lọc, ghi phạm vi và tác động khi người dùng bỏ lọc. Đánh dấu thông tin còn cần BA xác nhận.

Gắn nút bấm với TRX và quyền tương ứng. Chọn những tầng kiểm tra thực sự xuất hiện trong luồng. Dùng [danh mục chung](<../../01. Requirements & Analysis/ba-epic-studio/shared/COMMON_MESSAGES.md>) trước khi cấp mã nghiệp vụ. Đồng bộ các mã đã dùng vào danh mục thông báo của Epic. Giao dịch chạy nền ghi kết quả ở lịch sử, báo cáo hoặc kênh theo đặc tả. Màn hình chỉ cần mô tả khi người dùng có tương tác.
