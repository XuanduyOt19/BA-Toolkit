# Swimlane · Ai phụ trách bước nào?

Swimlane là cách trình bày **Activity Diagram** bằng các phân vùng trách nhiệm. Chọn một tiêu chí chia làn nhất quán, thường là vai trò hoặc bộ phận. Đặt mỗi hành động trong làn của bên thực hiện.

| Thành phần | Chức năng | Dùng khi |
|---|---|---|
| ActivityPartition · `\|Cổng chuyển tiền\|` | Nhóm hành động theo trách nhiệm | Khai báo làn hoặc chuyển người xử lý. Việc đổi làn tự nó không phải một bước |
| InitialNode · `start` | Chấm đặc khởi phát luồng | Bắt đầu phạm vi xét, trước hành động đầu tiên |
| Action · `:Kiểm tra số dư;` | Chữ nhật bo góc ghi việc làm | Diễn đạt một hành động bằng động từ và đối tượng |
| ControlFlow · mũi tên đầu mở | Cho phép bước sau chạy | Có quan hệ trước sau, kể cả lúc bàn giao qua làn |
| Decision · `if (...) then ([...])` | Hình thoi chọn một đường ra | Có điều kiện làm thay đổi luồng, đặt tại làn ra quyết định |
| Guard · `[≥ số tiền]`, `[< số tiền]` | Điều kiện trên cạnh đi ra | Phân biệt các khả năng. Dùng tối đa một nhánh `[else]` |
| Merge · `endif` khi các nhánh tiếp tục | Hình thoi gom đường thay thế | Bước chung chạy khi một đường đến. Không chờ tất cả |
| Fork · `fork` / `fork again` | Thanh đậm tách các công việc đồng thời | Cần khởi phát nhiều nhánh độc lập |
| Join · `end fork` | Thanh đậm đồng bộ | Mặc định cần đủ các nhánh đến mới làm tiếp |
| Vòng lặp · `while` / `endwhile` | Quay lại khi điều kiện còn đúng | Có bước sửa, thử lại hoặc duyệt nhiều phần tử. Ghi điều kiện thoát |
| ActivityFinal · `stop` | Chấm đặc trong vòng tròn | Chấm dứt toàn bộ hoạt động đang xét |
| FlowFinal · `end` | Vòng tròn có X | Chỉ kết thúc luồng đi đến nó, các luồng khác vẫn có thể chạy |

Đọc thử từng đường từ đầu tới cuối. Nhánh bị từ chối có quay lại sửa hay dừng? Một nhánh đã kết thúc có khiến join chờ vô hạn? Kiểm tra người thực hiện ở cả hai đầu mọi lần đổi làn. Không vẽ fork chỉ vì có nhiều người tham gia.

[Ví dụ kiểm tra số dư](../examples/transfer-swimlane.puml) · [OMG UML 2.5, §15.2–15.3, §15.6, §16](https://www.omg.org/spec/UML/2.5/PDF) · [Cú pháp Activity](https://plantuml.com/activity-diagram-beta)
