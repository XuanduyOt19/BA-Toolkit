---
name: plantuml-validator
description: Kiểm tra cấu trúc sơ đồ PlantUML của một Use Case hoặc toàn Epic, kể cả các Activity Diagram nằm trong thư mục con.
---

# Kiểm tra sơ đồ

Từ thư mục gốc bộ công cụ, truyền đường dẫn thư mục Epic hoặc một tệp. Lệnh `--epic` quét đệ quy, hiển thị đường dẫn từng sơ đồ và trả mã khác 0 nếu gặp lỗi hoặc không tìm thấy tệp.

```sh
python "02. Validation & UAT/plantuml-validator/scripts/puml_validator_master.py" --epic --directory ba/ORD/EP-ORD-001_QuanLyDon --report review.json
python "02. Validation & UAT/plantuml-validator/scripts/puml_validator_master.py" duyet-don.puml
```

Nếu đang đứng trong thư mục Epic, gọi script bằng đường dẫn tương ứng và chỉ truyền `--epic`. Dùng `--fix` khi được giao sửa lỗi cơ học như thiếu chỉ thị mở/đóng hoặc BOM. Xem lại phần thay đổi trước khi bàn giao.

Bộ kiểm tra mặc định đọc cấu trúc văn bản và quy ước của dự án. Khi máy có Java, thêm `--plantuml-jar duong/dan/plantuml.jar` để yêu cầu dựng từng sơ đồ. Công cụ kiểm tra kết quả trả về từ JAR và báo lỗi nếu không dựng được. [Tài liệu PlantUML](https://plantuml.com/command-line)
