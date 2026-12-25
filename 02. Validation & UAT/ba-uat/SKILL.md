---
name: ba-uat
description: Sinh hoặc cập nhật bộ test case nghiệm thu người dùng (UAT) từ yêu cầu, AC, Use Case hoặc đặc tả đã có. Dùng độc lập khi BA yêu cầu soạn ca, phân tích độ phủ hoặc chuẩn bị workbook nghiệm thu.
---

# Soạn test case UAT

Bắt đầu từ phiên bản yêu cầu mà BA giao, kể cả khi chỉ có một ticket. Đọc đặc tả ở chế độ chỉ đọc. Bàn giao bộ test tại đích BA chỉ định. Đường dẫn mặc định là `uat/<phân-hệ>/<đợt>/` cạnh thư mục `ba/`. Có thể trả bảng trực tiếp khi BA chỉ cần xem nháp. Skill này hoạt động độc lập với quy trình tạo Epic.

1. Chốt mục tiêu người dùng, vai trò, các quy tắc và AC trong phạm vi. Ghi nguồn đủ để mở lại. Với yêu cầu chưa có mã, dùng mã cục bộ trong bộ test và ghi nguồn gốc.
2. Giao `ba-uat-writer-agent` soạn ca theo giao dịch nghiệp vụ. Trường có điều kiện bắt buộc, giá trị biên, công thức hoặc bộ lọc thì có thể giao `ba-field-reviewer-agent` rà riêng. Nếu BA còn giao đối chiếu giao diện, dùng `ba-ui-reviewer-agent` và [skill đối chiếu UI](../ba-ui-validation/SKILL.md). Một người có thể thực hiện lần lượt cả ba vai trò khi cần.
3. Mỗi ca có mục tiêu riêng, vai trò, tiền điều kiện, dữ liệu, bước làm và kết quả BA quan sát được. Ưu tiên luồng chính, ngoại lệ có hậu quả nghiệp vụ, ranh giới quyết định và bàn giao giữa các vai trò. Với tác vụ nền, chỉ ra nơi người dùng kiểm chứng kết quả.
4. Gắn ca với UC/TRX/BR/AC áp dụng. Từ mỗi AC, lần ngược đến ít nhất một ca hoặc một khoảng trống có lý do. Gộp ca trùng mục tiêu và kết quả. Nếu cùng một bộ dữ liệu vẫn còn hai kết quả có thể được chấp nhận, ghi tình huống vào mục **Câu hỏi**, cùng người chốt và tác động. Chuyển thành ca có một kỳ vọng cụ thể sau khi có quyết định. Khi cập nhật, giữ mã ca cũ và xác định ca cần chạy lại. Lưu kết quả theo đợt để giữ lịch sử lần trước.
5. Giao bộ ca ở trạng thái `NOT_RUN`. Ghi kết quả thực tế, người chạy, ngày, bản build và bằng chứng khi thực hiện một đợt nghiệm thu được giao. Thiết kế Figma giúp xác định kỳ vọng của ca UI. Ghi nhận kết quả thực tế từ bản UAT.

## Tệp bàn giao

Định dạng JSON và các cột thực hiện nằm trong [hướng dẫn dữ liệu](references/test-cases.md). Có [ví dụ hạn mức duyệt đơn](examples/order-approval.json) với dữ liệu giả lập, dùng được ngay với các lệnh dưới đây. Chạy từ gốc bộ công cụ sau khi cài các thư viện cần cho định dạng đầu ra.

```sh
python "02. Validation & UAT/ba-uat/scripts/uat.py" check "02. Validation & UAT/ba-uat/examples/order-approval.json"
python "02. Validation & UAT/ba-uat/scripts/uat.py" xlsx "02. Validation & UAT/ba-uat/examples/order-approval.json" uat/ORD/dot-1/ca-kiem-thu.xlsx
python "02. Validation & UAT/ba-uat/scripts/uat.py" import-results "02. Validation & UAT/ba-uat/examples/order-approval.json" uat/ORD/dot-1/ca-kiem-thu.xlsx uat/ORD/dot-1/ket-qua.json
```

Trong Excel, BA điền các cột thực hiện ở trang **Ca UAT**. Lệnh nhập ghép theo mã ca, kiểm tra phiên bản và nội dung đã phát hành trước khi tạo JSON kết quả. Tệp kết quả dùng được với [báo cáo Word](<../../03. Documentation/ba-docx/SKILL.md>) và [slide tổng hợp](<../../03. Documentation/ba-pptx/SKILL.md>).
