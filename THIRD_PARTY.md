# Nguồn và quyền phân phối

## Nội dung trong bản đóng gói

Các hướng dẫn Word, Excel, PowerPoint, PDF, đồng soạn tài liệu và quan sát trình duyệt trong bản này được viết mới theo công việc của BA. Bộ UAT, hướng dẫn Figma, ví dụ duyệt đơn và các công cụ xuất/nhập kết quả được xây dựng cho repo này. Dữ liệu ví dụ là giả lập.

Phần đặc tả Epic, quy ước và biểu mẫu phát triển từ bộ BA-Skills được cung cấp. Riêng bộ kiểm tra PlantUML có nguồn đối chiếu được là `Skills/skills/osp-plantuml-validator` trong gói ban đầu. Script `fix_puml.py`, ví dụ và mẫu báo cáo có bản tương ứng trong nguồn. Ba script `validate_puml.py`, `puml_comprehensive_validator.py` và `puml_validator_master.py` đã chỉnh phạm vi quét, cách kiểm tra với JAR và kết quả trả về khi có lỗi. Gói nguồn có giấy phép Apache-2.0 tại `Skills/LICENSE`. Bản văn giấy phép đi kèm tại [licenses/Apache-2.0.txt](licenses/Apache-2.0.txt).

Bốn gói Office/PDF cũ đi kèm điều khoản riêng của Anthropic về sao chép và phân phối. Repo này sử dụng các hướng dẫn và mã mới cùng thư viện cài qua Python. Khi tham khảo bản phát hành khác của một skill, đọc giấy phép tại đúng phiên bản. [Kho skill chính thức của Anthropic](https://github.com/anthropics/skills)

## Nhóm kịch bản, slide và video

Năm skill trong [nhóm đào tạo](<01. Requirements & Analysis/usecase-planner/references/training-guide.md>) đến từ bộ VCideo do chủ repo cung cấp. Bản nguồn của `mobile-app-slides-generator` ghi tác giả Duy Xuan Nguyen. Bản ghép giữ thông tin này trong frontmatter, thay dữ liệu dự án bằng ví dụ giả lập và điều chỉnh các bước bàn giao giữa skill. Gói VCideo được cung cấp không kèm giấy phép phân phối riêng. Trước khi phát hành công khai, chủ repo cần xác nhận quyền chia sẻ mã và hướng dẫn của nhóm này. Giấy phép Apache đi kèm áp dụng cho phần PlantUML đã nêu trên.

Slide minh họa quản lý đơn hàng và ảnh ứng dụng đi kèm được tạo từ ví dụ trong repo. Tài liệu, logo, video và ảnh màn hình của dự án thực tế thuộc nguồn riêng.

## Thư viện cài riêng

| Thành phần | Công dụng | Giấy phép của thư viện | Nguồn |
|---|---|---|---|
| python-docx | Tài liệu Word và nhận xét | MIT | [python-docx](https://github.com/python-openxml/python-docx) |
| python-pptx | PowerPoint, biểu đồ gốc và speaker notes | MIT | [python-pptx](https://github.com/scanny/python-pptx) |
| openpyxl | Workbook, dropdown, công thức và đọc lại kết quả | MIT | [openpyxl](https://openpyxl.readthedocs.io/en/stable/) |
| pypdf | Trích chữ, ghép/tách trang và AcroForm | BSD-3-Clause | [pypdf](https://github.com/py-pdf/pypdf) |

Các thư viện trên được cài từ [requirements.txt](requirements.txt). Figma MCP là dịch vụ bên ngoài qua OAuth. MarkItDown, PptxGenJS và CLI agent-browser là công cụ tùy chọn được dẫn nguồn trong skill liên quan. Khi phân phối thêm thư viện, logo, bộ thiết kế hoặc tài liệu dự án, giữ thông báo tác giả và điều khoản áp dụng cho từng thành phần. Chủ repo quyết định giấy phép phát hành cho phần nội dung mình có quyền cấp phép.

Nhóm video sử dụng Pillow, imageio-ffmpeg và edge-tts qua [requirements-media.txt](requirements-media.txt), cùng Playwright qua [package.json](package.json). Trình duyệt và công cụ tổng hợp giọng nói được cài hoặc kết nối riêng.
