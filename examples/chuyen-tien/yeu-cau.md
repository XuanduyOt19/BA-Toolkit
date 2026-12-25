# Yêu cầu: kiểm tra số dư khi chuyển tiền

Tình huống ngân hàng giả lập. Không tính phí chuyển tiền.

Khách hàng gửi yêu cầu chuyển tiền giữa hai tài khoản nội bộ.

- Số dư khả dụng **lớn hơn hoặc bằng** số tiền chuyển: hệ thống báo **Đã tiếp nhận**.
- Số dư khả dụng **nhỏ hơn** số tiền chuyển: hệ thống báo **Từ chối**, kèm lý do **Không đủ số dư**.

“Đã tiếp nhận” nghĩa là đã qua bước kiểm tra số dư. Việc ghi nợ, ghi có nằm ngoài ví dụ này.
