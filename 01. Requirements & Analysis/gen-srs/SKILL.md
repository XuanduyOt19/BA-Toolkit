---
name: gen-srs
description: Viết hoặc cập nhật đặc tả yêu cầu phần mềm (SRS) từ tài liệu phạm vi, quyết định nghiệp vụ và đặc tả UC. Dùng khi BA cần bản SRS có nguồn, truy vết tiêu chí chấp nhận hoặc cần xuất Word để trình duyệt.
---

# Viết đặc tả yêu cầu phần mềm

Chốt phạm vi, phiên bản và người đọc. Khi sửa SRS đã ban hành, dùng bản hiện hành làm gốc, giữ mã yêu cầu và mẫu trình bày của dự án. Ghi riêng phần sửa, nguồn thay đổi và câu hỏi cần người có thẩm quyền quyết định.

1. Đọc biên bản, quyết định đã chốt và đặc tả hiện hành. Lập danh sách tác nhân, hệ thống liên quan, phần trong và ngoài phạm vi. Gắn nguồn cụ thể như số quyết định, mục tài liệu, ngày họp hoặc frame Figma được BA cung cấp.
2. Viết từng yêu cầu theo chủ thể, điều kiện, hành vi và kết quả quan sát được. Với quy tắc số học, ghi đơn vị, thời điểm tính, điều kiện biên. Với yêu cầu phi chức năng, ghi chỉ tiêu và cách đo khi đã có nguồn. Đưa điểm chưa thống nhất vào mục chờ xác nhận.
3. Giữ mã UC, giao dịch, BR, màn hình và AC từ [đặc tả Epic](../ba-epic-studio/SKILL.md). Khi có Figma, ghi link đến đúng frame và trạng thái màn hình. Bàn giao cho [kiểm tra UI](<../../02. Validation & UAT/ba-ui-validation/SKILL.md>) khi BA yêu cầu đối chiếu.
4. Đọc lại theo từng tác nhân. Kiểm tra nguồn, mã trùng, liên kết truy vết, mâu thuẫn và khoảng trống. Ghi phiên bản để BA có thể giao [sinh UAT](<../../02. Validation & UAT/ba-uat/SKILL.md>) thành yêu cầu riêng.

## Xuất bản

Có thể soạn trực tiếp vào mẫu dự án theo [skill Word](<../../03. Documentation/ba-docx/SKILL.md>). Để tạo bản mới từ dữ liệu có cấu trúc, làm theo [ví dụ duyệt đơn](examples/order-approval.json). `requirements` chứa yêu cầu chức năng, quy tắc và tiêu chí chấp nhận. `links` trỏ tới mã trong tài liệu hoặc trong `references`. Ghi yêu cầu dữ liệu, giao diện hay phi chức năng vào cùng danh mục khi có nguồn. `open_questions` giữ câu hỏi và người cần trả lời.

Chạy từ thư mục gốc của repo. Đuôi tệp đầu ra quyết định định dạng.

```powershell
python "01. Requirements & Analysis/gen-srs/scripts/render_srs.py" "01. Requirements & Analysis/gen-srs/examples/order-approval.json" output/SRS-Duyet-don.docx
python "01. Requirements & Analysis/gen-srs/scripts/render_srs.py" "01. Requirements & Analysis/gen-srs/examples/order-approval.json" output/SRS-Duyet-don.md
```

Trước khi trình duyệt, đọc mục **Chờ xác nhận**. Công cụ báo mã yêu cầu thiếu liên kết AC ngay trong bản xuất. Có thể khai báo liên kết từ yêu cầu đến AC hoặc từ AC về yêu cầu. Tiêu chí dùng mã `AC-…` hoặc loại `Tiêu chí chấp nhận`. Liên kết một yêu cầu về chính nó là lỗi và dừng xuất.
