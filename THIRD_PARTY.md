# Nguồn và giấy phép

BA Toolkit phát hành theo [Apache License 2.0](LICENSE). Tệp này ghi nguồn của các thành phần được phát triển từ bộ khác và các thư viện cần cài riêng.

## Thành phần có nguồn từ bộ khác

| Thành phần | Nguồn | Giấy phép và thay đổi |
|---|---|---|
| [plantuml-validator](<02. Validation & UAT/plantuml-validator/>) | `osp-plantuml-validator` trong bộ BA-Skills | [Apache-2.0](licenses/Apache-2.0.txt). Đã sửa `validate_puml.py`, `puml_comprehensive_validator.py` và `puml_validator_master.py`: phạm vi quét, cách kiểm tra với JAR và kết quả trả về khi có lỗi. |
| [ba-epic-studio](<01. Requirements & Analysis/ba-epic-studio/>) | Quy ước và biểu mẫu đặc tả trong bộ BA-Skills | Đã biên soạn lại quy trình, quy ước và biểu mẫu. |
| [usecase-planner](<01. Requirements & Analysis/usecase-planner/>) và [nhóm đào tạo](<04. Training & User Guides/>) | Bộ VCideo. Bản nguồn của `mobile-app-slides-generator` ghi tác giả Duy Xuan Nguyen. | Đã thay dữ liệu dự án bằng ví dụ giả lập và chỉnh các bước bàn giao giữa skill. |

Các skill `ba-docx`, `ba-xlsx`, `ba-pptx` và `ba-pdf` được viết riêng cho bộ này. Chúng không chứa mã hoặc hướng dẫn từ các skill tài liệu của Anthropic.

## Thư viện cài riêng

Repo không đóng gói các thư viện dưới đây. Mỗi thư viện giữ giấy phép riêng.

| Thư viện | Dùng để | Giấy phép |
|---|---|---|
| [python-docx](https://github.com/python-openxml/python-docx) | Tài liệu Word và nhận xét | MIT |
| [python-pptx](https://github.com/scanny/python-pptx) | PowerPoint, biểu đồ và ghi chú | MIT |
| [openpyxl](https://openpyxl.readthedocs.io/en/stable/) | Workbook Excel | MIT |
| [pypdf](https://github.com/py-pdf/pypdf) | Đọc, ghép, tách và điền PDF | BSD-3-Clause |

Nhóm video và ảnh dùng Pillow, imageio-ffmpeg và edge-tts theo [requirements-media.txt](requirements-media.txt), cùng Playwright theo [package.json](package.json). Xem giấy phép tại trang của từng dự án. `edge-tts` gửi nội dung lời đọc đến dịch vụ trực tuyến của Microsoft.

Figma MCP là dịch vụ bên ngoài, đăng nhập bằng tài khoản của người dùng. Draw.io Desktop, PlantUML, MarkItDown, PptxGenJS và CLI agent-browser là công cụ tùy chọn, không kèm trong repo.

## Tên và nhãn hiệu

Claude, Codex, Antigravity, Figma và các tên sản phẩm khác thuộc chủ sở hữu tương ứng. BA Toolkit là dự án độc lập với các hãng này.
