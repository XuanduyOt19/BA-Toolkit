# UC-TRF-01 · Kiểm tra số dư khi chuyển tiền nội bộ

Tình huống ngân hàng giả lập, không mô tả quy trình của một ngân hàng cụ thể. Khách hàng đã chọn hai tài khoản nội bộ khác nhau, đang hoạt động, cùng đơn vị VND và đã nhập số tiền dương. Ví dụ bỏ qua phí. Phạm vi từ lúc gửi yêu cầu đến khi nhận kết quả kiểm tra, trước bước hạch toán.

1. Khách hàng gửi yêu cầu và chờ Cổng chuyển tiền phản hồi. Cổng hỏi Dịch vụ tài khoản số dư khả dụng của tài khoản nguồn và đợi kết quả.
2. **BR-01**. Nếu số dư khả dụng lớn hơn hoặc bằng số tiền chuyển, Cổng lưu yêu cầu ở trạng thái “Đã tiếp nhận” và phát sự kiện cho Hàng đợi xử lý, không đợi xử lý xong.
3. **BR-02**. Nếu số dư khả dụng nhỏ hơn số tiền chuyển, Cổng lưu “Từ chối”, không phát sự kiện. Kết quả trả về nêu lý do “Không đủ số dư”.
4. Cổng trả kết quả cho khách hàng. “Đã tiếp nhận” chỉ có nghĩa là vượt qua bước kiểm tra số dư. Việc ghi nợ, ghi có nằm ngoài ví dụ.

Với số dư 1.000.000 đồng, thử chuyển 999.999, 1.000.000 và 1.000.001 đồng. Hai yêu cầu đầu được tiếp nhận, yêu cầu cuối bị từ chối.

Theo [DDL giả lập](transfer.sql), mỗi tài khoản có một chủ. Mỗi yêu cầu tham chiếu đúng một tài khoản nguồn và một tài khoản đích. Tài khoản có thể chưa từng phát sinh yêu cầu ở một hoặc cả hai vai trò.
