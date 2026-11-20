---
name: ba-epic-studio
description: Làm rõ yêu cầu, phân tích phạm vi thay đổi, viết hoặc rà đặc tả Epic và Use Case. Dùng khi BA cần chốt nghiệp vụ hoặc bàn giao đặc tả cho đội phát triển.
---

# Từ yêu cầu đến đặc tả

Trước khi phân công, xác định người đọc cần quyết định gì và họ cần đầu ra nào. Giữ nguyên mã và thuật ngữ của dự án khi cập nhật tài liệu cũ.

| Yêu cầu của BA | Đầu ra |
|---|---|
| “Đây là ghi chú họp, giúp tôi làm rõ” | Tóm tắt mục tiêu, phạm vi, điều đã thống nhất, giả định và câu hỏi cho đúng người quyết định. Trả ngay trong cuộc trao đổi nếu BA chỉ cần bản nháp. |
| “Đổi hạn mức duyệt, ảnh hưởng đến đâu?” | Bảng thay đổi trước/sau, nguồn, mã quy tắc, UC, màn hình, dữ liệu, tiêu chí nghiệm thu và ca UAT hiện có bị ảnh hưởng. Ghi lý do và việc cần làm ở từng dòng. |
| “Viết UC này” hoặc “sửa màn hình này” | Chỉ tạo hoặc cập nhật phần được giao. Dùng tài liệu liên quan để đối chiếu. |
| “Viết SRS để trình duyệt” | Chuyển phạm vi, UC, BR và AC đã chốt sang [gen-srs](../gen-srs/SKILL.md). |
| “Lập bộ đặc tả Epic” | Lập bảng UC–giao dịch, thiết kế dữ liệu rồi viết và rà bộ Epic đầy đủ theo quy ước bên dưới. |
| “Review đặc tả đã có” | Báo cáo phát hiện có vị trí, bằng chứng, mức ảnh hưởng và người xử lý. Chỉ sửa tài liệu khi yêu cầu bao gồm chỉnh sửa. |

## Làm rõ nghiệp vụ

Đọc [hướng dẫn phân tích đầu vào](references/input-analysis-guide.md). Một yêu cầu có thể đến từ biên bản họp, ticket hoặc đặc tả cũ. Đánh dấu nội dung suy ra là **giả định**. Nếu chưa biết ai được duyệt, cách tính tiền hoặc điều kiện chuyển trạng thái, ghi câu hỏi và ảnh hưởng của từng phương án. Tiếp tục viết phần đã có căn cứ.

Mỗi tiêu chí chấp nhận cần có vai trò, điều kiện và kết quả người dùng có thể quan sát. Giữ mã tiêu chí ổn định khi chỉnh sửa. Đặc tả kết thúc ở các tiêu chí này. Việc soạn và thực hiện test case là yêu cầu riêng.

## Lập và rà Epic

[Cấu trúc Epic và cách đặt mã](references/epic-structure-and-naming.md) là quy ước chung về đường dẫn và tên. Bản đầy đủ có tám thành phần. Khi giao dịch chạy nền, ghi tác nhân kích hoạt và nơi theo dõi kết quả. Khi cả Epic không có UI, ghi lý do ở bảng phân rã và xét phần giao diện, thông báo theo phạm vi thực tế.

Đọc [cách phân công](references/parallel-agents-workflow.md) khi có nhiều tác giả. Một người cũng có thể thực hiện tuần tự với cùng đầu vào và đầu ra. Dùng [các mẫu đặc tả](shared/templates), [quy tắc đặt tên dữ liệu](shared/NAMING_RULES.md) và [danh mục thông báo](shared/COMMON_MESSAGES.md) cho phần liên quan. Cuối cùng đối chiếu theo [tiêu chí review](references/review-and-scoring-criteria.md).

