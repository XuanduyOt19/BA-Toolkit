# Thông số Bố cục 16:9 & Định dạng Phụ đề ASS (`layout_and_ass_specs.md`)

Tài liệu này định nghĩa chuẩn thiết kế khung hình **1920x1080 (16:9 Full HD)** cho video hướng dẫn sử dụng Mobile App từ video quay màn hình dọc.

## 1. Cảnh 1: Màn hình Giới thiệu (Intro 10 giây)
- **Nền tổng thể**: `#F8FAFC` (Light Slate Clean).
- **Khung thẻ trung tâm**: `x=210, y=160, w=1500, h=760`, nền trắng, viền `#CBD5E1` (2px), dải nhấn đỉnh thẻ `h=12px` màu `#1565C0`.
- **Thành phần chữ căn giữa** (nạp qua UTF-8 `textfile` để tránh lỗi dấu tiếng Việt):
  - Dòng trên (`y=310`, `36pt`, `#1565C0`): `"HƯỚNG DẪN SỬ DỤNG"`
  - Tiêu đề chính (`y=410`, `54pt`, `#0F172A`): Tên Mobile App
  - Thanh phân cách (`y=510`, `w=300, h=4`, `#2563EB`)
  - Nhãn chuyên đề (`y=580`, `30pt`, `#1E40AF`, nền hộp `#DBEAFE`): Tên phần hướng dẫn
  - Chân thẻ (`y=760`, `20pt`, `#64748B`): Thông tin cơ quan / hệ thống
- **Âm thanh Intro**: Giọng đọc `edge-tts` trễ `800ms` (`adelay=800|800`) kèm `apad` đủ 10 giây.

## 2. Cảnh 2: Giao diện Hướng dẫn Chính (Split Layout)
- **Video màn hình dọc bên trái**:
  - Scale giữ nguyên tỷ lệ theo chiều cao `1080px` (`scale=-2:1080`), đặt tại `x=0, y=0`.
  - Bề rộng tự động tính theo độ phân giải gốc (`scaled_w = round(orig_w * 1080 / orig_h)` làm tròn chẵn, ví dụ video `9:19.5` có `scaled_w ≈ 498px`).
  - Đường phân cách dọc (`x=scaled_w, w=2, h=1080`, màu `#CBD5E1`).
- **Khu vực thông tin hướng dẫn bên phải (`card_x = max(scaled_w + 80, 560)`)**:
  - **Nhãn danh mục (`Category`)**: `y=125`, `20pt`, `#64748B` (`"HƯỚNG DẪN TÍNH NĂNG ỨNG DỤNG"`).
  - **Huy hiệu Phần (`PartBadge`)**: `y=175`, `26pt`, chữ trắng trên nền `#1565C0` (`BorderStyle=3`).
  - **Huy hiệu Tiêu đề phân hệ (`TitleBadge`)**: `y=178`, `24pt`, chữ xanh đậm `#1E40AF` trên nền tím/xanh nhạt (`&H00FEAEDB` trong ASS BGR).
  - **Thanh Đường dẫn (`Breadcrumb`)**: Hộp `y=230, h=52` nền `#EFF6FF`, viền `#BFDBFE`, thanh nhấn trái `#2563EB` (`w=6px`), chữ `"Đường dẫn: ..."`.
  - **Thẻ Lời thoại hướng dẫn (`Narration Card`)**: Hộp `y=310, h=600` nền trắng, viền `#CBD5E1`, thanh nhấn trái `#1565C0` (`w=8px`).
    - Nhãn `"LỜI THOẠI HƯỚNG DẪN"` tại `y=355`.
    - Nội dung thuyết minh `34pt`, màu `#0F172A`, tự động ngắt dòng theo bề rộng thẻ và đồng bộ chính xác theo `play_start` từ `timeline_resolved.json`.

## 3. Quy tắc Kỹ thuật FFmpeg trên Windows
- Luôn truyền đường dẫn file `.ass` dạng tên file tương đối kết hợp `cwd=work_dir` khi gọi bộ lọc `subtitles='master_overlay.ass'` để tránh lỗi ký tự `:` hoặc khoảng trắng trên Windows.
- Các chữ tiêu đề Intro luôn ghi ra file `.txt` UTF-8 và đọc bằng `textfile=` thay vì nhúng trực tiếp chuỗi vào `drawtext=text='...'`.

