# Class · Bảng, trường và quan hệ

Mô hình hóa cấu trúc dữ liệu bằng một lớp cho mỗi bảng trong phạm vi. **Phải thể hiện các quan hệ đã xác định.** Trong hộp chỉ giữ tên bảng và tên trường như nguồn, đúng chính tả và thứ tự. Không thêm kiểu, phương thức, biểu tượng khóa hay cột suy đoán.

| Thành phần | Chức năng | Dùng khi |
|---|---|---|
| Lớp · `class "schema.transfer_requests" as R` | Tên bảng ở ngăn trên | Đại diện bảng đã xác nhận. Bí danh dùng để vẽ, không thay tên thật |
| Thuộc tính · một dòng mỗi trường | Liệt kê cột ở ngăn dưới | Giữ cả cột khóa. Dùng `hide methods` và `hide circle` để ẩn phần dư |
| Association · `A -- B` | Đường liền nối hai lớp | Có FK hoặc quy tắc liên kết rõ ràng. Không gán hướng khi chưa có thông tin điều hướng |
| Bội số · `1`, `0..1`, `0..*`, `1..*` | Số đối tượng ở **đầu ghi số** ứng với một đối tượng đầu kia | Khi có bằng chứng cho cả cận dưới và trên |
| Tên vai trò hoặc nhãn | Phân biệt các quan hệ | Cùng hai bảng có nhiều liên kết, như tài khoản nguồn và tài khoản đích |
| Lớp liên kết theo bảng trung gian | Giữ bảng và trường của quan hệ nhiều–nhiều | Nếu có bảng nối thật, vẽ hai đường FK. Không thêm đường tắt trùng nghĩa |
| Tự liên kết · `A -- A` | Cùng một bảng giữ hai vai trò | Có FK nội bộ, như giao dịch gốc và giao dịch hoàn. Ghi rõ vai trò |

## Đọc khóa ngoại theo hai chiều

Với `transfer_requests.source_account_id REFERENCES accounts(id)`, đặt bội số như sau khi DDL đầy đủ và không có quy tắc chặt hơn.

| Câu hỏi | Số ghi ở đâu? | Cách suy ra |
|---|---|---|
| Một yêu cầu có bao nhiêu tài khoản nguồn? | Cạnh `accounts` | FK bắt buộc → `1`. FK tùy chọn → `0..1` |
| Một tài khoản làm nguồn cho bao nhiêu yêu cầu? | Cạnh `transfer_requests` | Thường `0..*`. Nếu chính bộ FK là duy nhất → `0..1`. Chỉ tăng cận dưới lên 1 nếu có quy tắc bắt buộc |

- Đọc cả `CREATE TABLE`, `ALTER TABLE`, khóa chính, chỉ mục duy nhất và tài liệu nghiệp vụ. Với FK ghép, xét cả nhóm cột, chính sách NULL và MATCH. Một FK ghép tạo một đường. UNIQUE trên FK cộng cột khác chưa chứng minh FK là duy nhất.
- Ghi nguồn quan hệ bằng chú thích trong mã. Tên kết thúc bằng `_id` chỉ gợi ý cần kiểm tra. Không suy ra kế thừa, hình thoi kết tập hay hợp thành chỉ từ FK hoặc xóa dây chuyền.
- Nếu đã rõ liên kết nhưng chưa rõ bội số, lược nhãn chưa rõ ở bản nháp và ghi câu hỏi ngoài sơ đồ. Nếu chưa có căn cứ cho bất kỳ quan hệ nào, hỏi bảng và cột tham chiếu, nêu ví dụ cụ thể. Không bịa đường nối để đủ hình.
- Đếm số FK trong phạm vi và đối soát với các đường đã vẽ. Kiểm tra hai đầu bằng câu “một A ứng với bao nhiêu B” rồi đảo lại.

[DDL mẫu](../examples/transfer.sql) · [Class mẫu](../examples/transfer-class.puml) · [OMG UML 2.5, §7.5, §9.5, §11.4–11.5](https://www.omg.org/spec/UML/2.5/PDF) · [Cú pháp Class](https://plantuml.com/class-diagram)
