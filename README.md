# BA Toolkit

Bộ **16 skill và 7 agent** dành cho Business Analyst. Dùng để viết đặc tả yêu cầu phần mềm (SRS), chuẩn bị nghiệm thu người dùng (UAT) và làm tài liệu hướng dẫn sử dụng (HDSD) từ cùng một bộ yêu cầu nghiệp vụ.

[Chọn skill](#chọn-skill-theo-công-việc) · [Xem ví dụ duyệt đơn](#ví-dụ-duyệt-đơn-bán-hàng) · [Tra danh mục](#danh-mục-skill-và-agent) · [Bảo trì repo](#bảo-trì-repo)

## Chọn skill theo công việc

| Tôi cần… | Skill để bắt đầu | Đầu vào nên có |
|---|---|---|
| **Viết SRS** để trình duyệt | [gen-srs](.agents/skills/gen-srs/SKILL.md) | Phạm vi, Use Case, quy tắc nghiệp vụ và các quyết định đã chốt. Có thể xuất Word hoặc Markdown. |
| **Sinh test case UAT** | [ba-uat](.agents/skills/ba-uat/SKILL.md) | Phiên bản đặc tả và phạm vi nghiệm thu. Giao việc này riêng khi cần bộ ca hoặc workbook Excel. |
| **So màn hình UAT với Figma** | [ba-ui-validation](.agents/skills/ba-ui-validation/SKILL.md) | Link đến đúng frame và ảnh hoặc URL bản UAT ở cùng vai trò, trạng thái. [Kết nối Figma MCP](.agents/skills/ba-ui-validation/references/figma-mcp.md) |
| **Làm slide HDSD** từng bước | [mobile-app-slides-generator](.agents/skills/mobile-app-slides-generator/SKILL.md) | Ảnh hoặc video quay màn hình app. Nếu mới có danh sách Use Case, lập kịch bản trước bằng [usecase-planner](.agents/skills/usecase-planner/SKILL.md). |

Mở cả repo trong công cụ AI, chọn skill rồi giao việc kèm tài liệu đầu vào. Ví dụ khi đã có SRS:

> Dùng `ba-uat` viết test case cho UC-ORD-001 theo bản SRS đính kèm. Tách ba trường hợp tổng tiền dưới, bằng và trên hạn mức. Xuất Excel để đội nghiệp vụ ghi kết quả.

## Ví dụ duyệt đơn bán hàng

<a href=".agents/skills/mobile-app-slides-generator/examples/Demo_HDSD_Mobile_App.pptx"><img align="right" width="122" src=".agents/skills/mobile-app-slides-generator/examples/don-hang.png" alt="Màn hình đơn DH-001 hiển thị trạng thái Chờ duyệt"></a>

Ví dụ giả lập dùng chung một quy tắc. Đơn có tổng sau VAT **bằng 50.000.000 đồng** chuyển sang **Đã tiếp nhận**. Đơn **trên 50.000.000 đồng** chuyển sang **Chờ duyệt**.

- **Trong SRS**, BA ghi ngưỡng, cách so sánh và nguồn của quyết định. [Xem dữ liệu SRS](.agents/skills/gen-srs/examples/duyet-don.json)
- **Trong UAT**, người thử gửi đơn ở hai phía của ngưỡng và tại đúng ngưỡng, rồi đối chiếu trạng thái. [Xem bộ ca UAT](.agents/skills/ba-uat/examples/duyet-don.json)
- **Trong HDSD**, nhân viên thấy vị trí nhập tổng tiền và trạng thái cần đọc sau khi gửi. [Mở bộ PowerPoint mẫu · 6 slide](.agents/skills/mobile-app-slides-generator/examples/Demo_HDSD_Mobile_App.pptx)

<br clear="right">

<details>
<summary><strong>Chạy ví dụ để tạo tệp Word, Excel và PowerPoint</strong></summary>

Chạy từ thư mục gốc của repo. Ba tệp kết quả nằm trong `output/`.

```powershell
python -m pip install -r requirements.txt
python .agents/skills/gen-srs/scripts/render_srs.py .agents/skills/gen-srs/examples/duyet-don.json output/SRS-Duyet-don.docx
python .agents/skills/ba-uat/scripts/uat.py xlsx .agents/skills/ba-uat/examples/duyet-don.json output/UAT-Duyet-don.xlsx
python .agents/skills/mobile-app-slides-generator/scripts/generate_app_slides.py --demo --output output/HDSD-Duyet-don.pptx
```

Để dựng video hoặc tạo bài giảng có bài tập, xem [hướng dẫn đào tạo](.agents/skills/usecase-planner/references/huong-dan-dao-tao.md).

</details>

## Danh mục skill và agent

<details>
<summary><strong>16 skill theo nghiệp vụ</strong></summary>

| Nhóm | Skill |
|---|---|
| Đặc tả | [Phân tích Epic và Use Case](.agents/skills/ba-epic-studio/SKILL.md) · [Viết SRS](.agents/skills/gen-srs/SKILL.md) · [Đồng soạn tài liệu](.agents/skills/doc-coauthoring/SKILL.md) · [Kiểm tra PlantUML](.agents/skills/plantuml-validator/SKILL.md) |
| Nghiệm thu | [Soạn ca UAT](.agents/skills/ba-uat/SKILL.md) · [Đối chiếu UI](.agents/skills/ba-ui-validation/SKILL.md) · [Quan sát bản chạy](.agents/skills/agent-browser/SKILL.md) |
| Tài liệu Office và PDF | [Word](.agents/skills/docx/SKILL.md) · [Excel](.agents/skills/xlsx/SKILL.md) · [PowerPoint](.agents/skills/pptx/SKILL.md) · [PDF](.agents/skills/pdf/SKILL.md) |
| HDSD và đào tạo | [Lập kịch bản từ UC](.agents/skills/usecase-planner/SKILL.md) · [Slide HDSD trên app](.agents/skills/mobile-app-slides-generator/SKILL.md) · [Bài giảng](.agents/skills/training-slides/SKILL.md) · [Video mobile](.agents/skills/mobile-tutorial-video/SKILL.md) · [Video web](.agents/skills/web-tutorial-video/SKILL.md) |

</details>

<details>
<summary><strong>7 agent và phần việc phụ trách</strong></summary>

| Nhóm | Agent | Việc được giao |
|---|---|---|
| Đặc tả | [ba-orchestrator-agent](agents/dac-ta/ba-orchestrator-agent.md) | Chọn đầu ra, phân công và tổng hợp các quyết định còn mở. |
| Đặc tả | [ba-uc-writer-agent](agents/dac-ta/ba-uc-writer-agent.md) | Viết Use Case, luồng chính và ngoại lệ. |
| Đặc tả | [ba-screen-msg-writer-agent](agents/dac-ta/ba-screen-msg-writer-agent.md) | Đặc tả màn hình và thông báo cho từng giao dịch. |
| Đặc tả | [ba-quality-reviewer-agent](agents/dac-ta/ba-quality-reviewer-agent.md) | Rà mâu thuẫn và truy vết giữa các tài liệu. |
| UAT | [ba-uat-writer-agent](agents/uat/ba-uat-writer-agent.md) | Viết ca nghiệm thu từ phiên bản đặc tả được giao. |
| UAT | [ba-field-reviewer-agent](agents/uat/ba-field-reviewer-agent.md) | Rà trường bắt buộc, giá trị biên và điều kiện phụ thuộc. |
| UAT | [ba-ui-reviewer-agent](agents/uat/ba-ui-reviewer-agent.md) | Đối chiếu giao diện theo từng trạng thái và ghi bằng chứng. |

</details>

## Bảo trì repo

Sửa skill tại `.agents/skills/<tên-skill>/SKILL.md`. Script, ví dụ và tài liệu tham chiếu nằm cạnh hướng dẫn của từng skill. Sửa hồ sơ vai trò trong [agents/](agents/). Khi thay đổi agent, chạy lệnh đầu để cập nhật các tệp tương ứng trong [.claude/agents/](.claude/agents/).

```powershell
python tools/sync_registry.py
python tools/sync_registry.py --check
python -m unittest discover -s tests
```

Git bỏ qua `ba/`, `uat/` và `output/` ở gốc repo để lưu tài liệu làm việc của từng dự án. Quyền phân phối, thông báo tác giả và giấy phép theo từng thành phần được ghi trong [THIRD_PARTY.md](THIRD_PARTY.md).
