---
name: ba-xlsx
description: Lập và cập nhật workbook Excel cho BA, gồm ma trận yêu cầu, độ phủ UAT, công thức tổng hợp và nhập kết quả theo mã ca.
---

# Excel cho BA

Đọc tên sheet, tiêu đề, khóa dòng, kiểu dữ liệu và công thức trước khi cập nhật workbook hiện có. Dùng `openpyxl` giữ công thức khi mở để sửa, bật `keep_vba=True` khi cần giữ macro trong `.xlsm` và ghi đúng phần mở rộng. Kiểm tra đồ họa hoặc phần nhúng phức tạp bằng Excel trên bản sao.

Phân biệt ô nhập, ô công thức và mã dạng text. Với dữ liệu trao đổi CSV/TSV, xác định delimiter, encoding và cột giữ số 0 đầu. Khi cần bảng tổng hợp động, dùng công thức và dropdown gốc của Excel. Dùng openpyxl để ghi công thức rồi tính lại bằng Excel hoặc LibreOffice. Đối chiếu với kết quả tính độc lập trước khi phát hành bảng số liệu. [Tài liệu openpyxl](https://openpyxl.readthedocs.io/en/stable/)

## Workbook nghiệm thu

```sh
python "02. Validation & UAT/ba-uat/scripts/uat.py" xlsx "02. Validation & UAT/ba-uat/examples/order-approval.json" ca-uat.xlsx
python "02. Validation & UAT/ba-uat/scripts/uat.py" import-results "02. Validation & UAT/ba-uat/examples/order-approval.json" ca-uat.xlsx ket-qua.json
```

Workbook có bốn sheet **Tổng quan**, **Ca UAT**, **Độ phủ**, **Câu hỏi**. BA có thể lọc theo vai trò, ưu tiên và trạng thái, sắp xếp các ca rồi điền kết quả. Khi nhập lại, công cụ ghép theo mã ca, kiểm tra các cột đặc tả và yêu cầu bằng chứng cho PASS/FAIL. Tệp JSON mới có thể dùng cho báo cáo Word và PowerPoint.
