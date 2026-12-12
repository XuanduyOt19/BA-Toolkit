# Danh Mục Thông Báo Dùng Chung Toàn Hệ Thống (Common Messages Catalog)

Tài liệu này định nghĩa bộ mã **Common Messages (`MSG_CMN_*`)** chuẩn dùng chung cho mọi Epic và phân hệ. Khi viết đặc tả màn hình (`SCR_*.md`) và danh mục thông báo (`8.messages.md`), BA ưu tiên tái sử dụng các mã dưới đây cho các tình huống chuẩn và chỉ sinh mã mới `MSG_<MOD>_<TYPE>_<NNN>` cho các thông báo nghiệp vụ đặc thù của Epic.

---

## 1. Nhóm Hệ Thống & Kết Nối (`MSG_CMN_SYS_*`)

| Mã thông báo | Loại | Hình thức hiển thị | Nội dung thông báo chuẩn | Điều kiện hiển thị (Trigger Condition) |
|:---|:---|:---|:---|:---|
| **MSG_CMN_SYS_001** | Error | Toast Error | Đã có lỗi hệ thống xảy ra. Vui lòng thử lại sau hoặc liên hệ quản trị viên. | Khi API trả về HTTP 500 / Exception không xác định ở Tầng 5 |
| **MSG_CMN_SYS_002** | Error | Toast Error | Kết nối mạng bị gián đoạn. Vui lòng kiểm tra lại đường truyền Internet. | Khi trình duyệt/client mất kết nối mạng hoặc không gọi được máy chủ |
| **MSG_CMN_SYS_003** | Error | Toast Error | Thời gian phản hồi quá lâu (Timeout). Vui lòng thực hiện lại thao tác. | Khi yêu cầu xử lý vượt quá ngưỡng timeout quy định (VD: 30 giây) |
| **MSG_CMN_SYS_004** | Warning | Alert Banner | Hệ thống đang trong quá trình bảo trì định kỳ hoặc chỉ cho phép xem dữ liệu. | Khi hệ thống bật chế độ Read-only / Maintenance |

---

## 2. Nhóm Xác Thực & Phân Quyền (`MSG_CMN_AUTH_*`)

| Mã thông báo | Loại | Hình thức hiển thị | Nội dung thông báo chuẩn | Điều kiện hiển thị (Trigger Condition) |
|:---|:---|:---|:---|:---|
| **MSG_CMN_AUTH_001** | Error | Toast Error + Redirect | Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại để tiếp tục. | Khi Token hết hạn hoặc không hợp lệ (HTTP 401) ở Tầng 1 |
| **MSG_CMN_AUTH_002** | Error | Empty / 403 State | Bạn không có quyền truy cập màn hình hoặc chức năng này. | Khi người dùng truy cập URL/màn hình không nằm trong danh sách quyền (HTTP 403) |
| **MSG_CMN_AUTH_003** | Error | Toast Error | Bạn không có quyền thực hiện thao tác này. | Khi người dùng kích hoạt Transaction vượt quá quyền được cấp ở Tầng 1 |

---

## 3. Nhóm Kiểm Tra Hợp Lệ Dữ Liệu Chuẩn (`MSG_CMN_VAL_*`)

> **Quy ước tham số**: `{0}` = Tên trường thông tin; `{1}`, `{2}` = Giá trị giới hạn hoặc định dạng yêu cầu.

| Mã thông báo | Loại | Hình thức hiển thị | Nội dung thông báo chuẩn | Điều kiện hiển thị (Trigger Condition) |
|:---|:---|:---|:---|:---|
| **MSG_CMN_VAL_001** | Error | Inline Error | Trường {0} không được để trống. | Khi bỏ trống trường bắt buộc (`Required = Y`) sau khi đã cắt khoảng trắng 2 đầu (Trim) |
| **MSG_CMN_VAL_002** | Error | Inline Error | Trường {0} không được vượt quá {1} ký tự. | Khi độ dài chuỗi nhập vào lớn hơn `Max length` quy định |
| **MSG_CMN_VAL_003** | Error | Inline Error | Trường {0} phải có tối thiểu {1} ký tự. | Khi độ dài chuỗi nhập vào nhỏ hơn `Min length` quy định |
| **MSG_CMN_VAL_004** | Error | Inline Error | Trường {0} không đúng định dạng {1}. | Khi nhập sai định dạng chuẩn (Email, Số điện thoại, Mã số, URL, Regex...) |
| **MSG_CMN_VAL_005** | Error | Inline Error | Giá trị trường {0} đã tồn tại trên hệ thống. Vui lòng kiểm tra lại. | Khi kiểm tra trùng lặp mã/giá trị duy nhất (`Unique`) tại Tầng 4 |
| **MSG_CMN_VAL_006** | Error | Inline Error | Trường {0} phải nằm trong khoảng từ {1} đến {2}. | Khi giá trị số/ngày tháng nằm ngoài biên `Min` – `Max` cho phép |
| **MSG_CMN_VAL_007** | Error | Inline Error | {0} không được lớn hơn {1}. | Khi kiểm tra chéo khoảng ngày/số (VD: *Từ ngày* > *Đến ngày*, *Giá trị tối thiểu* > *Giá trị tối đa*) |
| **MSG_CMN_VAL_008** | Error | Inline Error | Tệp đính kèm {0} không đúng định dạng cho phép ({1}) hoặc vượt quá dung lượng tối đa ({2} MB). | Khi người dùng chọn tải lên file không hợp lệ |

---

## 4. Nhóm Kết Quả Thao Tác CRUD & Tìm Kiếm Chuẩn (`MSG_CMN_CRUD_*`)

| Mã thông báo | Loại | Hình thức hiển thị | Nội dung thông báo chuẩn | Điều kiện hiển thị (Trigger Condition) |
|:---|:---|:---|:---|:---|
| **MSG_CMN_CRUD_001** | Success | Toast Success | Thêm mới {0} thành công. | Ngay sau khi Transaction tạo mới bản ghi hoàn tất thành công ở Tầng 5 |
| **MSG_CMN_CRUD_002** | Success | Toast Success | Cập nhật thông tin {0} thành công. | Ngay sau khi Transaction cập nhật bản ghi hoàn tất thành công ở Tầng 5 |
| **MSG_CMN_CRUD_003** | Success | Toast Success | Xóa {0} thành công. | Ngay sau khi Transaction xóa bản ghi hoàn tất thành công ở Tầng 5 |
| **MSG_CMN_CRUD_004** | Info | Empty State | Chưa có dữ liệu {0} trên hệ thống. | Khi tải màn hình danh sách lần đầu mà bảng chưa có bất kỳ bản ghi nào |
| **MSG_CMN_CRUD_005** | Info | Empty State | Không tìm thấy dữ liệu phù hợp với điều kiện tìm kiếm/lọc. | Khi thực hiện Transaction Tìm kiếm/Lọc mà số kết quả trả về = 0 |
| **MSG_CMN_CRUD_006** | Error | Toast Error | Không thể xóa {0} vì dữ liệu đang được sử dụng ở chức năng khác. | Khi thực hiện Transaction Xóa nhưng bản ghi đã phát sinh dữ liệu ràng buộc khóa ngoại ở Tầng 4 |
| **MSG_CMN_CRUD_007** | Error | Toast Error | Bản ghi {0} không tồn tại hoặc đã bị thay đổi bởi người dùng khác. Vui lòng tải lại trang. | Khi kiểm tra đồng thời (Optimistic Concurrency / State Check) phát hiện bản ghi đã bị xóa/sửa ở Tầng 4 |
| **MSG_CMN_CRUD_008** | Success | Toast Success | Xuất danh sách {0} thành công. | Khi hoàn tất Transaction xuất dữ liệu (Excel/PDF/CSV) |

---

## 5. Nhóm Hộp Thoại Xác Nhận Chuẩn (`MSG_CMN_CFM_*`)

| Mã thông báo | Loại | Hình thức hiển thị | Nội dung thông báo chuẩn | Điều kiện hiển thị (Trigger Condition) |
|:---|:---|:---|:---|:---|
| **MSG_CMN_CFM_001** | Confirm | Confirm Modal | Bạn có chắc chắn muốn xóa {0} này không? Thao tác này không thể hoàn tác. | Khi người dùng bấm nút **Xóa** trên bản ghi (Tầng 3) |
| **MSG_CMN_CFM_002** | Confirm | Confirm Modal | Dữ liệu đang nhập chưa được lưu. Bạn có chắc chắn muốn đóng/rời khỏi màn hình không? | Khi người dùng đã thay đổi dữ liệu trên Form (*Dirty Form*) mà bấm **Đóng / Hủy / Quay lại** (Tầng 3) |
| **MSG_CMN_CFM_003** | Confirm | Confirm Modal | Bạn có chắc chắn muốn chuyển trạng thái {0} sang "{1}" không? | Khi người dùng bấm nút chuyển trạng thái quan trọng (Gửi duyệt, Khóa, Ngừng kích hoạt) ở Tầng 3 |

