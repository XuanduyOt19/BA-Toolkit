# Hướng dẫn Phân tích Video & Viết Kịch bản Thuyết minh (`script_writing_guide.md`)

Khi người dùng chỉ cung cấp **duy nhất file video quay màn hình thao tác app**, Agent thực hiện quy trình 4 bước sau để tự động biến video câm thành video hướng dẫn hoàn chỉnh:

## 1. Đọc hiểu diễn biến thao tác từ Contact Sheet
Sau khi chạy `survey_video.py`, mở các ảnh `sheet_01.jpg`, `sheet_02.jpg`... bằng công cụ đọc ảnh và ghi nhận:
1. **Các phân hệ lớn (Parts)**: Xác định thời điểm chuyển sang một màn hình chức năng mới (ví dụ: Trang chủ, Menu 3 gạch, Tin tức, Văn bản pháp luật, Hỏi đáp, Thông báo, Hồ sơ cá nhân...).
2. **Đường dẫn thao tác (Breadcrumb)**: Ghi đúng chuỗi điều hướng xuất hiện trên màn hình ở mỗi phần, ví dụ:
   - `"Đường dẫn: Trang chủ > Thanh điều hướng chung > Tùy chỉnh tiện ích"`
   - `"Đường dẫn: Thanh menu dưới cùng > Thẻ \"Tin tức\""`
3. **Các phân đoạn hành động nhỏ (Subs)**: Chia mỗi phần thành các câu 15–35 giây khớp với từng thao tác chạm/vuốt/nhập liệu trên màn hình.

## 2. Nguyên tắc viết lời thoại tối ưu cho `edge-tts` (Giọng `vi-VN-HoaiMyNeural`)
- **Tốc độ đọc tự nhiên**: Tiếng Việt đọc rõ ràng khoảng **2.5 – 3.2 từ/giây**. Một đoạn `[00:00 - 00:20]` (20 giây) nên viết khoảng **45–60 từ**.
- **Chỉ mô tả thao tác thực tế nhìn thấy trên màn hình**: Dùng động từ hướng dẫn trực tiếp (*"Nhấn vào..."*, *"Vuốt sang trái..."*, *"Chạm biểu tượng..."*, *"Tích chọn..."*).
- **Tránh ký tự gây vấp giọng**: Hạn chế ngoặc đơn phức tạp, ký hiệu đặc biệt hoặc viết tắt khó đọc; các tên nút bấm trên giao diện có thể đặt trong ngoặc kép hoặc nháy đơn ngắn gọn (script `generate_voiceover.py` sẽ tự làm sạch khi gửi sang TTS trong khi vẫn giữ nguyên ngoặc kép đẹp mắt trên thẻ ASS).
- **Nếu video thao tác nhanh hơn lời giải thích**: Script `generate_voiceover.py` sẽ tự động tăng tốc vừa đủ (tối đa `+30%`) và đẩy lùi nhẹ `play_start` (khoảng cách tối thiểu `0.25s`) để 2 câu không bao giờ đọc đè lên nhau.

## 3. Quy tắc Độ dài câu trên Thẻ Lời thoại (ASS Card)
- Thẻ thoại bên phải (`h=600px`) hiển thị đẹp nhất với **2 đến 4 câu ngắn** (khoảng 35–65 từ mỗi phân đoạn `subs`).
- Nếu một phân hệ kéo dài hơn 40 giây, nên tách thành **2–3 phân đoạn `subs` liên tiếp** để chữ trên thẻ thoại luôn thoáng, cỡ chữ lớn dễ đọc và chuyển nhịp theo đúng thao tác tay người dùng.

