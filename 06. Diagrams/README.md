# Diagrams · Vẽ sơ đồ cho BA

Giao cho [ba-diagram-agent](../agents/diagrams/ba-diagram-agent.md) một đường dẫn tài liệu, thiết kế CSDL, ảnh màn hình hoặc mô tả nghiệp vụ. Có thể gọi thẳng từng skill khi đã biết đầu ra cần lấy.

## Ví dụ chuyển tiền nội bộ

Trong [tình huống ngân hàng giả lập](puml-drafter/examples/transfer.md), khách hàng chuyển đúng số dư khả dụng thì điều gì xảy ra? Cổng **tiếp nhận yêu cầu** và phát sự kiện. Nếu thiếu một đồng, Cổng **từ chối** và trả lý do. Ví dụ dừng ở kiểm tra số dư, trước bước hạch toán.

| Câu hỏi của BA | Bản nguồn | Bản chỉnh sửa | Ảnh 3× |
|---|---|---|---|
| Cổng cần chờ phản hồi nào? | [Sequence](puml-drafter/examples/transfer-sequence.puml) | [Draw.io](puml-to-drawio/examples/transfer-sequence.drawio) | [PNG](diagram-exporter/examples/transfer-sequence.png) |
| Bên nào kiểm tra và bên nào ra quyết định? | [Swimlane](puml-drafter/examples/transfer-swimlane.puml) | [Draw.io](puml-to-drawio/examples/transfer-swimlane.drawio) | [PNG](diagram-exporter/examples/transfer-swimlane.png) |
| Tài khoản nguồn và đích nối với yêu cầu ra sao? | [Class](puml-drafter/examples/transfer-class.puml) · [DDL](puml-drafter/examples/transfer.sql) | [Draw.io](puml-to-drawio/examples/transfer-class.drawio) | [PNG](diagram-exporter/examples/transfer-class.png) |
| Khối nào nhận sự kiện khi đủ tiền? | [Tổng quan hệ thống](system-diagram-drafter/examples/transfer-system.html) | HTML và SVG cùng tệp | [PNG](diagram-exporter/examples/transfer-system.png) |

![Hai quan hệ từ bảng yêu cầu đến cùng bảng tài khoản, một cho nguồn và một cho đích](diagram-exporter/examples/transfer-class.png)

Mỗi yêu cầu có đúng một tài khoản nguồn và một tài khoản đích. Một tài khoản có thể tham gia nhiều yêu cầu ở mỗi vai trò, hoặc chưa có yêu cầu nào.

<details>
<summary>Xem trình tự gửi, nhận và phản hồi</summary>

![Sequence kiểm tra số dư](diagram-exporter/examples/transfer-sequence.png)

</details>

<details>
<summary>Xem phân công và hai nhánh xử lý</summary>

![Swimlane chuyển tiền nội bộ](diagram-exporter/examples/transfer-swimlane.png)

</details>

<details>
<summary>Xem các thành phần tích hợp</summary>

![Tổng quan Cổng chuyển tiền và các bên tham gia](diagram-exporter/examples/transfer-system.png)

</details>

## Cách giao việc

> Dùng `ba-diagram-agent` đọc `06. Diagrams/puml-drafter/examples/transfer.md` và `transfer.sql` cùng thư mục. Vẽ sequence, swimlane và class có quan hệ theo UML 2.5. Kiểm tra riêng trường hợp số tiền bằng số dư. Lưu .puml mới vào `output/diagrams/UC-TRF-01/`.

> Dùng `puml-drafter` đọc thiết kế CSDL cũ và màn hình chuyển tiền tôi gửi. Vẽ class theo CSDL cũ, chỉ hiện tên bảng, trường và các quan hệ có căn cứ. Liệt kê riêng trường trên màn hình chưa đối chiếu được.

## Chọn skill

| Skill | Khi nào dùng |
|---|---|
| [diagram-style-learner](diagram-style-learner/SKILL.md) | Học màu, kiểu chữ và bố cục từ ảnh mẫu, lưu thành [style-guide.md](diagram-style-learner/examples/style-guide.md). |
| [puml-drafter](puml-drafter/SKILL.md) | Vẽ và rà từng thành phần theo [Sequence](puml-drafter/references/sequence.md), [Swimlane](puml-drafter/references/swimlane.md) hoặc [Class](puml-drafter/references/class.md). |
| [puml-to-drawio](puml-to-drawio/SKILL.md) | Chuyển cú pháp được hỗ trợ bằng Python. Khi có cấu trúc ngoài phạm vi, dựng riêng và đối chiếu với bản gốc. |
| [system-diagram-drafter](system-diagram-drafter/SKILL.md) | Vẽ kiến trúc hoặc tích hợp thành HTML độc lập hay Draw.io. |
| [diagram-exporter](diagram-exporter/SKILL.md) | Xuất PNG hàng loạt bằng Node.js với Draw.io Desktop hoặc Playwright và Chromium. |

Các tài liệu phân biệt quy tắc của [OMG UML 2.5](https://www.omg.org/spec/UML/2.5/PDF) với cú pháp riêng của PlantUML. Ví dụ Class dùng lớp để biểu diễn bảng. Các quy tắc chuyển tiền và dữ liệu minh họa chỉ áp dụng cho bài mẫu này.
