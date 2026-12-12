# BA Toolkit

Bộ **16 skill và 7 agent** dành cho Business Analyst. Dùng để viết đặc tả yêu cầu phần mềm (SRS), chuẩn bị nghiệm thu người dùng (UAT) và làm tài liệu hướng dẫn sử dụng (HDSD) từ cùng một bộ yêu cầu nghiệp vụ.

[Chọn skill](#chọn-skill-theo-công-việc) · [Xem ví dụ duyệt đơn](#ví-dụ-duyệt-đơn-bán-hàng) · [Tra danh mục](#danh-mục-skill-và-agent) · [Bảo trì repo](#bảo-trì-repo)

## Chọn skill theo công việc

| Tôi cần… | Skill để bắt đầu | Đầu vào nên có |
|---|---|---|
| **Viết SRS** để trình duyệt | [gen-srs](<01. Requirements & Analysis/gen-srs/SKILL.md>) | Phạm vi, Use Case, quy tắc nghiệp vụ và các quyết định đã chốt. Có thể xuất Word hoặc Markdown. |
| **Sinh test case UAT** | [ba-uat](<02. Validation & UAT/ba-uat/SKILL.md>) | Phiên bản đặc tả và phạm vi nghiệm thu. Giao việc này riêng khi cần bộ ca hoặc workbook Excel. |
| **So màn hình UAT với Figma** | [ba-ui-validation](<02. Validation & UAT/ba-ui-validation/SKILL.md>) | Link đến đúng frame và ảnh hoặc URL bản UAT ở cùng vai trò, trạng thái. [Kết nối Figma MCP](<02. Validation & UAT/ba-ui-validation/references/figma-mcp.md>) |
| **Làm slide HDSD** từng bước | [mobile-app-slides-generator](<04. Training & User Guides/mobile-app-slides-generator/SKILL.md>) | Ảnh hoặc video quay màn hình app. Nếu mới có danh sách Use Case, lập kịch bản trước bằng [usecase-planner](<01. Requirements & Analysis/usecase-planner/SKILL.md>). |

Mở cả repo trong công cụ AI, chọn skill rồi giao việc kèm tài liệu đầu vào. Ví dụ khi đã có SRS:

> Dùng `ba-uat` viết test case cho UC-ORD-001 theo bản SRS đính kèm. Tách ba trường hợp tổng tiền dưới, bằng và trên hạn mức. Xuất Excel để đội nghiệp vụ ghi kết quả.

## Ví dụ duyệt đơn bán hàng

<a href="04.%20Training%20%26%20User%20Guides/mobile-app-slides-generator/examples/sample_mobile_app_guide.pptx"><img align="right" width="122" src="04.%20Training%20%26%20User%20Guides/mobile-app-slides-generator/examples/order.png" alt="Màn hình đơn DH-001 hiển thị trạng thái Chờ duyệt"></a>

Ví dụ giả lập dùng chung một quy tắc. Đơn có tổng sau VAT **bằng 50.000.000 đồng** chuyển sang **Đã tiếp nhận**. Đơn **trên 50.000.000 đồng** chuyển sang **Chờ duyệt**.

- **Trong SRS**, BA ghi ngưỡng, cách so sánh và nguồn của quyết định. [Xem dữ liệu SRS](<01. Requirements & Analysis/gen-srs/examples/order-approval.json>)
- **Trong UAT**, người thử gửi đơn ở hai phía của ngưỡng và tại đúng ngưỡng, rồi đối chiếu trạng thái. [Xem bộ ca UAT](<02. Validation & UAT/ba-uat/examples/order-approval.json>)
- **Trong HDSD**, nhân viên thấy vị trí nhập tổng tiền và trạng thái cần đọc sau khi gửi. [Mở bộ PowerPoint mẫu · 6 slide](<04. Training & User Guides/mobile-app-slides-generator/examples/sample_mobile_app_guide.pptx>)

<br clear="right">

<details>
<summary><strong>Chạy ví dụ để tạo tệp Word, Excel và PowerPoint</strong></summary>

Chạy từ thư mục gốc của repo. Ba tệp kết quả nằm trong `output/`.

```powershell
python -m pip install -r requirements.txt
python "01. Requirements & Analysis/gen-srs/scripts/render_srs.py" "01. Requirements & Analysis/gen-srs/examples/order-approval.json" output/order-approval-srs.docx
python "02. Validation & UAT/ba-uat/scripts/uat.py" xlsx "02. Validation & UAT/ba-uat/examples/order-approval.json" output/order-approval-uat.xlsx
python "04. Training & User Guides/mobile-app-slides-generator/scripts/generate_app_slides.py" --demo --output output/order-approval-guide.pptx
```

Để dựng video hoặc tạo bài giảng có bài tập, xem [hướng dẫn đào tạo](<01. Requirements & Analysis/usecase-planner/references/training-guide.md>).

</details>

## Danh mục skill và agent

| Thư mục | Công việc | Skill |
|---|---|---|
| [01. Requirements & Analysis](<01. Requirements & Analysis/>) | Phân tích Epic, lập kịch bản từ Use Case và viết SRS. | [ba-epic-studio](<01. Requirements & Analysis/ba-epic-studio/SKILL.md>) · [usecase-planner](<01. Requirements & Analysis/usecase-planner/SKILL.md>) · [gen-srs](<01. Requirements & Analysis/gen-srs/SKILL.md>) |
| [02. Validation & UAT](<02. Validation & UAT/>) | Soạn ca UAT, đối chiếu giao diện và kiểm tra sơ đồ PlantUML. | [ba-uat](<02. Validation & UAT/ba-uat/SKILL.md>) · [ba-ui-validation](<02. Validation & UAT/ba-ui-validation/SKILL.md>) · [plantuml-validator](<02. Validation & UAT/plantuml-validator/SKILL.md>) |
| [03. Documentation](<03. Documentation/>) | Đồng soạn tài liệu và xử lý tệp Office, PDF. | [doc-coauthoring](<03. Documentation/doc-coauthoring/SKILL.md>) · [docx](<03. Documentation/docx/SKILL.md>) · [xlsx](<03. Documentation/xlsx/SKILL.md>) · [pptx](<03. Documentation/pptx/SKILL.md>) · [pdf](<03. Documentation/pdf/SKILL.md>) |
| [04. Training & User Guides](<04. Training & User Guides/>) | Làm bài giảng, slide hướng dẫn và video thao tác. | [training-slides](<04. Training & User Guides/training-slides/SKILL.md>) · [mobile-app-slides-generator](<04. Training & User Guides/mobile-app-slides-generator/SKILL.md>) · [mobile-tutorial-video](<04. Training & User Guides/mobile-tutorial-video/SKILL.md>) · [web-tutorial-video](<04. Training & User Guides/web-tutorial-video/SKILL.md>) |
| [05. Utilities](<05. Utilities/>) | Quan sát ứng dụng web và thu thập bằng chứng. | [agent-browser](<05. Utilities/agent-browser/SKILL.md>) |

<details>
<summary><strong>7 agent và phần việc phụ trách</strong></summary>

| Nhóm | Agent | Việc được giao |
|---|---|---|
| [Specifications](agents/specifications/) | [ba-orchestrator-agent](agents/specifications/ba-orchestrator-agent.md) | Chọn đầu ra, phân công và tổng hợp các quyết định còn mở. |
| [Specifications](agents/specifications/) | [ba-uc-writer-agent](agents/specifications/ba-uc-writer-agent.md) | Viết Use Case, luồng chính và ngoại lệ. |
| [Specifications](agents/specifications/) | [ba-screen-msg-writer-agent](agents/specifications/ba-screen-msg-writer-agent.md) | Đặc tả màn hình và thông báo cho từng giao dịch. |
| [Specifications](agents/specifications/) | [ba-quality-reviewer-agent](agents/specifications/ba-quality-reviewer-agent.md) | Rà mâu thuẫn và truy vết giữa các tài liệu. |
| [UAT](agents/uat/) | [ba-uat-writer-agent](agents/uat/ba-uat-writer-agent.md) | Viết ca nghiệm thu từ phiên bản đặc tả được giao. |
| [UAT](agents/uat/) | [ba-field-reviewer-agent](agents/uat/ba-field-reviewer-agent.md) | Rà trường bắt buộc, giá trị biên và điều kiện phụ thuộc. |
| [UAT](agents/uat/) | [ba-ui-reviewer-agent](agents/uat/ba-ui-reviewer-agent.md) | Đối chiếu giao diện theo từng trạng thái và ghi bằng chứng. |

</details>

## Bảo trì repo

- **Skill** nằm trong [5 nhóm ở gốc repo](#danh-mục-skill-và-agent). Sửa `SKILL.md` trong thư mục của từng skill. Script, ví dụ và tài liệu tham chiếu đi kèm nằm cùng thư mục đó.
- **Agent** nằm trong [agents/specifications/](agents/specifications/) và [agents/uat/](agents/uat/).
- **Tệp dành cho công cụ AI** trong [.agents/skills/](.agents/skills/) và [.claude/agents/](.claude/agents/) được tạo tự động. Khi thêm, di chuyển, đổi tên hoặc đổi mô tả skill hay agent, chạy các lệnh sau từ gốc repo để cập nhật và kiểm tra các liên kết.

```powershell
python tools/sync_registry.py
python tools/sync_registry.py --check
python -m unittest discover -s tests
```

Git bỏ qua `ba/`, `uat/` và `output/` ở gốc repo để lưu tài liệu làm việc của từng dự án. Quyền phân phối, thông báo tác giả và giấy phép theo từng thành phần được ghi trong [THIRD_PARTY.md](THIRD_PARTY.md).
