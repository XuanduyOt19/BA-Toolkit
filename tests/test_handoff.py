import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from docx import Document
from openpyxl import Workbook
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
TRAINING = ROOT / "04. Training & User Guides"
PLANNER = ROOT / "01. Requirements & Analysis/usecase-planner"
SRS = ROOT / "01. Requirements & Analysis/gen-srs"
UAT = ROOT / "02. Validation & UAT/ba-uat"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def call(script, *args, success=True):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", str(script), *map(str, args)],
        env=dict(os.environ, PYTHONUTF8="1"),
        capture_output=True, text=True, encoding="utf-8", cwd=ROOT,
    )
    if (result.returncode == 0) != success:
        raise AssertionError(result.stdout + result.stderr)
    return result


class HandoffTests(unittest.TestCase):
    def test_excel_business_ids_and_first_row(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source = folder / "uc.xlsx"
            script = PLANNER / "scripts/parse_uc_excel.py"
            for header, rows in [
                (["Mã UC", "STT", "Chức năng", "Luồng"],
                 [["UC-ORD-001", 1, "Gửi đơn", "Gửi"], ["UC-ORD-002", 2, "Xem đơn", "Xem"]]),
                (["STT", "Tên UC", "Transaction", "Mã UC"],
                 [[1, "Gửi đơn", "Gửi", "UC-ORD-001"], [2, "Xem đơn", "Xem", "UC-ORD-002"]]),
            ]:
                wb = Workbook()
                wb.active.append(header)
                for row in rows:
                    wb.active.append(row)
                wb.save(source)
                call(script, "--input", source, "--output-dir", folder)
                parsed = read(folder / "uc_parsed.json")
                self.assertEqual([uc["stt"] for uc in parsed["groups"][0]["usecases"]], ["UC-ORD-001", "UC-ORD-002"])
            wb = Workbook()
            wb.active.append(["Tổng tiền", "Ngày"])
            wb.save(source)
            self.assertIn("Transaction/Luồng", call(script, "--input", source, "--output-dir", folder, success=False).stderr)

    def test_srs_self_link_and_coverage_in_either_direction(self):
        with TemporaryDirectory() as tmp:
            source, target = (Path(tmp) / f for f in ("srs.json", "doc.md"))
            spec = read(SRS / "examples/order-approval.json")
            fr = spec["requirements"][0]
            ac = next(i for i in spec["requirements"] if i["id"].startswith("AC-"))
            spec["requirements"] = [fr, ac]
            script = SRS / "scripts/render_srs.py"
            for fr_links, ac_links, missing in [([], [], True), ([ac["id"]], [], False), ([], [fr["id"]], False)]:
                fr["links"], ac["links"] = fr_links, ac_links
                source.write_text(json.dumps(spec), encoding="utf-8")
                result = call(script, source, target)
                self.assertEqual(fr["id"] in result.stderr, missing)
                self.assertEqual("Cần đối chiếu tiêu chí chấp nhận" in target.read_text(encoding="utf-8"), missing)
            previous = target.read_bytes()
            fr["links"] = [fr["id"]]
            source.write_text(json.dumps(spec), encoding="utf-8")
            self.assertIn(fr["id"], call(script, source, target, success=False).stderr)
            self.assertEqual(target.read_bytes(), previous)

    def test_all_training_outcomes_reach_the_deck(self):
        training = TRAINING / "training-slides"
        data = read(training / "examples/sample_lecture_manifest.json")
        titles = [f"Mục tiêu mẫu {i}" for i in range(1, 8)]
        prototype = data["outcomes"]["outcomes"][0]
        data["outcomes"]["outcomes"] = [dict(prototype, title=t) for t in titles]
        with TemporaryDirectory() as tmp:
            src, out = (Path(tmp) / f for f in ("deck.json", "deck.pptx"))
            src.write_text(json.dumps(data), encoding="utf-8")
            call(training / "scripts/build_training_deck.py", "--config", src, "--output", out)
            groups = []
            for slide in Presentation(out).slides:
                paragraphs = [p.text for shape in slide.shapes if shape.has_text_frame
                              for p in shape.text_frame.paragraphs]
                shown = [text for text in paragraphs if text in titles]
                if shown:
                    groups.append(shown)
            self.assertEqual(groups, [titles[:3], titles[3:6], titles[6:]])

    def test_srs_outputs_and_uat_references(self):
        source = SRS / "examples/order-approval.json"
        spec = read(source)
        ids = {item["id"] for item in spec["requirements"] + spec["references"]}
        for case in read(UAT / "examples/order-approval.json")["cases"]:
            self.assertTrue(set(case["refs"]) <= ids)
            self.assertEqual(case["status"], "NOT_RUN")
        with TemporaryDirectory() as tmp:
            word, markdown = (Path(tmp) / name for name in ("srs.docx", "srs.md"))
            for target in (word, markdown):
                call(SRS / "scripts/render_srs.py", source, target)
            word_text = "\n".join(p.text for p in Document(word).paragraphs)
            for text in (word_text, markdown.read_text(encoding="utf-8")):
                for token in ("BR-ORD-001", "AC-ORD-001-03", "QĐ-01", "Chờ xác nhận"):
                    self.assertIn(token, text)

    def test_invalid_srs_trace_preserves_existing_file(self):
        spec = read(SRS / "examples/order-approval.json")
        spec["requirements"][0]["links"].append("AC-UNKNOWN")
        with TemporaryDirectory() as tmp:
            source, target = (Path(tmp) / name for name in ("bad.json", "srs.md"))
            source.write_text(json.dumps(spec), encoding="utf-8")
            target.write_text("Existing draft", encoding="utf-8")
            result = call(SRS / "scripts/render_srs.py", source, target, success=False)
            self.assertIn("AC-UNKNOWN", result.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), "Existing draft")

    def test_planner_handoff_to_both_slide_generators(self):
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            book = Workbook()
            sheet = book.active
            sheet.append(["Mã UC", "Chức năng", "Tác nhân", "Transaction"])
            sheet.append(["A", "Bán hàng", None, None])
            sheet.append(["UC-ORD-001", "Gửi đơn", "Nhân viên", "Gửi đơn nháp"])
            sheet.append([None, None, None, "Xem trạng thái"])
            sheet.append([2, "Tra cứu", "Nhân viên", "Xem đơn"])
            book.save(work / "uc.xlsx")
            call(PLANNER / "scripts/parse_uc_excel.py", "--input", work / "uc.xlsx", "--output-dir", work)
            parsed = read(work / "uc_parsed.json")
            self.assertEqual((parsed["total_usecases"], parsed["total_transactions"]), (2, 3))
            code = parsed["groups"][0]["usecases"][0]["stt"]

            plan = read(PLANNER / "examples/sample_scenario_plan.json")
            scenario = plan["scenarios"][0]
            self.assertEqual(scenario["uc_refs"], [code])
            last_action = "Đối chiếu lần cuối"
            scenario["steps"].append(dict(scenario["steps"][-1], action=last_action))
            source = work / "plan.json"
            source.write_text(json.dumps(plan), encoding="utf-8")
            call(PLANNER / "scripts/export_scenario_outputs.py", "--plan", source, "--output-dir", work)
            script = (work / "KICH_BAN_THAO_TAC.md").read_text(encoding="utf-8")
            for key in [code, *scenario["requirement_refs"]]:
                self.assertIn(key, script)
            self.assertEqual(len(read(work / "storyboard.json")["steps"]), 5)
            self.assertEqual(len(read(work / "video_manifest.json")["parts"][0]["subs"]), 5)
            for slug, builder, config in [
                ("mobile-app-slides-generator", "generate_app_slides.py", "app_manifest.json"),
                ("training-slides", "build_training_deck.py", "lecture_manifest.json"),
            ]:
                output = work / (slug + ".pptx")
                call(TRAINING / slug / "scripts" / builder, "--config", work / config, "--output", output)
                doc = Presentation(output)
                texts = [shape.text for slide in doc.slides for shape in slide.shapes if shape.has_text_frame]
                self.assertIn(last_action, "\n".join(texts))

    def test_client_entries_match_canonical_files(self):
        call(ROOT / "tools/sync_registry.py", "--check")


if __name__ == "__main__":
    unittest.main()
