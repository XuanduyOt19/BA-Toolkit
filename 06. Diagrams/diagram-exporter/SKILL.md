---
name: diagram-exporter
description: Xuất một hoặc nhiều sơ đồ .drawio hoặc HTML tĩnh thành PNG chất lượng cao để dán vào Word. Dùng khi cần ảnh 3×, kiểm tra nét, nhãn và dấu tiếng Việt.
---

# Xuất ảnh sơ đồ

Chạy [export.mjs](scripts/export.mjs) từ gốc repo với Node.js 20 trở lên. Truyền danh sách tệp, đường dẫn có khoảng trắng cần đặt trong dấu nháy. Mỗi đầu vào có tên gốc riêng. Thư mục mặc định là `output/diagrams/`, hệ số mặc định 3. Lệnh trả mã khác 0 nếu có tệp lỗi và không ghi đè PNG cũ.

**Draw.io** cần Draw.io Desktop. Đặt `DRAWIO_BIN` hoặc truyền `--drawio` nếu lệnh `drawio` chưa có trong PATH. Mặc định lấy trang 1. Để chọn trang khác, dùng Desktop từ 27.0.2 với `--page 2` cho trang thứ hai. Dùng thư mục đích riêng cho từng trang.

```powershell
node "06. Diagrams/diagram-exporter/scripts/export.mjs" --drawio "C:\Program Files\draw.io\draw.io.exe" --out output/png output/transfer-class.drawio output/transfer-sequence.drawio
```

**HTML tĩnh** cần Playwright theo `package.json` của repo và Chromium. Nếu chưa có thư viện, cài trong môi trường dự án. Dùng `--browser` trỏ tới Chrome hoặc Edge đã có, hoặc dùng bản Chromium của Playwright. Script tắt JavaScript của trang và chặn yêu cầu mạng. Nhúng CSS, SVG và ảnh trực tiếp. Đặt `data-diagram` lên một khối duy nhất để chụp đúng khung. Nếu thiếu dấu này, script chụp toàn trang.

```powershell
node "06. Diagrams/diagram-exporter/scripts/export.mjs" --scale 3 --out output/png "06. Diagrams/system-diagram-drafter/examples/transfer-system.html"
```

Mở từng PNG ở độ lớn thực và thu về chiều rộng trang Word. Kiểm tra bốn cạnh, font có dấu, dấu ≥, ký hiệu 0..*, nhãn và mũi tên. Nếu khó đọc, chỉnh bố cục hoặc tách sơ đồ rồi xuất lại. Không tăng độ phân giải để che chữ đè. Giao cả nguồn khi BA cần chỉnh sửa tiếp.
