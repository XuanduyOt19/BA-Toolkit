# Bộ Phân Loại Thông Báo, Cơ Chế Sinh Mã & Điều Kiện Hiển Thị Chuẩn Flow BA

Tài liệu này chuẩn hóa **Cơ chế sinh mã thông báo mới**, **Bộ phân loại các loại thông báo**, **Hình thức hiển thị trên UI**, và **Điều kiện kích hoạt (Trigger Condition)** theo đúng dòng chảy nghiệp vụ chuẩn của Business Analyst (BA).

---

## 1. Cơ Chế Sinh Mã Thông Báo Mới (2 Tầng Phân Cấp)

Hệ thống mã thông báo được chia thành **2 tầng tách biệt** để vừa tái sử dụng tối đa các thông báo chuẩn toàn hệ thống, vừa quản lý chặt chẽ các thông báo nghiệp vụ đặc thù của từng Epic:

### 1.1. Tầng 1: Common Messages (`MSG_CMN_<CAT>_<NNN>`)
- **Định nghĩa**: Các thông báo chuẩn dùng chung cho toàn bộ các phân hệ trong hệ thống (được định nghĩa sẵn tại `01. Requirements & Analysis/ba-epic-studio/shared/COMMON_MESSAGES.md`).
- **Cấu trúc mã**: `MSG_CMN_<CAT>_<NNN>`
  - `CMN`: Common (Dùng chung)
  - `<CAT>`: Nhóm chức năng chuẩn (5 nhóm):
    1. `SYS`: Hệ thống, kết nối mạng, lỗi máy chủ (`500`, `502`, `Timeout`).
    2. `AUTH`: Xác thực đăng nhập (`401`), phân quyền chức năng/thao tác (`403`).
    3. `VAL`: Kiểm tra tính hợp lệ cơ bản của trường nhập liệu (Bắt buộc nhập, Độ dài, Định dạng, Khoảng giá trị, Trùng lặp cơ bản).
    4. `CRUD`: Thông báo kết quả thao tác Thêm / Sửa / Xóa / Tìm kiếm / Trạng thái rỗng chuẩn.
    5. `CFM`: Hộp thoại xác nhận thao tác chuẩn (Xác nhận xóa, Xác nhận hủy khi đã nhập liệu, Xác nhận gửi duyệt).
  - `<NNN>`: Số thứ tự 3 chữ số (`001` – `999`).
- **Cơ chế truyền tham số động (`Placeholders`)**:
  - Sử dụng `{0}`, `{1}`, `{2}` để truyền tên trường hoặc giá trị giới hạn khi hiển thị thực tế trên màn hình.
  - *Ví dụ*: `MSG_CMN_VAL_001` có mẫu: `"Trường {0} không được để trống."` → Khi áp dụng cho trường `Mã đơn hàng` trên `SCR_DonHang_ThemMoi`, hiển thị: `"Trường Mã đơn hàng không được để trống."`

### 1.2. Tầng 2: Domain / Epic Messages (`MSG_<MOD>_<TYPE>_<NNN>`)
- **Định nghĩa**: Các thông báo chứa logic nghiệp vụ đặc thù của Phân hệ (`<MOD>`) / Epic hiện tại.
- **Cấu trúc mã**: `MSG_<MOD>_<TYPE>_<NNN>`
  - `<MOD>`: Mã phân hệ (VD: `ORD`, `CRM`, `INV`, `HRM`...).
  - `<TYPE>`: Phân loại bản chất thông báo (5 loại):
    - `SUC` (**Success**): Phản hồi hoàn tất một giao dịch nghiệp vụ đặc thù.
    - `ERR` (**Error**): Lỗi vi phạm quy tắc nghiệp vụ (`Business Rule`), ràng buộc toàn vẹn dữ liệu, hoặc trạng thái không hợp lệ.
    - `WRN` (**Warning**): Cảnh báo nghiệp vụ (cho phép người dùng biết rủi ro nhưng không chặn cứng, hoặc yêu cầu xác nhận thêm).
    - `CFM` (**Confirm**): Câu hỏi xác nhận có chứa điều kiện/ngữ cảnh nghiệp vụ đặc thù.
    - `INF` (**Info**): Thông báo hướng dẫn, nhắc nhở hoặc giải thích trạng thái nghiệp vụ.
  - `<NNN>`: Số thứ tự 3 chữ số (`001` – `999`), đánh số riêng cho từng `<TYPE>` (hoặc phân dải theo Use Case khi chạy Sub-agent song song: UC 1 dùng `001–049`, UC 2 dùng `050–099`...).

---

## 2. Bộ Phân Loại Các Loại Thông Báo & Hình Thức Hiển Thị (UI Patterns)

Mỗi thông báo bắt buộc phải được gán đúng **Loại (`Type`)** và **Hình thức hiển thị (`UI Pattern`)** theo bảng quy chuẩn dưới đây:

| STT | Hình thức hiển thị (`UI Pattern`) | Loại thông báo áp dụng | Vị trí & Hành vi UI chuẩn | Khi nào sử dụng (Ngữ cảnh BA) |
|:---:|:---|:---|:---|:---|
| 1 | **Inline Field Error** | `VAL`, `ERR` (gắn với 1 trường cụ thể) | Hiển thị dòng chữ đỏ ngay bên dưới ô input/control; đường viền ô input chuyển sang màu đỏ; tự động focus vào ô lỗi đầu tiên. | Khi người dùng bỏ trống trường bắt buộc, nhập sai định dạng, vượt độ dài, hoặc API báo lỗi trùng mã trên đúng trường đó. |
| 2 | **Toast / Snackbar** | `SUC`, `CRUD`, `SYS`, `AUTH`, `ERR` (cấp thao tác) | Hộp thông báo nhỏ nổi ở góc trên bên phải (Top-Right). Với `SUC`/`INF`: tự động đóng sau **3–5 giây**. Với `ERR`: tự đóng sau **5–8 giây** hoặc có nút `[x]` để đóng. | Ngay sau khi hoàn tất 1 Transaction (Lưu, Duyệt, Xóa thành công) hoặc khi gặp lỗi hệ thống/phân quyền không gắn với ô input nào. |
| 3 | **Confirm Modal / Dialog** | `CFM`, `WRN` (cần quyết định) | Popup nổi giữa màn hình, làm mờ nền (Backdrop), chặn tương tác bên ngoài. Có Tiêu đề, Nội dung câu hỏi, nút **Chính (Xác nhận/Đồng ý)** và nút **Phụ (Hủy/Quay lại)**. | Trước khi thực thi các Transaction nhạy cảm: Xóa bản ghi, Hủy đơn, Từ chối duyệt, Khóa tài khoản, hoặc đóng Form khi dữ liệu đang sửa dở (*Dirty Form*). |
| 4 | **Alert Banner / Callout** | `WRN`, `INF`, `ERR` (lỗi chéo nhiều trường / trạng thái bản ghi) | Thanh thông báo tĩnh nằm ở đầu trang hoặc đầu Form thông tin. Có màu nền nhạt theo mức độ (Đỏ: Error, Vàng: Warning, Xanh: Info). | Khi bản ghi đang ở trạng thái đặc biệt (VD: *"Bản ghi đã bị từ chối - Lý do: ..."*), hoặc khi lỗi kiểm tra chéo phức tạp giữa nhiều bảng/trường. |
| 5 | **Empty State** | `INF`, `CRUD` | Hiển thị biểu tượng (Icon/Illustration) kèm dòng chữ thông báo ngay giữa vùng bảng danh sách hoặc vùng kết quả. | Khi truy cập danh sách lần đầu chưa có bản ghi nào (`MSG_CMN_CRUD_004`) hoặc khi tìm kiếm/lọc không có kết quả khớp (`MSG_CMN_CRUD_005`). |

---

## 3. Chuẩn Flow Nghiệp Vụ BA: Khi Nào Hiển Thị Thông Báo? (5 Tầng Kiểm Tra)

Với giao dịch có giao diện, xét các tầng dưới đây và mô tả những tầng áp dụng. Thao tác đọc dữ liệu có thể chỉ cần kiểm tra quyền và hiển thị kết quả. Với tác vụ chạy nền, ghi điều kiện kích hoạt và nơi nhận kết quả theo đặc tả, chẳng hạn lịch sử xử lý.

```
[Người dùng kích hoạt Transaction (VD: Bấm nút "Lưu" / "Phê duyệt" / "Xóa")]
       │
       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TẦNG 1: KIỂM TRA XÁC THỰC & PHÂN QUYỀN (Auth & Permission)              │
│ - Điều kiện: Chưa đăng nhập / Hết hạn token / Không có quyền thực hiện  │
│ - Thông báo: MSG_CMN_AUTH_001 / MSG_CMN_AUTH_002 (Toast Error / 403)    │
│ - Hành động: Dừng luồng ngay lập tức.                                   │
└─────────────────────────────────────────────────────────────────────────┘
       │ (Hợp lệ)
       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TẦNG 2: KIỂM TRA DỮ LIỆU ĐẦU VÀO PHÍA CLIENT (Client-side Validation)   │
│ - Thứ tự kiểm tra trên từng trường:                                     │
│   (2.1) Trim khoảng trắng 2 đầu → Kiểm tra Bắt buộc nhập (Required)     │
│   (2.2) Kiểm tra Độ dài tối thiểu / tối đa (MinLength / MaxLength)      │
│   (2.3) Kiểm tra Kiểu dữ liệu & Định dạng (Email, SĐT, Số, Ngày tháng)  │
│   (2.4) Kiểm tra Miền giá trị & Logic chéo trên Form (Từ ngày <= Đến ngày)│
│ - Thông báo: MSG_CMN_VAL_001..006 (Inline Field Error dưới từng trường) │
│ - Hành động: Highlight tất cả trường lỗi, focus vào trường lỗi đầu tiên,│
│              KHÔNG gọi API lên Server.                                  │
└─────────────────────────────────────────────────────────────────────────┘
       │ (Hợp lệ 100%)
       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TẦNG 3: HỘP THOẠI XÁC NHẬN NGƯỜI DÙNG (User Confirmation - Nếu có)      │
│ - Điều kiện: Áp dụng cho Transaction Xóa, Hủy, Phê duyệt, Từ chối...    │
│ - Thông báo: MSG_CMN_CFM_* hoặc MSG_<MOD>_CFM_* (Confirm Modal)         │
│ - Hành động:                                                            │
│   + Nếu bấm [Hủy] / [Đóng]: Đóng Modal, giữ nguyên màn hình, dừng luồng.│
│   + Nếu bấm [Xác nhận]: Khóa nút bấm (Loading state), gọi API xử lý.    │
└─────────────────────────────────────────────────────────────────────────┘
       │ (Người dùng Xác nhận hoặc Transaction không cần Confirm)
       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TẦNG 4: KIỂM TRA QUY TẮC NGHIỆP VỤ PHÍA SERVER (Server Business Rules)  │
│ - Thứ tự kiểm tra tại Backend/Service:                                  │
│   (4.1) Kiểm tra tồn tại & Trạng thái bản ghi (State & Concurrency Check)│
│   (4.2) Kiểm tra trùng lặp dữ liệu trong DB (Unique / Duplicate Check)  │
│   (4.3) Kiểm tra ràng buộc tham chiếu khi Xóa/Sửa (Reference Check)     │
│   (4.4) Kiểm tra các Quy tắc nghiệp vụ đặc thù (BR-<MOD>-*)             │
│ - Thông báo: MSG_<MOD>_ERR_* / MSG_CMN_VAL_005 (Inline Error hoặc Toast)│
│ - Hành động: Bỏ trạng thái Loading, hiển thị lỗi, giữ nguyên dữ liệu đã │
│              nhập trên Form để người dùng sửa lại.                      │
└─────────────────────────────────────────────────────────────────────────┘
       │ (Pass toàn bộ Business Rules)
       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ TẦNG 5: THỰC THI DB & PHẢN HỒI KẾT QUẢ (Persistence & Feedback)         │
│ - TH1 (Thành công): Commit Transaction vào DB                           │
│   + Hiển thị Toast Success: MSG_CMN_CRUD_001..003 hoặc MSG_<MOD>_SUC_*  │
│   + Cập nhật UI: Đóng Modal / Điều hướng về Danh sách / Reload dữ liệu. │
│ - TH2 (Lỗi Hạ tầng / DB Exception / Timeout): Rollback Transaction      │
│   + Hiển thị Toast Error: MSG_CMN_SYS_001 ("Lỗi hệ thống, thử lại sau") │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Cấu Trúc Bảng Thông Báo Chuẩn Trong `8.messages.md`

Trong mỗi Epic, file `8.messages.md` phải trình bày bảng thông báo với **6 cột chuẩn** để thể hiện đầy đủ cả nội dung lẫn điều kiện hiển thị:

```markdown
# Danh Sách Thông Báo Nghiệp Vụ - Epic EP-<MOD>-<NNN>

## 1. Thông báo dùng chung được sử dụng trong Epic (Common Messages)

| Mã thông báo | Loại | Hình thức hiển thị | Nội dung thông báo | Điều kiện hiển thị (Trigger) | Tham chiếu sử dụng |
|:---|:---|:---|:---|:---|:---|
| **MSG_CMN_VAL_001** | Error | Inline Error | Trường {0} không được để trống | Khi bỏ trống trường bắt buộc và rời ô nhập hoặc bấm Lưu | **SCR_DonHang_ThemMoi** |
| **MSG_CMN_CRUD_001** | Success | Toast | Thêm mới dữ liệu thành công | Sau khi thực thi thành công **TRX-002-01** | **SCR_DonHang_ThemMoi** |
| **MSG_CMN_CFM_001** | Confirm | Confirm Modal | Bạn có chắc chắn muốn xóa bản ghi này không? | Khi bấm nút Xóa trên dòng dữ liệu (**TRX-003-01**) | **SCR_DonHang_XacNhanXoa** |

## 2. Thông báo nghiệp vụ đặc thù của Epic (Domain Messages)

| Mã thông báo | Loại | Hình thức hiển thị | Nội dung thông báo | Điều kiện hiển thị (Trigger) | Tham chiếu sử dụng |
|:---|:---|:---|:---|:---|:---|
| **MSG_ORD_ERR_001** | Error | Inline Error | Số lượng đặt ({0}) vượt quá tồn kho khả dụng ({1}) | Khi kiểm tra tồn kho tại **TRX-002-02** (vi phạm **BR-ORD-001**) | **SCR_DonHang_ThemMoi** |
| **MSG_ORD_CFM_001** | Confirm | Confirm Modal | Đơn hàng vượt hạn mức công nợ. Bạn có muốn gửi cấp trên phê duyệt ngoại lệ? | Khi bấm Gửi duyệt (**TRX-002-03**) mà tổng tiền > hạn mức còn lại | **SCR_DonHang_ThemMoi** |
| **MSG_ORD_SUC_001** | Success | Toast | Gửi phê duyệt đơn hàng thành công | Sau khi hoàn tất **TRX-002-03** và chuyển trạng thái sang Chờ duyệt | **SCR_DonHang_ThemMoi** |
```

