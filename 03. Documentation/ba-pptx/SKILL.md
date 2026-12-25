---
name: ba-pptx
description: Tạo hoặc cập nhật PowerPoint cho workshop, họp chốt phương án và bàn giao UAT. Dùng khi cần slide có thể chỉnh sửa, biểu đồ gốc hoặc ghi chú người trình bày.
---

# Slide cho cuộc họp BA

Chốt người nghe, quyết định cần đưa ra và mẫu trình bày đang dùng. Với workshop, đưa tình huống, phương án và câu hỏi quyết định lên slide. Với báo cáo UAT, hiển thị số ca theo trạng thái, các điểm đang vướng và người cần chốt.

- **Cập nhật deck sẵn có.** Mở qua `python-pptx`, chọn slide theo tiêu đề và placeholder theo layout của mẫu. Giữ master, theme, tỉ lệ trang, ghi chú và đối tượng ngoài phạm vi. Với deck có hoạt ảnh hoặc thành phần nhúng, mở lại bằng PowerPoint để kiểm tra sau khi sửa.
- **Tạo deck mới.** Dùng textbox, bảng và biểu đồ gốc để người nhận tiếp tục sửa được số liệu. Nguồn và chi tiết quyết định nằm trong speaker notes. Trong dự án Node đã có PptxGenJS, dùng slide master và biểu đồ native của thư viện. [python-pptx](https://python-pptx.readthedocs.io/en/latest/) · [PptxGenJS](https://gitbrent.github.io/PptxGenJS/)
- **Đọc và kiểm tra.** Có thể dùng Microsoft MarkItDown để trích nội dung trước khi biên tập. Phần bố cục cần xem trong PowerPoint hoặc bản PDF render. Kiểm tra tiêu đề dài, nhãn biểu đồ và chữ tiếng Việt. [Microsoft MarkItDown](https://github.com/microsoft/markitdown)

## Thay số liệu trên deck có sẵn

Với biểu đồ cột, thanh, đường hoặc tròn có workbook nhúng, liệt kê biểu đồ rồi chọn đúng số slide và shape-id. Ví dụ dưới đây giả sử kết quả liệt kê là slide 2, shape-id 5.

```sh
python "03. Documentation/ba-pptx/scripts/chart.py" list hop-nghiep-vu.pptx
python "03. Documentation/ba-pptx/scripts/chart.py" update hop-nghiep-vu.pptx --slide 2 --shape-id 5 --data so-lieu.json --output hop-nghiep-vu-moi.pptx
```

Tệp dữ liệu nhận dạng `{"categories":["Tháng 1","Tháng 2"],"series":[{"name":"Đơn chờ duyệt","values":[12,9]}]}`. Công cụ cập nhật cả dữ liệu biểu đồ và workbook nhúng trong bản xuất. Giữ thứ tự các chuỗi số liệu để màu và chú giải tiếp tục khớp với mẫu. [API biểu đồ python-pptx](https://python-pptx.readthedocs.io/en/latest/api/chart.html)

## Báo cáo UAT từ dữ liệu

Chạy từ gốc bộ công cụ. Lệnh tạo slide 16:9 với biểu đồ PowerPoint chỉnh sửa được, số ca chưa chạy/đạt/lỗi/bị chặn, các vấn đề mở và ghi chú truy về nguồn. Dùng tệp kết quả sau đợt chạy để báo cáo thực tế.

```sh
python "02. Validation & UAT/ba-uat/scripts/uat.py" pptx "02. Validation & UAT/ba-uat/examples/order-approval.json" bao-cao-uat.pptx
```
