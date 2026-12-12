---
name: system-diagram-drafter
description: Vẽ sơ đồ tổng quan hệ thống, phân tầng và tích hợp từ phạm vi nghiệp vụ hoặc tài liệu kiến trúc. Xuất HTML tĩnh có SVG hoặc Draw.io chỉnh sửa được.
---

# Sơ đồ tổng quan hệ thống

Xác định ranh giới cần giải thích, khối bên trong, bên ngoài, trách nhiệm và dữ liệu trao đổi. Ghi lại từng kết nối theo bên gửi, bên nhận, nội dung và chiều. Chỉ ghi giao thức, hàng đợi, công nghệ hoặc nơi lưu khi tài liệu có căn cứ. Màn hình đơn lẻ thường chỉ đủ cho sơ đồ ngữ cảnh.

| Thành phần | Dùng khi nào |
|---|---|
| Ranh giới | Cần phân biệt hệ thống đang xét với vai trò và dịch vụ bên ngoài |
| Khối chức năng | Một hệ thống, dịch vụ hay phân hệ có trách nhiệm riêng được xác nhận |
| Tầng hoặc vùng | Cần phân biệt kênh giao tiếp, xử lý nghiệp vụ, tích hợp hoặc dữ liệu |
| Đường nối có nhãn | Hai khối thực sự trao đổi. Ghi động từ và đối tượng, đầu mũi tên chỉ nơi nhận |
| Chú giải | Có nhiều kiểu nét hoặc màu mang ý nghĩa. Ghi điều kiện phát sự kiện nếu chỉ một nhánh dùng |

**HTML** phù hợp khi cần ảnh để đưa vào tài liệu. Lấy [sơ đồ chuyển tiền](examples/transfer-system.html) làm mẫu. Viết SVG trong một khối `data-diagram`, có `viewBox`, chữ thật và CSS nội bộ. Dùng phông đọc được tiếng Việt. Không cần máy chủ, script hay tài nguyên từ xa.

**Draw.io** phù hợp khi BA cần kéo thả. Tạo XML không nén theo [mô hình trang](https://www.drawio.com/doc/faq/diagram-source-edit), mỗi khối và vùng là một vertex, mỗi kết nối là một edge có đầu nguồn, đích và nhãn. Có thể dùng lớp `Drawing` từ [drawing.py](../puml-to-drawio/scripts/drawing.py) để tạo ô, cạnh và lưu bản mới. Dựng trực tiếp từ kiến trúc, không ép thành sơ đồ lớp.

Nếu nhận `style-guide.md`, áp dụng phông, màu và độ dày nét tương ứng. Đọc lần lượt các đường từ tác nhân đến đích và đối chiếu với nguồn. Ghi rõ phần nằm ngoài phạm vi. Đây là góc nhìn kiến trúc, không gắn nhãn chuẩn UML cho bản vẽ tự do. [Xuất PNG](../diagram-exporter/SKILL.md) khi được giao.
