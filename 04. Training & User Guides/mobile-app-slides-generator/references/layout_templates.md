# Quy chuẩn bố cục các Slide HDSD Mobile App (Layout Templates)

## 1. Hệ thống Slide tiêu chuẩn (Deck Architecture)
Mỗi bộ slide HDSD ứng dụng di động chuẩn 16:9 (`13.333" x 7.50"`) gồm 6 loại trang chính:
1. **Slide 1 - Trang bìa (Cover Slide)**:
   - **`style: "white"` (Mặc định)**: Nền trắng trang trọng, dải màu Vàng Gold (`#F2B10C`) & Đỏ (`#C8102E`) trên đỉnh, Logo / Logo căn giữa (`1.17" x 1.55"`), tên cơ quan chủ quản, nhãn tài liệu đỏ, pill tag xanh `"ỨNG DỤNG DI ĐỘNG (MOBILE APP)"`, tên hệ thống lớn (`Pt 30`), mô tả đối tượng và chân trang nền Navy Dark (`#142C63`).
   - **`style: "navy"` (Tuỳ chọn Doanh nghiệp hiện đại)**: Nền Navy Dark toàn trang, dải vàng dọc bên trái và 3 thẻ metadata ở đáy.
2. **Slide 2 - Tổng quan & Mục tiêu (Overview & Objectives)**:
   - 4 thẻ nội dung đối xứng (2x2: `MỤC TIÊU TÀI LIỆU`, `ĐỐI TƯỢNG SỬ DỤNG`, `ĐẶC ĐIỂM NỀN TẢNG DI ĐỘNG`, `LỢI ÍCH & HIỆU QUẢ ỨNG DỤNG`).
   - Hỗ trợ mảng `bullets` gồm các cặp `["• Cụm từ khóa in đậm:", " Nội dung giải thích chi tiết"]` hoặc chuỗi `desc`.
3. **Slide 3 - Mục lục chương trình (Flat 2-Column Table of Contents)**:
   - **Bố cục 2 cột phẳng (Flat 2-Column List)**: Không chia thành các hộp nhóm cứng nhắc, liệt kê trực diện từ `01` đến `N` (ví dụ 11–12 phân hệ).
   - Mỗi mục là 1 thẻ bo góc nền `#F4F7FB`, thanh nhấn màu (Navy cho cột 1, Gold cho mục cuối cột 1, Đỏ cho cột 2), huy hiệu số nền Navy, tiêu đề in đậm và mô tả ngắn.
4. **Slide Phân cách chuyên đề (Section Dividers)**:
   - Nền Navy Dark `#142C63`, dải dọc Vàng Gold bên trái (`0.28"`).
   - Số thứ tự chuyên đề cực lớn (`Pt 72` màu Vàng Gold), thanh kẻ ngang Vàng Gold (`2.40" x 0.05"`), nhãn `"NỘI DUNG TRỌNG TÂM"`, tiêu đề phân hệ (`Pt 28` trắng) và Logo ở góc dưới phải.
5. **Slide Hướng dẫn thao tác từng bước (Step-by-Step Instruction Slides)**:
   - **Bên trái (1/4, `X=0.72"`, `W=2.63"`, `H=5.55"`)**: Phone mockup Titanium viền mỏng bo góc tròn chứa ảnh chụp màn hình thực tế từ video.
   - **Bên phải (3/4, `X=3.60"`, `W=9.10"`)**:
     - Thẻ `MỤC ĐÍCH & Ý NGHĨA` (nền `#EEF2F8`, thanh nhấn Vàng Gold).
     - Tiêu đề `CÁC BƯỚC THỰC HIỆN` kèm đường kẻ phân cách mảnh.
     - Các bước thao tác đánh số `1, 2, 3, 4` bằng huy hiệu tròn màu đỏ `#C8102E`. Khoảng cách dọc giữa các bước được **chia động tự động** (`Inches(3.08) / len(steps)`) để đảm bảo 3 hay 4 bước đều vừa khít, không bao giờ tràn đè lên hộp Lưu ý ở đáy.
     - Hộp `LƯU Ý NGHIỆP VỤ` (Tip Box) ở đáy (`Y=6.28"`, `H=0.62"`) màu vàng kem `#FFFBEB` với thanh viền cam `#D97706`.
6. **Slide Kết thúc (Closing Slide)**:
   - Mặc định (`style: "emblem"`): Nền Navy Dark, Logo trung tâm, lời cảm ơn `Pt 34`, tên đơn vị màu Vàng Gold, thông tin tổng đài hỗ trợ và dải Vàng-Đỏ chân trang.
   - Tuỳ chọn (`style: "cards"`): Hiển thị 3 thẻ liên hệ (Tổng đài, Email, Website).

## 2. Chế độ Xuất Slide Lẻ & Kịch bản Thuyết trình
- **Chỉ xuất 1 slide Mục lục**: Dùng cờ `--only-toc` khi người dùng chỉ cần tạo/cập nhật nhanh 1 file PowerPoint chứa trang Mục lục phẳng 2 cột.
- **Chỉ xuất 1 slide Bước thao tác**: Dùng cờ `--only-step "10:2"` (Phân hệ 10, bước 2) hoặc `--only-step "Trợ giúp pháp lý"` để xuất riêng 1 slide tính năng.
- **Xuất kèm Kịch bản thuyết trình đào tạo (`.md`)**: Dùng cờ `--export-script "KICH_BAN_DAO_TAO.md"` để sinh đồng bộ kịch bản lời thoại giảng viên theo từng slide, đồng thời tự động nhúng vào phần **Speaker Notes** của file `.pptx`.

## 3. Quy tắc Kỹ thuật trong python-pptx & PowerPoint COM
- Huy hiệu số (Badges): Luôn đặt `tf.word_wrap = False` và `margin = 0` để tránh số bị ngắt thành 2 dòng.
- Độ phân giải ảnh preview: Sử dụng PowerPoint COM (`export_preview.ps1`) với đường dẫn tuyệt đối (`Resolve-Path`) để xuất PNG 1920x1080 (Full HD).
- Xử lý khóa file: Nếu file PowerPoint đang mở (`PermissionError`), tự động lưu sang hậu tố `_v2.pptx`, `_v3.pptx`.
