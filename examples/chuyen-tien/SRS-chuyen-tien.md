# SRS · Kiểm tra số dư khi chuyển tiền

Phiên bản v1 · ví dụ giả lập

## Phạm vi

Từ lúc khách hàng gửi yêu cầu chuyển tiền nội bộ đến khi nhận kết quả kiểm tra số dư.

Ngoài phạm vi: Ghi nợ, ghi có và phí chuyển tiền.

## Tác nhân

- Khách hàng — Gửi yêu cầu chuyển tiền và xem kết quả.

## Tài liệu và liên kết nghiệp vụ

- UC-TRF-01 — Kiểm tra số dư khi chuyển tiền nội bộ. (yeu-cau.md, đoạn mở đầu.)

## Yêu cầu và tiêu chí chấp nhận

### FR-TRF-01 · Yêu cầu chức năng

Khi khách hàng gửi yêu cầu chuyển tiền, hệ thống so số dư khả dụng của tài khoản nguồn với số tiền chuyển rồi trả kết quả cho khách hàng.

Nguồn: yeu-cau.md, đoạn mở đầu.

Truy vết: UC-TRF-01, BR-01, BR-02, AC-TRF-01-01, AC-TRF-01-02

### BR-01 · Quy tắc nghiệp vụ

Số dư khả dụng lớn hơn hoặc bằng số tiền chuyển thì yêu cầu ở trạng thái Đã tiếp nhận.

Nguồn: yeu-cau.md, điều kiện thứ nhất.

Truy vết: UC-TRF-01, AC-TRF-01-01

### BR-02 · Quy tắc nghiệp vụ

Số dư khả dụng nhỏ hơn số tiền chuyển thì yêu cầu ở trạng thái Từ chối, kèm lý do Không đủ số dư.

Nguồn: yeu-cau.md, điều kiện thứ hai.

Truy vết: UC-TRF-01, AC-TRF-01-02

### AC-TRF-01-01 · Tiêu chí chấp nhận

Với số dư 1.000.000 đồng, khách hàng chuyển 999.999 hoặc 1.000.000 đồng và thấy kết quả Đã tiếp nhận.

Nguồn: yeu-cau.md, điều kiện thứ nhất.

Truy vết: UC-TRF-01

### AC-TRF-01-02 · Tiêu chí chấp nhận

Với số dư 1.000.000 đồng, khách hàng chuyển 1.000.001 đồng và thấy kết quả Từ chối, lý do Không đủ số dư.

Nguồn: yeu-cau.md, điều kiện thứ hai.

Truy vết: UC-TRF-01

## Chờ xác nhận

- Nếu sau này có thu phí, số dư phải đủ cho số tiền chuyển hay cho cả số tiền chuyển và phí? — Chủ sản phẩm chuyển tiền
