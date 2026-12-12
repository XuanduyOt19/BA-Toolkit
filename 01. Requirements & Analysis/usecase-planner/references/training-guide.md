# Hướng dẫn sử dụng và đào tạo

Năm skill dùng chung một kịch bản thao tác. Người viết ghi mã UC, tác nhân, mục tiêu, từng hành động và phản hồi nhìn thấy trên màn hình. Một kịch bản có thể xuất thành nhiều tài liệu.

| Cần bàn giao | Skill | Đầu vào |
|---|---|---|
| Kịch bản theo UC và tệp cấu hình cho bốn đầu ra dưới đây | [usecase-planner](../SKILL.md) | Excel UC, đặc tả hoặc danh sách thao tác đã chốt |
| Slide HDSD từng màn hình | [mobile-app-slides-generator](<../../../04. Training & User Guides/mobile-app-slides-generator/SKILL.md>) | `app_manifest.json`, ảnh hoặc video màn hình app |
| Bài giảng và bài tập cho học viên | [training-slides](<../../../04. Training & User Guides/training-slides/SKILL.md>) | `lecture_manifest.json`, dàn ý hoặc video bài giảng |
| Video hướng dẫn từ bản quay app | [mobile-tutorial-video](<../../../04. Training & User Guides/mobile-tutorial-video/SKILL.md>) | `video_manifest.json` và bản quay được phép sử dụng |
| Video hướng dẫn thao tác web | [web-tutorial-video](<../../../04. Training & User Guides/web-tutorial-video/SKILL.md>) | `storyboard.json` chứa địa chỉ web, selector và lời dẫn |

## Từ đặc tả đến tài liệu

Trong [kịch bản duyệt đơn](../examples/sample_scenario_plan.json), `UC-ORD-001` dùng cùng quy tắc và tiêu chí chấp nhận với [SRS](../../gen-srs/examples/order-approval.json). Ghi hình sau khi đối chiếu tên nút và trạng thái trên đúng phiên bản ứng dụng.

Chạy các lệnh từ thư mục gốc repo. Lệnh đầu tạo kịch bản Markdown và bốn tệp cấu hình trong `output/kich-ban`. Hai lệnh sau xuất slide PowerPoint cho người dùng và cho giảng viên.

```powershell
python "01. Requirements & Analysis/usecase-planner/scripts/export_scenario_outputs.py" --plan "01. Requirements & Analysis/usecase-planner/examples/sample_scenario_plan.json" --target-skill all --output-dir output/kich-ban
python "04. Training & User Guides/mobile-app-slides-generator/scripts/generate_app_slides.py" --config output/kich-ban/app_manifest.json --output output/HDSD.pptx
python "04. Training & User Guides/training-slides/scripts/build_training_deck.py" --config output/kich-ban/lecture_manifest.json --output output/Bai-giang.pptx
```

Đặt ảnh được BA duyệt cạnh tệp cấu hình và điền `mockup_path` để đưa ảnh vào slide thao tác. Có thể mở [slide mẫu đã kèm ảnh](<../../../04. Training & User Guides/mobile-app-slides-generator/examples/sample_mobile_app_guide.pptx>) hoặc chạy chế độ `--demo` trong từng skill.

## Dựng video

Cài thư viện Python cho ảnh và video. Skill quay web cần thêm Node.js 20 trở lên, gói Playwright và Chromium. Giọng đọc mặc định dùng dịch vụ edge-tts.

```powershell
python -m pip install -r requirements-media.txt
npm ci
npx playwright install chromium
```

Để chạy video web mẫu, mở một cửa sổ lệnh tại gốc repo rồi chạy máy chủ cục bộ.

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory "04. Training & User Guides/web-tutorial-video/examples"
```

Trong cửa sổ thứ hai, chạy lệnh dưới đây. Với video mobile, dùng bản quay màn hình làm đầu vào theo hướng dẫn của skill tương ứng.

```powershell
python "04. Training & User Guides/web-tutorial-video/scripts/run_pipeline.py" --storyboard "04. Training & User Guides/web-tutorial-video/examples/sample_storyboard.json" --mode render --output output/HDSD-web.mp4
```
