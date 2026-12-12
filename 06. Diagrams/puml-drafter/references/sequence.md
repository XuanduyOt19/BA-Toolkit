# Sequence · Ai gửi gì cho ai?

Chọn **mức hệ thống** khi nguồn chỉ mô tả người dùng và phản hồi của hệ thống. Chọn **mức chi tiết** khi biết các đối tượng thật sự tham gia. Chỉ tách View, Controller và Model nếu thiết kế xác nhận MVC. Một màn hình không đủ căn cứ để thêm API hoặc CSDL.

Liệt kê bên tham gia, xếp sự kiện gửi và nhận, đặt đường sống từ trái sang phải, rồi vẽ thông điệp từ trên xuống. Đọc thứ tự trên từng đường sống. Khoảng cách dọc không đo thời lượng.

| Thành phần | Chức năng | Dùng khi |
|---|---|---|
| Actor · `actor "Khách hàng" as U` | Vai trò ngoài phạm vi | Người, thiết bị hay hệ thống ngoài tương tác với đối tượng xét |
| Lifeline · `participant "Cổng" as P` | Một bên tham gia, đầu và đường sống dọc | Cần phân biệt nơi gửi và nhận. Có thể đặt tên `đốiTượng : Kiểu` |
| Execution · `activate P` / `deactivate P` | Thanh mảnh đánh dấu thời gian thực thi | Cần thấy ai đang xử lý hoặc có lời gọi lồng nhau. Cân bằng thanh theo phạm vi |
| Gọi đồng bộ · `U -> P` | Nét liền, đầu tam giác đặc | Bên gọi chờ hoàn tất trước khi tiếp tục |
| Gọi hoặc phát tín hiệu bất đồng bộ · `P ->> N` | Nét liền, đầu mở | Bên gửi có thể làm tiếp. Nếu nhận sự kiện sau, vẽ thông điệp mới |
| Trả về · `P -->> U` | Nét đứt, ở đây chọn đầu mở | Trả kết quả cho đúng bên gọi đồng bộ. Có thể lược nếu hiển nhiên |
| Tự gọi · `P -> P` | Gửi về cùng đường sống | Có bước xử lý nội bộ đáng kể. Chỉ gọi là đệ quy nếu cùng thao tác gọi lại chính nó, dùng thanh lồng |
| Tạo · `create participant T` rồi `P -->> T` | Nét đứt, đầu mở đến đầu đường sống mới | Đối tượng bắt đầu tồn tại tại đây |
| Hủy · `P -> T` rồi `destroy T` | Kết thúc đường sống tại dấu X | Vòng đời thực sự chấm dứt. Sau X không còn thông điệp đến hoặc đi |
| `alt điều kiện` / `else điều kiện khác` | Chọn một nhánh có điều kiện đúng | Có nhiều kết quả loại trừ. Ghi rõ trường hợp bằng ngưỡng thuộc nhánh nào |
| `opt điều kiện` | Thực hiện hoặc bỏ qua một đoạn | Chỉ có một nhánh tùy chọn |
| `loop điều kiện` | Lặp đoạn tương tác | Biết điều kiện tiếp tục hoặc số lần |
| `par` / `else` | Các toán hạng có thể xen kẽ | Các việc độc lập, giữ thứ tự bên trong từng nhánh |
| `break điều kiện` | Thay phần còn lại của tương tác bao ngoài | Ngoại lệ thực sự kết thúc phần đó |
| `ref over U, P : ...` | Tham chiếu một tương tác khác | Đã có kịch bản riêng để tái sử dụng |
| `note over P : ...` | Chú giải | Nêu nguồn hoặc diễn giải. Không dùng thay điều kiện hay thông điệp |
| Ràng buộc thời lượng | Giới hạn thời gian giữa hai sự kiện | Có SLA kèm hai mốc và đơn vị. Nếu chỉ ghi bằng note, ghi rõ đây là chú giải |

Đóng mỗi khung điều khiển bằng `end`. PlantUML tự bọc điều kiện của khung trong ngoặc vuông. Gõ thêm ngoặc có thể biến một phần nhãn thành liên kết. So chữ trên bản dựng với nguồn, nhất là dấu so sánh và số tiền.

Kiểm tra hai đầu từng thông điệp trừ khi cố ý mô tả đầu gửi/nhận chưa biết. Không đồng nhất tạo bản ghi với tạo đối tượng, đóng màn hình với hủy đối tượng hay mũi tên xiên với một SLA.

[Ví dụ kiểm tra số dư](../examples/transfer-sequence.puml) · [OMG UML 2.5, §17.3–17.7](https://www.omg.org/spec/UML/2.5/PDF) · [Cú pháp Sequence](https://plantuml.com/sequence-diagram)

Tham khảo thêm tài liệu BA cung cấp *4. Sequence Diagram.pdf*, tr. 4–6 về mức chi tiết và đường sống, tr. 7–10 về thông điệp, tr. 11–14 về trình tự vẽ và bài tập. Quy tắc ký hiệu theo OMG.
