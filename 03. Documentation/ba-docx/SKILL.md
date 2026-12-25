---
name: ba-docx
description: Soạn, chỉnh sửa và rà tài liệu Word của BA, gồm đặc tả, biên bản họp, nhận xét theo đoạn và biên bản UAT.
---

# Tài liệu Word

Với đặc tả đang dùng, mở bản sao bằng `python-docx`, tìm đúng heading/bảng và giữ style của mẫu. Thay nội dung trong run hoặc ô cần sửa để giữ định dạng. Trích nội dung theo thứ tự đoạn và bảng bằng `Document.iter_inner_content()`. Kiểm tra header, footer và các bảng lồng riêng khi tài liệu có sử dụng.

Dùng `Document.add_comment(runs=..., text=..., author=..., initials=...)` trong python-docx 1.2 để neo câu hỏi vào đúng đoạn. Với quy trình cần Track Changes, dùng Review/Compare trong Word hoặc công cụ hỗ trợ revision của dự án trên bản sao. Mở lại và kiểm tra chính các đoạn có comment/revision trước khi bàn giao. [Tài liệu python-docx](https://python-docx.readthedocs.io/en/latest/) · [API nhận xét](https://python-docx.readthedocs.io/en/latest/user/comments.html)

## Biên bản nghiệm thu

Lệnh dưới đây tạo Word có heading, bảng số ca theo trạng thái, kết quả thực tế, tham chiếu bằng chứng và phần ký kết luận để trống cho người nghiệm thu.

```sh
python "02. Validation & UAT/ba-uat/scripts/uat.py" docx "02. Validation & UAT/ba-uat/examples/order-approval.json" bien-ban-uat.docx
```

Với biên bản thực tế, thay tệp mẫu bằng JSON kết quả của đợt chạy. Xem lại bố cục trang trước khi xuất bản PDF.
