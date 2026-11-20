# Hướng dẫn AI Phân tích Use Case thành Kịch bản Thao tác

Tài liệu Excel TKCS thường liệt kê rất chi tiết (có thể tới 200+ Use Case và 500+ Transaction, bao gồm cả các UC giao diện nhỏ như *Xem header*, *Xem banner*, *Xem slogan*). Nếu biến từng UC thành 1 slide hoặc 1 cảnh video riêng thì tài liệu sẽ rất vụn và dài dòng.

Khi đọc `uc_summary.md` / `uc_parsed.json`, AI nên áp dụng 4 nguyên tắc sau để dựng `scenario_plan.json`:

1. **Gom nhóm theo luồng thao tác thực tế (User Journey):**
   - Gom các UC nhỏ cùng màn hình thành **1 Phần / 1 Cảnh** (ví dụ: UC 1–8 về *Xem banner, slide, slogan, header* gom thành 1 phần *"Trang chủ & Điều hướng chung"*).
   - Giữ nguyên mã tham chiếu trong `uc_refs` (vd: `["UC 1", "UC 5", "UC 6"]`) để truy vết ngược lại file Excel khi cần.
2. **Tách theo Tác nhân (Actor) khi cần thiết:**
   - Nếu cùng 1 phân hệ có nhiều vai trò (ví dụ: *Người dân/Doanh nghiệp* vs *Cán bộ tiếp nhận/Admin*), nên tách thành các kịch bản riêng hoặc lọc bằng `--actor` ngay từ bước `parse_uc_excel.py`.
3. **Chuyển Transaction thành Bước thao tác (`steps`):**
   - Trong file Excel, mỗi Transaction thường có 2 vế: *"Người dùng làm gì; Hệ thống hiển thị gì"*.
   - Tách thành `action` (thao tác người dùng) và `system_response` (kết quả trên màn hình), sau đó viết thêm `narration` tự nhiên để đọc thành tiếng hoặc thuyết trình.
4. **Ước lượng thời lượng quay (`est_duration_sec`):**
   - Thao tác đơn giản (chạm mở tab, lướt xem): `8–12 giây`.
   - Thao tác nhập liệu form, chọn dropdown, đính kèm file: `18–30 giây`.

