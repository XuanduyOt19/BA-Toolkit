---
name: agent-browser
description: Quan sát trang web hoặc màn hình UAT được giao, chụp bằng chứng theo trạng thái và đối chiếu với đặc tả BA.
---

# Quan sát bản chạy

Nhận URL hoặc tab, vai trò, bản build, dữ liệu mẫu và trạng thái cần quan sát. Nếu chỉ có ảnh thực tế, ghi phiên bản và nguồn ảnh do BA cung cấp. Với trình duyệt kết nối sẵn, dùng snapshot để định vị điều khiển theo nhãn nhìn thấy. Với môi trường dùng CLI `agent-browser`, các thao tác tương ứng là `open`, `snapshot -i` và `screenshot`. [CLI agent-browser](https://github.com/vercel-labs/agent-browser)

Khi nhận việc review giao diện, ưu tiên quan sát, điều hướng và ghi bằng chứng. Thao tác ghi dữ liệu thuộc một ca UAT được giao với tài khoản, môi trường và dữ liệu test phù hợp. Mỗi ảnh cần ghi được vai trò, viewport, bản build và bước của ca. Giữ thông tin đăng nhập trong phiên của client.

Trả những gì quan sát được ở từng trạng thái. Khi BA cần so với Figma, chuyển bằng chứng cho [ba-ui-validation](<../../02. Validation & UAT/ba-ui-validation/SKILL.md>).
