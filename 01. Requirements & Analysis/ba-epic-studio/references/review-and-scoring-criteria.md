# Review đặc tả để bàn giao

Chọn phạm vi trước khi chấm. Với một UC, thay đổi nhỏ hoặc biên bản họp, ghi trực tiếp phát hiện và phần cần xác nhận. Hai bảng điểm dưới đây dùng khi rà một bộ Epic đầy đủ. Lấy danh mục tệp từ [cấu trúc Epic](epic-structure-and-naming.md).

## Giai đoạn 1 · Cấu trúc và độ phủ

| Nhóm | Điểm tối đa | Căn cứ |
|---|---:|---|
| Cấu trúc và mã | 15 | Mã ổn định, đường dẫn mở được, tên tệp khớp mã |
| Thành phần bàn giao | 15 | Đủ tám thành phần áp dụng của bộ Epic. Với phần ngoài phạm vi, bảng phân rã nêu căn cứ |
| Phân rã chức năng | 10 | Mỗi yêu cầu trong phạm vi có UC, giao dịch và tác nhân |
| Use Case Diagram và CRUD | 15 | Tác nhân, thao tác dữ liệu và quan hệ phù hợp với đặc tả |
| ERD và LDM | 15 | Thực thể, khóa và thuộc tính lưu trữ có nguồn |
| Use Case và Activity Diagram | 15 | Luồng chính, ngoại lệ, tiêu chí nghiệm thu và các nhánh quyết định khớp nhau |
| Giao diện | 10 | Trường, hành động, trạng thái, nguồn dữ liệu và thiết kế liên quan |
| Thông báo | 5 | Mã, nội dung, nơi nhận và sự kiện kích hoạt tra ngược được |

## Giai đoạn 2 · Nghiệp vụ và khả năng nghiệm thu

| Nhóm | Điểm tối đa | Câu hỏi khi review |
|---|---:|---|
| Trình bày và liên kết | 25 | Các bảng, sơ đồ, mã và liên kết có đọc và mở được không? |
| Nhất quán giữa các tài liệu | 30 | Từ yêu cầu có lần ra giao dịch, AC, tác nhân, dữ liệu và kênh nhận kết quả không? |
| Logic nghiệp vụ | 20 | Có nêu người được làm, trạng thái trước/sau, công thức, đơn vị, giá trị biên và phản hồi phù hợp không? |
| Độ đầy đủ của đặc tả | 15 | AC có kết quả quan sát được? Trường lưu, trường tính, bộ lọc và nguồn ngoài có căn cứ? Khung thiết kế thể hiện trạng thái nào? |
| Thuật ngữ và yêu cầu phi chức năng | 10 | Vai trò, thuật ngữ, phân quyền và giới hạn vận hành có thống nhất với nguồn đã chốt không? |

Ngưỡng tham chiếu lần lượt là 95/100 và 90/100. Mỗi nhóm áp dụng đạt ít nhất một nửa số điểm. Nhóm ngoài phạm vi ghi **N/A** và lý do. Tính điểm giai đoạn bằng tổng điểm đạt chia tổng điểm áp dụng, nhân 100. Thiếu thành phần bắt buộc trong phạm vi là lỗi bàn giao. Quyết định mở ảnh hưởng đến quyền, tiền hoặc trạng thái phải có người chốt trước khi kết luận phần đó đạt.

## Kết quả review

Ghi vị trí, hai nguồn nếu có mâu thuẫn, tác động, cách xử lý và người quyết định. Tách lỗi trình bày, lỗi đặc tả và câu hỏi nghiệp vụ. Chỉ tự sửa lỗi cơ học khi có yêu cầu sửa và đích đúng là duy nhất. Ghi nội dung đã sửa và kiểm tra lại. Bàn giao phần chờ quyết định cùng người phụ trách.

