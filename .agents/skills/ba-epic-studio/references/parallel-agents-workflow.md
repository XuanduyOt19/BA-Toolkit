# Phân công viết đặc tả

Với một ghi chú họp, một yêu cầu thay đổi hoặc một UC đơn lẻ, người phụ trách có thể hoàn thành trực tiếp. Khi viết cả Epic, dùng cùng một bảng phân rã và mô hình dữ liệu cho các tác giả.

1. **Người điều phối** ghi mã đã cấp, giao dịch, tác nhân, nguồn quy tắc, màn hình hoặc kênh nhận kết quả. Với Epic đầy đủ, hoàn thiện năm tài liệu nền theo [cấu trúc Epic](epic-structure-and-naming.md). Đánh dấu các quyết định nghiệp vụ còn mở.
2. **Người viết UC** nhận từng cụm giao dịch, viết luồng và tiêu chí chấp nhận. **Người viết màn hình** dùng cùng mã giao dịch và quy tắc để viết trường, thao tác và thông báo. Nếu chia nhiều người viết, giao riêng từng tệp và chỉ định một người tổng hợp danh mục thông báo.
3. **Người review** đọc bản đã lưu, kiểm tra các liên kết và đối chiếu kết quả nghiệp vụ. Khi hai nguồn mâu thuẫn, trích cả hai và chuyển câu hỏi cho người có quyền chốt. Tác giả sửa phần mình phụ trách rồi người review kiểm tra lại.

Khi công cụ hỗ trợ subagent, giao việc qua tên agent trong bộ BA. Nếu làm tuần tự, dùng cùng các bước bàn giao. Công việc sinh ca UAT và đối chiếu UI có điểm vào riêng. Chỉ chạy khi người dùng giao việc test.

