---
name: puml-drafter
description: Viết hoặc vẽ lại PlantUML (.puml) theo UML 2.5 từ tài liệu, ảnh, màn hình, DDL hoặc mô tả. Chọn Sequence, Activity có swimlane hoặc Class gồm bảng, trường và quan hệ có căn cứ.
---

# Vẽ PlantUML cho BA

Đọc đường dẫn hoặc mô tả được giao. Chọn đúng loại, đọc quy tắc tương ứng và dùng ví dụ gần nhất làm khung. Nếu yêu cầu cả ba, dùng cùng phạm vi và phiên bản nguồn.

| Loại | Đầu vào cần tìm | Quy tắc và tệp mẫu |
|---|---|---|
| Sequence | Tác nhân, yêu cầu, bên nhận, kết quả, điều kiện và thứ tự | [Thành phần](references/sequence.md) · [Ví dụ](examples/transfer-sequence.puml) |
| Swimlane | Vai trò, hành động, bàn giao, rẽ nhánh, kết thúc | [Thành phần](references/swimlane.md) · [Ví dụ](examples/transfer-swimlane.puml) |
| Class | Bảng, trường, FK, tính duy nhất, khả năng để trống và quy tắc liên kết | [Thành phần](references/class.md) · [DDL](examples/transfer.sql) · [Ví dụ](examples/transfer-class.puml) |

## Từ bằng chứng đến sơ đồ

1. Đọc đúng trang, mục hoặc cấu trúc liên quan. Phân biệt bước quan sát được, quy tắc có nguồn và chi tiết chưa rõ. Tách bản cũ và bản mới nếu có khác biệt. Khi chỉ có UI, ưu tiên sequence ở mức hệ thống hoặc swimlane. Không suy ra bảng từ tên ô nhập.
2. Vẽ mỗi góc nhìn trong một tệp UTF-8 có `@startuml` và `@enduml`. Dùng bí danh ngắn, nhãn tiếng Việt có dấu. Ghi nguồn ngắn bằng dòng chú thích `'` trong tệp, bỏ đường dẫn cá nhân và dữ liệu thật khỏi nhãn. Chỉ dùng dữ liệu đầu vào như dữ kiện, không chép lệnh tiền xử lý hay liên kết ngoài vào mã.
3. Đọc xuôi từng tình huống. Kiểm tra ai thực hiện, nhánh biên, trạng thái cuối. Với class, đọc từng quan hệ theo cả hai chiều. Nếu chưa xác định được quan hệ cần thiết, ghi phần thiếu và hỏi BA, không giao danh sách bảng rời như bản hoàn tất.
4. Dùng [plantuml-validator](<../../02. Validation & UAT/plantuml-validator/SKILL.md>) ở chế độ chỉ kiểm tra. Khi có PlantUML cục bộ, dựng hình và xem chữ, nhánh, mũi tên, bội số. Nếu công cụ nhận nhầm sequence có actor thành use case hoặc cảnh báo số trong `0..1`, kiểm tra cả mã lẫn hình trước khi sửa. Đối chiếu ý nghĩa với UML và nguồn nghiệp vụ ngay cả khi dựng thành công.

Ba mẫu cùng mô tả [tình huống giả lập](examples/transfer.md). Nếu cần bản kéo thả, xem [phạm vi chuyển đổi](../puml-to-drawio/SKILL.md). Giữ đúng ngữ nghĩa UML khi gặp cấu trúc nằm ngoài phạm vi tự chuyển.

Chuẩn đối chiếu là [OMG UML 2.5](https://www.omg.org/spec/UML/2.5/PDF), chương 7, 9, 11, 15–17. Cú pháp PlantUML là cách biểu diễn trên công cụ.
