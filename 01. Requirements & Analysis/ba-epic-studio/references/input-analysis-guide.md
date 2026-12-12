# Làm rõ yêu cầu và phạm vi thay đổi

## Khi nhận ghi chú họp hoặc mô tả tự do

Ghi mục tiêu, người sử dụng và ranh giới của yêu cầu. Với mỗi quyết định về quyền, trạng thái, hạn mức hoặc công thức, ghi nguồn đủ để tìm lại, chẳng hạn số ticket, ngày họp và mục trong biên bản. Tách ý kiến của các bên khi họ đưa ra hai phương án khác nhau.

| Nội dung | Trạng thái | Nguồn hoặc căn cứ | Ai xác nhận | Ảnh hưởng nếu đổi |
|---|---|---|---|---|
| Đơn trên 50 triệu cần trưởng phòng duyệt | Đã xác nhận khi biên bản được duyệt | Mục tương ứng trong biên bản | Chủ quy trình bán hàng | Phân luồng đơn và danh sách chờ duyệt |
| Cách tính ngưỡng trước hay sau VAT | Cần xác nhận | Ghi chú chưa đề cập VAT | Chủ quy trình bán hàng | Đơn sát ngưỡng có thể vào sai hàng chờ |

Kết thúc bằng các câu hỏi có tác động đến quyết định tiếp theo. Ví dụ “Đơn có tổng trước thuế 49 triệu, sau thuế 53,9 triệu đi theo luồng nào?” giúp người duyệt chốt cách tính.

## Khi xem xét một thay đổi

Xác định phiên bản đặc tả đang dùng và nguồn yêu cầu mới. Tìm liên kết hai chiều từ business rule đến UC/TRX, sơ đồ, trường dữ liệu, màn hình, thông báo, tiêu chí nghiệm thu và mã UAT đã có. Kiểm tra tác động đến hồ sơ đang xử lý, báo cáo và tích hợp nếu có liên quan.

| Mục bị ảnh hưởng | Hành vi hiện tại | Hành vi đề xuất | Nguồn | Việc cần làm / người chốt |
|---|---|---|---|---|

Giữ mã đã cấp. Ghi riêng phần còn thiếu nguồn và phần đã xác định ngoài phạm vi. Chỉ cập nhật các tài liệu được giao. Một yêu cầu phân tích tác động có thể kết thúc ở bảng này.

## Khi lập đặc tả

Với mỗi giao dịch, xác định tác nhân, sự kiện kích hoạt, dữ liệu sử dụng, trạng thái trước/sau và kết quả quan sát được. Với tác vụ theo lịch, người dùng có thể theo dõi qua lịch sử xử lý hoặc báo cáo. Liên kết quy tắc, thông báo và AC khi có căn cứ. Chọn mã theo [quy ước Epic](epic-structure-and-naming.md). Dùng [mẫu bảng phân rã](../shared/templates/function-breakdown.j2) khi lập Epic đầy đủ.

