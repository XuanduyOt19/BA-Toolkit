# Dữ liệu bộ UAT

Một bộ gồm `title`, `revision` (phiên bản đầu vào), `sources` (nguồn), `cases` (ca) và `questions` (câu hỏi mở, có thể rỗng). Duy trì nguồn ưu tiên đã được BA chốt. Mỗi nguồn có `id`, `text` và `source` là vị trí trong tài liệu, biên bản hoặc ticket. Mỗi câu hỏi có `question`, `owner` và `impact`. Nêu rõ AC liên quan trong câu hỏi nếu có.

| Trường của ca | Cách ghi |
|---|---|
| `id`, `title` | Mã ổn định và tên nói rõ kết quả cần xác nhận. Với ca mới dùng dạng `UAT-ORD-001` |
| `refs` | Danh sách mã từ `sources`. Ghi AC và quy tắc/UC/TRX liên quan nếu nguồn cung cấp |
| `role`, `preconditions` | Vai trò thực hiện, quyền và trạng thái dữ liệu trước khi bắt đầu |
| `data` | Dữ liệu mẫu cụ thể, gồm đơn vị và các giá trị quyết định kết quả |
| `steps`, `expected` | Danh sách bước theo thứ tự và kết quả nhìn thấy được ở cuối ca. Nếu cần, ghi kỳ vọng ở từng bước |
| `priority` | P1 cho quyền, tiền, dữ liệu quan trọng hoặc trở ngại bàn giao. P2 cho chức năng thường dùng. P3 cho ảnh hưởng nhỏ |
| `status` | `NOT_RUN`, `PASS`, `FAIL` hoặc `BLOCKED` |
| `actual`, `evidence`, `tester`, `date`, `build` | Với PASS/FAIL, điền đủ kết quả quan sát, tham chiếu bằng chứng, người chạy, ngày ISO `YYYY-MM-DD` và phiên bản bản chạy. Với BLOCKED, ghi vướng mắc vào `actual` |
| `issue` | Mã ticket xử lý nếu đã mở. Với FAIL, ghi sai khác cụ thể trong `actual` |

Chỉ xuất nhận xét có căn cứ. Ví dụ, ảnh có thể cho thấy nút Duyệt bị ẩn. Để xác nhận hệ thống thực sự từ chối giao dịch, cần quan sát kết quả một lần thử trên bản UAT.

Để review độ phủ, tra từng quy tắc đã xác nhận sang ca thành công, ngoại lệ hoặc ca biên phù hợp. Lệnh `check` kiểm tra cấu trúc, mã trùng, nguồn tham chiếu, kết quả thiếu bằng chứng và liệt kê nguồn chưa gắn ca. Người review đánh giá xem từng liên kết có đúng ý nghĩa nghiệp vụ hay không.

Khi xuất Excel, mỗi ca lưu mốc kết quả lúc phát hành. Lúc nhập, workbook chỉ cập nhật ca có kết quả thay đổi. Nếu tệp JSON đích đã có, công cụ dùng kết quả hiện tại trong tệp đó. Hai người sửa khác nhau trên cùng ca sẽ nhận thông báo có mã ca và cả lượt nhập dừng. BA đối chiếu bằng chứng, xuất workbook mới từ bộ kết quả hiện hành rồi nhập lại kết quả đã chốt.

Workbook phiên bản cũ dùng trạng thái chưa chạy làm mốc. Khi cần sửa một ca đã chạy trong workbook cũ, xuất lại từ bộ kết quả hiện hành. Nếu tiến trình nhập bị ngắt và còn thư mục `<tên-tệp>.import-lock` cạnh JSON đích, chỉ dọn khóa sau khi kiểm tra lượt nhập đó đã dừng.
