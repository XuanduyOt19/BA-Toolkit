---
name: ba-ui-validation
description: Đối chiếu đặc tả screen với frame Figma, hoặc đối chiếu màn hình UAT thực tế với thiết kế. Dùng khi BA giao review UI và cần bằng chứng theo trường, trạng thái hoặc hành động.
---

# Đối chiếu màn hình

Đầu vào là mã SCR, vai trò, trạng thái màn hình và hai nguồn sẽ so. Giữ bản đặc tả, file thiết kế và dữ liệu trên bản chạy làm nguồn đọc. Báo cáo nằm ở đợt UAT hoặc trả trong cuộc trao đổi.

| Câu hỏi của BA | Bằng chứng cần có |
|---|---|
| Đặc tả đã khớp thiết kế chưa? | Bảng trường/hành động của SCR và frame Figma hoặc ảnh thiết kế có xuất xứ |
| Bản UAT đã khớp thiết kế chưa? | Cùng frame thiết kế và URL bản UAT đã được giao để quan sát, hoặc ảnh thực tế ghi được bản build, vai trò và trạng thái |
| Quy tắc hoặc thao tác có chạy đúng không? | Ca trong [ba-uat](../ba-uat/SKILL.md), dữ liệu ban đầu, kết quả sau thao tác và bằng chứng thực hiện |

## Đọc Figma và chọn đúng trạng thái

1. Lấy **Copy link to selection** của frame/variant từ đặc tả SCR. Kiểm tra `node-id`, tên màn hình, trạng thái và phiên bản BA đã chốt. [Thiết lập MCP và xử lý liên kết](references/figma-mcp.md).
2. Dùng **get_design_context** và **get_screenshot** trên cùng node. Với khung lớn, dùng **get_metadata** chọn frame con rồi đọc lại. Ghi link/node, tên variant, kích thước và phiên bản hoặc thời điểm lấy dữ liệu. Nếu MCP chỉ đọc được bản hiện hành còn BA cần bản lịch sử, dùng ảnh xuất của phiên bản đã chốt hoặc ghi khoảng trống bằng chứng.
3. Khi so với bản chạy, quan sát trong cùng vai trò, trạng thái dữ liệu, viewport và mức zoom. Ghi build, thời điểm và đường dẫn/ảnh thực tế. Có thể dùng [agent-browser](<../../05. Utilities/agent-browser/SKILL.md>) khi được giao quan sát URL. Nếu thiếu quyền, link chỉ trỏ đến cả file, hoặc hai bên khác trạng thái, ghi phần có thể đối chiếu và đánh dấu phần còn lại **Chưa đủ bằng chứng**.

## Ghi kết quả

| Cặp nguồn | SCR / trạng thái / AC | Hạng mục | Kỳ vọng và bằng chứng | Thực tế và bằng chứng | Kết luận | Ảnh hưởng / việc tiếp theo |
|---|---|---|---|---|---|---|

Dùng **Khớp**, **Lệch** hoặc **Chưa đủ bằng chứng** cho từng dòng. Ví dụ, nếu khung Figma có nút “Gửi duyệt” còn bản chạy cùng vai trò và trạng thái lại ghi “Duyệt”, nêu nguy cơ người lập hiểu nhầm quyền và đính kèm cả hai nguồn. Khi mẫu chỉ thể hiện màu/nút, kết luận trong phạm vi quan sát đó. Quy tắc tính tiền, kiểm tra quyền thực thi và phản hồi sau khi bấm cần ca UAT độc lập. Chỉ áp dụng dung sai kích thước/màu khi dự án đã thống nhất.
