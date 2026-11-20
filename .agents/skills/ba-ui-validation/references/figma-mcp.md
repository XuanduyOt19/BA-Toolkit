# Kết nối Figma cho đợt review

Bộ công cụ có [cấu hình MCP cấp dự án](../../../../.mcp.json) cho client đọc `.mcp.json` như Claude Code. Mở repo bằng client và đăng nhập OAuth bằng tài khoản có quyền đọc file. Với Codex CLI, thêm server riêng như dưới đây rồi làm theo hướng dẫn đăng nhập của client.

```sh
codex mcp add figma --url https://mcp.figma.com/mcp
```

Trong Codex app có thể chọn plugin Figma và đăng nhập. Dùng một cấu hình Figma phù hợp với client đang chạy. Thông tin đăng nhập được quản lý bởi client. [Hướng dẫn kết nối từ Figma](https://developers.figma.com/docs/figma-mcp-server/remote-server-installation/)

## Từ đường dẫn đến bằng chứng

- Nhận liên kết tới lựa chọn cụ thể từ Figma Design. Với link dạng `/design/FILE_KEY/...?...node-id=12-34`, đối số thường là `fileKey=FILE_KEY` và `nodeId=12:34`. Với link nhánh, dùng khóa của nhánh. Xem tham số công cụ đang công bố. Một số client nhận trực tiếp URL.
- Chỉ sử dụng thao tác đọc. Lấy ngữ cảnh bằng `get_design_context`, lấy ảnh bằng `get_screenshot`. Khi kết quả quá lớn, đọc cấu trúc bằng `get_metadata` rồi truy vấn node con liên quan. Nếu client đặt tiền tố khác, chọn công cụ được đăng ký tương ứng. [Danh mục công cụ Figma MCP](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/)
- Với frame bị xóa, lỗi quyền, giới hạn lượt gọi hoặc thiếu ảnh bản chạy, ghi nguồn nào còn thiếu. Có thể đối chiếu từ ảnh xuất do BA cung cấp và ghi rõ đó là ảnh xuất. Thời điểm đọc MCP và phiên bản thiết kế được duyệt là hai thông tin riêng.
- Lưu báo cáo theo màn hình tại `uat/<phân-hệ>/<đợt>/ui/` nếu BA yêu cầu tệp. Đường dẫn đến bản UAT, ảnh nghiệp vụ và liên kết thiết kế của dự án thuộc hồ sơ đợt test.
