# Cấu Trúc Thư Mục Epic & Quy Chuẩn Đặt Tên Mới

Đây là bảng quy ước đường dẫn và mã dùng chung cho tác giả và người review. Epic đầy đủ có tám thành phần. Nếu cả Epic không có giao diện, ghi “Không áp dụng” và căn cứ trong bảng phân rã cho phần màn hình và thông báo UI. Hồ sơ thực hiện UAT được bàn giao riêng.

---

## 1. Cấu Trúc Thư Mục Chuẩn

```text
ba/
├── Common/                                     # Tài liệu dùng chung toàn dự án / hệ thống
│   ├── Business_rules.md                       # Quy chuẩn nghiệp vụ dùng chung (Phân trang, Sort, Format...)
│   └── Common_messages.md                      # Danh mục mã thông báo dùng chung (MSG_CMN_*)
│
└── <MOD>/                                      # Thư mục theo Mã Phân Hệ (VD: ORD, CRM, INV, HRM, IAM)
    └── EP-<MOD>-<NNN>_<TenEpic>/               # Thư mục Epic
        ├── 1.function-breakdown.md             # Phân rã chức năng theo Actor + Bảng Mapping UC & Transaction
        ├── 2.usecase-diagram.puml              # Sơ đồ Use Case tổng quát của Epic
        ├── 3.erd.puml                          # Sơ đồ Quan hệ Thực thể (Entity Relationship Diagram)
        ├── 4.ldm.puml                          # Mô hình Dữ liệu Logic (Logical Data Model)
        ├── 5.crud-matrix.puml                  # Ma trận CRUD (Entity ↔ Use Case / Transaction)
        ├── 6.usecases/                         # Thư mục chứa các Use Case của Epic
        │   ├── UC-<MOD>-001_<TenUC1>/
        │   │   ├── UC_<TenUC1>.md              # Đặc tả chi tiết Use Case 1 (chia theo Transaction)
        │   │   └── AD_<TenUC1>.puml            # Activity Diagram của Use Case 1
        │   └── UC-<MOD>-002_<TenUC2>/
        │       ├── UC_<TenUC2>.md
        │       └── AD_<TenUC2>.puml
        ├── 7.screens/                          # Thư mục chứa đặc tả các Màn hình / Modal / Drawer
        │   ├── SCR_<TenNhom>_DanhSach.md
        │   ├── SCR_<TenNhom>_ThemMoi.md
        │   ├── SCR_<TenNhom>_ChiTiet.md
        │   └── SCR_<TenNhom>_XacNhanXoa.md
        └── 8.messages.md                       # Danh sách thông báo nghiệp vụ của Epic + Điều kiện hiển thị
```

---

## 2. Cơ Chế Đặt Tên Chi Tiết (Naming Convention)

### 2.1. Quy tắc Mã Phân Hệ (`<MOD>`)
- Độ dài: **2 đến 5 ký tự chữ cái in hoa** (`^[A-Z]{2,5}$`).
- Gợi ý các mã phân hệ tiêu chuẩn:
  - `IAM` (Identity & Access Management - Quản lý người dùng & phân quyền)
  - `MDM` (Master Data Management - Danh mục dùng chung)
  - `CRM` (Customer Relationship Management - Quản lý khách hàng & đối tác)
  - `ORD` (Order Management - Quản lý đơn hàng / bán hàng)
  - `PUR` (Purchasing / Procurement - Quản lý mua hàng)
  - `INV` (Inventory / Warehouse - Quản lý kho & tồn kho)
  - `HRM` (Human Resource Management - Quản lý nhân sự)
  - `FIN` (Finance & Billing - Quản lý tài chính / thanh toán)
  - `RPT` (Reporting & Analytics - Báo cáo thống kê)
  - Giữ mã đã dùng trong dự án. Dùng `APP` khi dự án chưa chia phân hệ.

### 2.2. Quy tắc đặt tên Epic (`EP-<MOD>-<NNN>_<TenEpic>`)
- **Format**: `EP-<MOD>-<NNN>_<TenEpic>`
- **Regex kiểm tra**: `^EP-[A-Z]{2,5}-\d{3,4}_[A-Za-z0-9\-]+$`
- Trong đó:
  - `EP`: Tiền tố cố định chỉ Epic.
  - `<MOD>`: Mã phân hệ viết hoa.
  - `<NNN>`: Số thứ tự Epic gồm 3 chữ số (hoặc 4 chữ số cho dự án cực lớn), bắt đầu từ `001`.
  - `<TenEpic>`: Tên Epic viết theo chuẩn `PascalCase`, tiếng Việt không dấu, không khoảng trắng.
- **Ví dụ đúng**:
  - `EP-ORD-001_QuanLyDonHangBan`
  - `EP-CRM-002_QuanLyKhachHangDoanhNghiep`
  - `EP-IAM-001_QuanLyVaiTroVaPhanQuyen`

### 2.3. Quy tắc đặt tên Use Case (`UC-<MOD>-<NNN>_<TenUseCase>`)
- **Format thư mục**: `UC-<MOD>-<NNN>_<TenUseCase>`
- **Regex kiểm tra**: `^UC-[A-Z]{2,5}-\d{3,4}_[A-Za-z0-9\-]+$`
- **Tên file bên trong thư mục Use Case**:
  - Đặc tả Use Case: `UC_<TenUseCase>.md`
  - Sơ đồ Hoạt động (Activity Diagram): `AD_<TenUseCase>.puml`
- **Lưu ý**: `<TenUseCase>` trong tên thư mục, tên file `UC_` và tên file `AD_` **phải khớp nhau 100%**.
- **Ví dụ đúng**:
  - Thư mục: `6.usecases/UC-ORD-001_TaoDonHang/`
    - File UC: `UC_TaoDonHang.md`
    - File AD: `AD_TaoDonHang.puml`

### 2.4. Quy tắc đặt mã Transaction (`TRX-<UC_NNN>-<TT>`)
- **Format**: `TRX-<UC_NNN>-<TT>`
- Trong đó:
  - `<UC_NNN>`: 3 chữ số của mã Use Case chứa Transaction đó (VD: `001` ứng với `UC-ORD-001`).
  - `<TT>`: Số thứ tự 2 chữ số (`01`, `02`, `03`...) của Transaction trong nội bộ Use Case đó.
- **Ví dụ**:
  - Trong `UC-ORD-001_TaoDonHang`:
    - `TRX-001-01`: Khởi tạo dữ liệu mặc định trên màn hình tạo đơn
    - `TRX-001-02`: Lưu nháp đơn hàng
    - `TRX-001-03`: Lưu và gửi phê duyệt đơn hàng

### 2.5. Quy tắc đặt tên Giao diện (`SCR_<TenGiaoDien>.md`)
- **Format tên file**: `SCR_<TenNhom>_<HanhDongHoacTenManHinh>.md`
- **Regex kiểm tra**: `^SCR_[A-Za-z0-9_]+\.md$`
- **Phân loại Loại giao diện (khai báo bên trong file)**:
  - `Loại giao diện: Page (Màn hình độc lập)`
  - `Loại giao diện: Modal / Popup (Hộp thoại nổi)`
  - `Loại giao diện: Drawer (Ngăn trượt cạnh màn hình)`
- **Ví dụ**:
  - `SCR_DonHang_DanhSach.md`
  - `SCR_DonHang_ThemMoi.md`
  - `SCR_DonHang_ChiTiet.md`
  - `SCR_DonHang_XacNhanXoa.md`

### 2.6. Quy tắc đặt tên Thực thể (`ENT_<TenEntity>`) & Trường dữ liệu (`Fields`)
- **Tên Entity trong văn bản tham chiếu**: `**ENT_<TenEntity>**` (VD: `**ENT_DonHang**`, `**ENT_ChiTietDonHang**`).
- **Tên Entity trong `3.erd.puml` và `4.ldm.puml`**: Dùng `ENT_<TenEntity>` hoặc `<TenEntity>` nhất quán toàn bộ file. Khuyến nghị dùng `ENT_<TenEntity>` để đồng bộ 100% với CRUD Matrix và tài liệu Markdown.
- **Quy tắc đặt tên Field chuẩn** (chi tiết tại `01. Requirements & Analysis/ba-epic-studio/shared/NAMING_RULES.md`):
  - Khóa chính: `*Id: uuid <<PK>>`
  - Mã nghiệp vụ của bản ghi: `Code: string`
  - Tên chính của bản ghi: `Name: string` (hoặc `Ten: string` thống nhất theo ngôn ngữ dự án)
  - Khóa ngoại: `<TenEntityThamChieu>Id: uuid <<FK>> - <Mô tả> (tham chiếu **ENT_<TenEntityThamChieu>**)`
  - Trường 2 trạng thái: Dùng kiểu `boolean` kèm giải thích rõ `(true: ..., false: ...)`
  - Trường nhiều hơn 2 trạng thái: Dùng kiểu `enum` hoặc `string` kèm danh sách các giá trị trạng thái hợp lệ.
  - 4 trường Audit chuẩn ở cuối mỗi Entity trong LDM: `*CreatedBy`, `*CreatedAt`, `*ModifiedBy`, `*ModifiedAt`.

### 2.7. Quy tắc đặt mã Quy tắc nghiệp vụ (`Business Rules`)
- **Cấp toàn Epic**: `**BR-<MOD>-<NNN>**` (VD: `**BR-ORD-001**`, `**BR-ORD-002**`).
- **Cấp cục bộ trong 1 Screen/UC**: `**BR1**`, `**BR2**`, `**BR3**`...

