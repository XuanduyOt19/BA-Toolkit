---
name: puml-to-drawio
description: Chuyển PlantUML đã có thành .drawio chỉnh sửa được từng khối và đường nối, có thể dùng style-guide.md. Dùng khi BA cần kéo thả sơ đồ UML trong diagrams.net.
---

# Chuyển sang Draw.io

Mở tệp nguồn và xác định loại sơ đồ. Giữ nguyên tên, hướng, kiểu mũi tên, điều kiện, thứ tự, bội số và nhãn vai trò. Chuyển một sơ đồ mỗi lần. Ví dụ chạy từ gốc repo, Python 3.10 trở lên, không cần thư viện bổ sung.

```powershell
python "06. Diagrams/puml-to-drawio/scripts/convert.py" "06. Diagrams/puml-drafter/examples/transfer-class.puml" output/transfer-class.drawio --style "06. Diagrams/diagram-style-learner/examples/style-guide.md"
```

[Script](scripts/convert.py) tạo XML không nén, mỗi khối là ô riêng. Bỏ `--style` để dùng mặc định. Có thể thay đường dẫn bằng [sequence](../puml-drafter/examples/transfer-sequence.puml) hoặc [swimlane](../puml-drafter/examples/transfer-swimlane.puml) và đặt tên đích khác. Tệp đã tồn tại được giữ nguyên.

| Loại | Dạng script đọc được |
|---|---|
| Class | `class T {` hoặc `class "Tên" as T {`, một tên trường mỗi dòng, dấu đóng riêng, liên kết `A "1" -- "0..*" B : vai trò`. Bội số và nhãn có thể lược |
| Sequence | Khai báo trước bằng actor, participant có bí danh hoặc tên đơn. Hỗ trợ `->`, `->>`, `-->`, `-->>`, tự gọi, activate, deactivate, alt/else, opt, loop, par, break, end |
| Swimlane | Từ hai làn, start, mỗi hành động một dòng, if/then/else/endif hai nhánh không lồng, stop hoặc end |

Khi gặp cú pháp ngoài phạm vi như fork, vòng lặp activity, tạo/hủy đối tượng hay liên kết đặc biệt, giữ bản gốc. Dựng thủ công phần tương ứng bằng [XML Draw.io](https://www.drawio.com/doc/faq/diagram-source-edit) hoặc chỉnh bản sao tương đương rồi đối chiếu. Không bỏ các bước để ép script chạy. Tạo từng `mxCell` đỉnh có hình học riêng, nối cạnh qua `source` và `target`, đặt bội số sát hai đầu, nhóm nhãn với phần tử. Không nhúng cả hình thành một ảnh.

**Trước khi giao**, mở hoặc [xuất thử](../diagram-exporter/SKILL.md). So từng dòng thông điệp, từng nhánh, bảng, trường và quan hệ. Rà các đường song song, nhãn dài, tự liên kết, luồng chuyển nhiều làn và cạnh cắt qua khối. Dời ô hoặc điểm uốn trên bản đích nếu cần. Kéo thử một khối nếu có trình chỉnh sửa. Nêu rõ kiểm tra nào chưa thực hiện.
