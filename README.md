# BA Toolkit

**Bộ skill và agent giúp Business Analyst đi từ yêu cầu nghiệp vụ đến SRS, sơ đồ, test case UAT và tài liệu hướng dẫn.**

![Skill](https://img.shields.io/badge/skill-21-0b6e69) ![Agent](https://img.shields.io/badge/agent-8-0b6e69) ![Công cụ](https://img.shields.io/badge/Claude_Code_·_Codex_·_Antigravity-30536e) [![Giấy phép](https://img.shields.io/badge/license-Apache_2.0-555)](LICENSE)

[Ví dụ](#ví-dụ-chuyển-tiền) · [Cài đặt](#cài-đặt) · [Cách dùng](#cách-dùng) · [Danh mục skill](#danh-mục-skill) · [Agent](#agent) · [Đóng góp](#đóng-góp)

## Ví dụ: chuyển tiền

Một yêu cầu ngắn của ngân hàng giả lập:

> Khách hàng chuyển tiền. Đủ số dư thì tiếp nhận, không đủ thì từ chối.

Tài khoản đang có **1.000.000 đồng**. BA cần chốt điều gì xảy ra ngay tại ranh giới:

| Số tiền chuyển | Kết quả |
|---:|---|
| 999.999 đồng | Đã tiếp nhận |
| **1.000.000 đồng** | **Đã tiếp nhận** |
| 1.000.001 đồng | Từ chối, lý do *Không đủ số dư* |

<p align="center">
  <img src="examples/chuyen-tien/man-hinh-app.png" width="840" alt="Ba màn hình app chuyển tiền: nhập 1.000.000 đồng, kết quả Đã tiếp nhận khi chuyển đúng số dư, kết quả Không đủ số dư khi chuyển thêm một đồng">
</p>

Từ [yêu cầu này](examples/chuyen-tien/yeu-cau.md), bộ công cụ tạo ra:

| Đầu ra | Skill | Xem kết quả |
|---|---|---|
| Đặc tả SRS | `gen-srs` | [Xem trên GitHub](examples/chuyen-tien/SRS-chuyen-tien.md) · [Word](examples/chuyen-tien/SRS-chuyen-tien.docx) |
| 3 test case UAT | `ba-uat` | [Excel](examples/chuyen-tien/UAT-chuyen-tien.xlsx) |
| Sơ đồ quy trình | `puml-drafter` | [PlantUML](<06. Diagrams/puml-drafter/examples/transfer-swimlane.puml>) · [Draw.io](<06. Diagrams/puml-to-drawio/examples/transfer-swimlane.drawio>) · [Các sơ đồ khác](<06. Diagrams/README.md>) |

<p align="center">
  <img src="06.%20Diagrams/diagram-exporter/examples/transfer-swimlane.png" width="560" alt="Sơ đồ chuyển tiền: khách hàng gửi yêu cầu, cổng chuyển tiền kiểm tra số dư rồi tiếp nhận hoặc từ chối">
</p>

## Cài đặt

**Cách 1. Mở thẳng repo.** Phù hợp để dùng thử hoặc làm việc ngay trong repo.

```sh
git clone https://github.com/XuanduyOt19/BA-Toolkit.git
```

Mở thư mục `BA-Toolkit` bằng Claude Code, Codex hoặc Antigravity.

**Cách 2. Cài vào dự án có sẵn.** Cần Python 3.10 trở lên. Chạy từ thư mục `BA-Toolkit`:

```sh
python tools/install.py "duong/dan/du-an"
```

Lệnh này cài cho cả ba công cụ. Thêm `--tool codex` để chọn một công cụ, `--update` để cập nhật bản đã cài. Nếu dự án có skill trùng tên, lệnh dừng và không ghi đè.

| Công cụ | Skill | Agent |
|---|---|---|
| Claude Code | `.claude/skills/` | `.claude/agents/` |
| Codex | `.agents/skills/` | `.codex/agents/` |
| Antigravity | `.agents/skills/` | `.agents/agents/` |

<details>
<summary><strong>Thư viện cho việc xuất tệp</strong></summary>

Chỉ cần khi chạy script xuất Word, Excel, PowerPoint, PDF hoặc video. Với cách 2, chạy các lệnh này trong thư mục `.ba-toolkit` của dự án.

| Việc cần làm | Lệnh |
|---|---|
| Word, Excel, PowerPoint, PDF | `python -m pip install -r requirements.txt` |
| Slide từ video, dựng video | `python -m pip install -r requirements-media.txt` |
| Quay web, xuất ảnh sơ đồ HTML | `npm install`, sau đó `npx playwright install chromium` |

Xuất ảnh từ tệp `.drawio` cần thêm Draw.io Desktop. Đối chiếu thiết kế cần [kết nối Figma](<02. Validation & UAT/ba-ui-validation/references/figma-mcp.md>).

</details>

## Cách dùng

Giao việc bằng câu bình thường, kèm tài liệu đầu vào. Nêu tên skill nếu bạn muốn chọn đích danh.

> Dùng `ba-epic-studio` đọc biên bản họp này. Liệt kê điều đã chốt, giả định và câu hỏi cần hỏi lại khách hàng.

> Dùng `ba-uat` viết test case cho UC-TRF-01 theo SRS đính kèm. Có ca dưới, bằng và trên số dư. Xuất Excel.

> Dùng `ba-diagram-agent` đọc tài liệu này rồi vẽ sequence và swimlane. Giao cả .puml và .drawio.

Bạn vẫn là người chốt nghiệp vụ. Các skill đánh dấu giả định và câu hỏi còn mở để bạn xác nhận trước khi phát hành.

## Danh mục skill

| Nhóm | Skill | Dùng để |
|---|---|---|
| **[Yêu cầu và phân tích](<01. Requirements & Analysis/>)** | [`ba-epic-studio`](<01. Requirements & Analysis/ba-epic-studio/SKILL.md>) | Làm rõ yêu cầu, phân tích ảnh hưởng thay đổi, viết đặc tả Epic và Use Case |
|  | [`gen-srs`](<01. Requirements & Analysis/gen-srs/SKILL.md>) | Viết SRS có nguồn và truy vết, xuất Word hoặc Markdown |
|  | [`usecase-planner`](<01. Requirements & Analysis/usecase-planner/SKILL.md>) | Chuyển danh sách Use Case thành kịch bản cho slide và video |
| **[Kiểm tra và UAT](<02. Validation & UAT/>)** | [`ba-uat`](<02. Validation & UAT/ba-uat/SKILL.md>) | Soạn test case UAT, xuất Excel, nhập kết quả, lập biên bản |
|  | [`ba-ui-validation`](<02. Validation & UAT/ba-ui-validation/SKILL.md>) | Đối chiếu màn hình thật hoặc đặc tả với thiết kế Figma |
|  | [`plantuml-validator`](<02. Validation & UAT/plantuml-validator/SKILL.md>) | Kiểm tra cấu trúc văn bản của sơ đồ PlantUML |
| **[Tài liệu](<03. Documentation/>)** | [`doc-coauthoring`](<03. Documentation/doc-coauthoring/SKILL.md>) | Cùng soạn biên bản, đề xuất, đặc tả qua nhiều lượt góp ý |
|  | [`ba-docx`](<03. Documentation/ba-docx/SKILL.md>) | Soạn, sửa và nhận xét tài liệu Word |
|  | [`ba-xlsx`](<03. Documentation/ba-xlsx/SKILL.md>) | Lập ma trận yêu cầu, bảng độ phủ, workbook nghiệm thu |
|  | [`ba-pptx`](<03. Documentation/ba-pptx/SKILL.md>) | Làm slide họp, cập nhật số liệu biểu đồ có sẵn |
|  | [`ba-pdf`](<03. Documentation/ba-pdf/SKILL.md>) | Trích trang, ghép hồ sơ, điền biểu mẫu PDF |
| **[Đào tạo và hướng dẫn sử dụng](<04. Training & User Guides/>)** | [`mobile-app-slides-generator`](<04. Training & User Guides/mobile-app-slides-generator/SKILL.md>) | Làm slide hướng dẫn từ ảnh hoặc video màn hình app |
|  | [`training-slides`](<04. Training & User Guides/training-slides/SKILL.md>) | Làm bài giảng có mục tiêu, bài tập và ghi chú giảng viên |
|  | [`mobile-tutorial-video`](<04. Training & User Guides/mobile-tutorial-video/SKILL.md>) | Dựng video hướng dẫn app có giọng đọc và phụ đề |
|  | [`web-tutorial-video`](<04. Training & User Guides/web-tutorial-video/SKILL.md>) | Tự quay thao tác web và dựng video hướng dẫn |
| **[Tiện ích](<05. Utilities/>)** | [`agent-browser`](<05. Utilities/agent-browser/SKILL.md>) | Quan sát trang web, chụp bằng chứng theo trạng thái |
| **[Sơ đồ](<06. Diagrams/>)** | [`puml-drafter`](<06. Diagrams/puml-drafter/SKILL.md>) | Vẽ Sequence, Swimlane và Class bằng PlantUML |
|  | [`system-diagram-drafter`](<06. Diagrams/system-diagram-drafter/SKILL.md>) | Vẽ sơ đồ tổng quan và tích hợp hệ thống |
|  | [`puml-to-drawio`](<06. Diagrams/puml-to-drawio/SKILL.md>) | Chuyển PlantUML sang Draw.io để kéo thả |
|  | [`diagram-style-learner`](<06. Diagrams/diagram-style-learner/SKILL.md>) | Học màu, phông và bố cục từ sơ đồ mẫu |
|  | [`diagram-exporter`](<06. Diagrams/diagram-exporter/SKILL.md>) | Xuất sơ đồ thành ảnh PNG nét cao |

## Agent

Agent nhận trọn một phần việc và có thể chạy song song khi làm bộ đặc tả lớn.

| Agent | Việc phụ trách |
|---|---|
| [`ba-orchestrator-agent`](agents/specifications/ba-orchestrator-agent.md) | Nhận yêu cầu, chọn đầu ra, phân công và tổng hợp câu hỏi còn mở |
| [`ba-uc-writer-agent`](agents/specifications/ba-uc-writer-agent.md) | Viết Use Case, luồng chính và ngoại lệ |
| [`ba-screen-msg-writer-agent`](agents/specifications/ba-screen-msg-writer-agent.md) | Đặc tả màn hình và thông báo |
| [`ba-quality-reviewer-agent`](agents/specifications/ba-quality-reviewer-agent.md) | Rà mâu thuẫn và truy vết giữa các tài liệu |
| [`ba-uat-writer-agent`](agents/uat/ba-uat-writer-agent.md) | Viết ca nghiệm thu từ đặc tả |
| [`ba-field-reviewer-agent`](agents/uat/ba-field-reviewer-agent.md) | Rà trường bắt buộc, giá trị biên và điều kiện phụ thuộc |
| [`ba-ui-reviewer-agent`](agents/uat/ba-ui-reviewer-agent.md) | Đối chiếu giao diện và ghi bằng chứng |
| [`ba-diagram-agent`](agents/diagrams/ba-diagram-agent.md) | Đọc tài liệu, chọn loại sơ đồ và vẽ |

## Đóng góp

Chỉ sửa **bản gốc** trong các thư mục `01.` đến `06.` và `agents/`. Các thư mục `.claude/`, `.codex/` và `.agents/` chứa tệp đăng ký sinh tự động.

```sh
python tools/sync_registry.py
python -m unittest discover -s tests
```

Bộ test cần Python 3.11 trở lên và các thư viện trong `requirements-media.txt`. Khi thêm hoặc đổi tên skill, cập nhật cả bảng danh mục ở trên. Bộ test sẽ báo nếu README thiếu skill hoặc có liên kết hỏng. Tài liệu dự án đặt trong `ba/`, `uat/` hoặc `output/` ở gốc repo sẽ được Git bỏ qua.

## Giấy phép

Phát hành theo [Apache License 2.0](LICENSE). Nguồn và giấy phép của các thành phần khác nằm trong [THIRD_PARTY.md](THIRD_PARTY.md). Dữ liệu trong mọi ví dụ là giả lập.
