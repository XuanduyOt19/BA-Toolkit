---
name: ba-pdf
description: Đọc, trích trang, ghép hồ sơ bàn giao PDF và điền biểu mẫu có sẵn tên trường. Dùng khi BA nhận hoặc phát hành tài liệu PDF.
---

# Hồ sơ PDF

Khi trích dẫn, giữ số trang của tài liệu nguồn. Dùng `pypdf` để ghép, lấy trang, đọc lớp chữ hoặc xử lý AcroForm. Với bảng có nhiều ô gộp, đối chiếu lại hàng/cột với bản gốc. Trang chỉ có ảnh cần thêm OCR ở môi trường được phép xử lý hồ sơ.

```sh
python "03. Documentation/ba-pdf/scripts/packet.py" text dac-ta.pdf -o dac-ta.txt
python "03. Documentation/ba-pdf/scripts/packet.py" pages dac-ta.pdf --pages 2,5-7 -o phu-luc.pdf
python "03. Documentation/ba-pdf/scripts/packet.py" merge bien-ban.pdf phu-luc.pdf -o ho-so.pdf
python "03. Documentation/ba-pdf/scripts/packet.py" fields mau.pdf
python "03. Documentation/ba-pdf/scripts/packet.py" fill mau.pdf --values gia-tri.json -o da-dien.pdf
```

Lệnh `pages` dùng số trang người đọc nhìn thấy trong thứ tự tệp, bắt đầu từ 1. Tệp giá trị biểu mẫu là JSON như `{"MaHoSo":"UAT-001"}`. Khi ghép nhiều biểu mẫu, tên trường được thêm tiền tố theo tệp để hai ô cùng tên giữ được giá trị riêng. Mở lại hồ sơ, kiểm tra thứ tự trang và trạng thái hiển thị các ô vừa điền.

Khi xuất Word hoặc slide thành PDF, dùng chức năng Export của Office hoặc `soffice --headless --convert-to pdf --outdir thu-muc-xuat tep.docx` nếu đã có LibreOffice. Kiểm tra ngắt trang, phông tiếng Việt và các bảng/sơ đồ sau chuyển đổi. [Tài liệu pypdf](https://pypdf.readthedocs.io/en/stable/)
