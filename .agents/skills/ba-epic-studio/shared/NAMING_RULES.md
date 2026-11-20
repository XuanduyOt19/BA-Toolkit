# Quy Chuẩn Đặt Tên Thực Thể (Entity) & Trường Dữ Liệu (Field)

Tài liệu này định nghĩa quy tắc đặt tên chuẩn cho các thực thể (`Entity`) và thuộc tính (`Field`) trong `3.erd.puml`, `4.ldm.puml`, `5.crud-matrix.puml` và các tài liệu đặc tả giao diện `SCR_*.md`.

---

## 1. Quy Tắc Đặt Tên Thực Thể (Entity Naming)

- **Tiền tố chuẩn khi tham chiếu**: `**ENT_<TenEntity>**` (PascalCase, tiếng Việt không dấu hoặc tiếng Anh thống nhất toàn dự án).
- **Ví dụ đúng**:
  - `**ENT_KhachHang**`, `**ENT_DonHang**`, `**ENT_ChiTietDonHang**`, `**ENT_SanPham**`, `**ENT_KhoHang**`
- **Nguyên tắc**:
  - Danh từ số ít, mô tả đúng bản chất đối tượng nghiệp vụ.
  - Khớp chính xác 100% (case-sensitive) giữa `3.erd.puml`, `4.ldm.puml`, `5.crud-matrix.puml`, `UC_*.md` và `SCR_*.md`.

---

## 2. Quy Tắc Đặt Tên Trường Dữ Liệu (Field Naming)

### 2.1. Trường Khóa Chính (`Primary Key`)
- Mọi thực thể nghiệp vụ đều sử dụng khóa chính chuẩn:
  ```plantuml
  *Id: uuid <<PK>> - ID định danh bản ghi
  ```

### 2.2. Trường "Mã" Nghiệp Vụ (`Code`)
- **QUY TẮC**: Trường biểu diễn mã định danh nghiệp vụ của chính thực thể đó **PHẢI** đặt tên là `Code` (không lặp lại tên thực thể như `MaKhachHang`, `MaSanPham`, `MaDonHang`).
- ✅ **ĐÚNG**:
  ```plantuml
  entity ENT_KhachHang {
      *Id: uuid <<PK>> - ID bản ghi
      *Code: string - Mã khách hàng
      *Ten: string - Tên khách hàng
  }
  ```
- ❌ **SAI**: `MaKhachHang: string`, `MaKH: string`.

### 2.3. Trường "Tên" Của Thực Thể (`Ten` / `Name`)
- **QUY TẮC**: Trường tên chính thức của bản thân thực thể đó đặt là `Ten` (hoặc `Name` nếu dự án dùng tiếng Anh).
- **Ngoại lệ**: Chỉ ghép thêm tên đối tượng khi trường đó là tên lưu dư thừa (denormalized/snapshot) của một thực thể khác (ví dụ trong `ENT_DonHang` lưu snapshot `TenKhachHang` tại thời điểm đặt hàng).

### 2.4. Trường Khóa Ngoại (`Foreign Key`) – BẮT BUỘC Ghi Tham Chiếu
- **QUY TẮC**: Mọi trường khóa ngoại phải có hậu tố `Id`, đánh dấu `<<FK>>` và **bắt buộc ghi rõ tham chiếu tới `**ENT_<EntityName>**`** trong phần mô tả.
- **Mẫu chuẩn**:
  ```plantuml
  <TenDoiTuong>Id: uuid <<FK>> - <Mô tả ngắn> (tham chiếu **ENT_<TenEntity>**)
  ```
- ✅ **ĐÚNG**:
  ```plantuml
  KhachHangId: uuid <<FK>> - ID khách hàng đặt mua (tham chiếu **ENT_KhachHang**)
  KhoXuatId: uuid <<FK>> - ID kho xuất hàng (tham chiếu **ENT_KhoHang**)
  NhanVienPhuTrachId: uuid <<FK>> - ID nhân viên phụ trách (tham chiếu **ENT_NhanVien**)
  ```
- ❌ **SAI** (thiếu tham chiếu `**ENT_...**`):
  ```plantuml
  KhachHangId: uuid <<FK>> - ID khách hàng
  ```

### 2.5. Trường Chỉ Có 2 Trạng Thái (`Boolean`) – BẮT BUỘC
- **QUY TẮC**: Các trường chỉ có đúng 2 giá trị đối lập (Bật/Tắt, Hoạt động/Ngừng hoạt động, Có/Không, Mặc định/Không mặc định) **PHẢI** dùng kiểu `boolean` và ghi rõ ý nghĩa của `true` / `false`.
- **Mẫu chuẩn**:
  ```plantuml
  <FieldName>: boolean - <Mô tả> (true: <Ý nghĩa khi true>, false: <Ý nghĩa khi false>)
  ```
- ✅ **ĐÚNG**:
  ```plantuml
  *IsActive: boolean - Trạng thái hoạt động (true: Đang hoạt động, false: Ngừng hoạt động)
  IsDefault: boolean - Là địa chỉ mặc định (true: Mặc định, false: Thường)
  ```
- **Lưu ý**: Nếu trường có **từ 3 trạng thái trở lên** (VD: `Lưu nháp`, `Chờ duyệt`, `Đã duyệt`, `Từ chối`, `Đã hủy`), **PHẢI** dùng kiểu `enum` hoặc `string` và liệt kê rõ tập giá trị trạng thái.

### 2.6. Bốn Trường Audit Chuẩn (BẮT BUỘC Ở Cuối Mỗi Entity Trong LDM)
- Để đồng bộ với kiến trúc Database của đội Development, mọi Entity trong `4.ldm.puml` phải có đủ 4 trường Audit bắt buộc (`*`) ở cuối:
  ```plantuml
  *CreatedBy: uuid <<FK>> - ID người dùng tạo bản ghi
  *CreatedAt: datetime - Thời điểm tạo bản ghi
  *ModifiedBy: uuid <<FK>> - ID người dùng cập nhật cuối
  *ModifiedAt: datetime - Thời điểm cập nhật cuối
  ```

---

## 3. Ví Dụ Thực Thể Chuẩn Hoàn Chỉnh Trong `4.ldm.puml`

```plantuml
entity ENT_DonHang {
    *Id: uuid <<PK>> - ID đơn hàng
    *Code: string - Mã đơn hàng
    *KhachHangId: uuid <<FK>> - ID khách hàng (tham chiếu **ENT_KhachHang**)
    *NgayDatHang: datetime - Ngày giờ đặt hàng
    *TongTienHang: decimal - Tổng tiền hàng trước thuế
    *TienThue: decimal - Tổng tiền thuế GTGT
    *TongThanhToan: decimal - Tổng tiền khách phải thanh toán
    *TrangThai: enum - Trạng thái đơn (DRAFT: Lưu nháp, PENDING: Chờ duyệt, APPROVED: Đã duyệt, REJECTED: Từ chối, CANCELLED: Đã hủy)
    GhiChu: string - Ghi chú đơn hàng
    *CreatedBy: uuid <<FK>> - ID người dùng tạo bản ghi
    *CreatedAt: datetime - Thời điểm tạo bản ghi
    *ModifiedBy: uuid <<FK>> - ID người dùng cập nhật cuối
    *ModifiedAt: datetime - Thời điểm cập nhật cuối
}
```

