import json
from io import BytesIO
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from docx import Document
from openpyxl import load_workbook
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "02. Validation & UAT/ba-uat/scripts/uat.py"
SAMPLE = ROOT / "02. Validation & UAT/ba-uat/examples/order-approval.json"


class UATHandoffTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.base = self.folder / "cases.json"
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data["cases"][0]["data"] = "=50+1"
        self.base.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.xlsx = self.folder / "cases.xlsx"
        self.output = self.folder / "result.json"
        self.run_cli("xlsx", self.base, self.xlsx)

    def run_cli(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, "-B", str(CLI), *map(str, args)], cwd=self.folder,
            capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"),
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result

    def edit_case(self, filename, row, status, evidence):
        book = load_workbook(filename)
        sheet = book["Ca UAT"]
        for col, value in enumerate((status, "Quan sát", evidence, "BA", "2026-11-20", "B1"), 10):
            sheet.cell(row, col, value)
        book.save(filename)
        book.close()

    def test_stale_disjoint_and_conflicting_results(self):
        second = self.folder / "second.xlsx"
        second.write_bytes(self.xlsx.read_bytes())
        self.edit_case(self.xlsx, 2, "PASS", "A")
        self.run_cli("import-results", self.base, self.xlsx, self.output)
        self.edit_case(second, 3, "FAIL", "B")
        self.run_cli("import-results", self.base, second, self.output)
        data = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual([(c["status"], c["evidence"]) for c in data["cases"][:2]], [("PASS", "A"), ("FAIL", "B")])
        good = self.output.read_bytes()
        self.run_cli("import-results", self.base, second, self.output)
        self.assertEqual(self.output.read_bytes(), good)
        self.edit_case(second, 2, "FAIL", "C")
        error = self.run_cli("import-results", self.base, second, self.output, ok=False)
        self.assertIn(data["cases"][0]["id"], error.stderr)
        self.assertEqual(self.output.read_bytes(), good)
        self.run_cli("xlsx", self.output, second)
        self.edit_case(second, 2, "FAIL", "C")
        self.run_cli("import-results", self.base, second, self.output)
        self.assertEqual(json.loads(self.output.read_text(encoding="utf-8"))["cases"][0]["evidence"], "C")

    def test_legacy_blank_does_not_reset_current_result(self):
        legacy = self.folder / "old.xlsx"
        book = load_workbook(self.xlsx)
        del book["_result_baseline"]
        book.save(legacy)
        book.close()
        self.edit_case(self.xlsx, 2, "PASS", "X")
        self.run_cli("import-results", self.base, self.xlsx, self.output)
        output2 = self.folder / "merged.json"
        self.run_cli("import-results", self.output, legacy, output2)
        data = json.loads(output2.read_text(encoding="utf-8"))
        self.assertEqual((data["cases"][0]["status"], data["cases"][0]["evidence"]), ("PASS", "X"))
        self.edit_case(legacy, 2, "FAIL", "Y")
        self.assertIn(data["cases"][0]["id"], self.run_cli("import-results", self.output, legacy, output2, ok=False).stderr)

    def test_sorted_workbook_to_minutes_and_editable_chart(self):
        book = load_workbook(self.xlsx)
        sheet = book["Ca UAT"]
        self.assertEqual(sheet["F2"].data_type, "s")
        self.assertEqual(sheet["F2"].value, "=50+1")
        self.assertEqual(len(sheet.data_validations.dataValidation), 1)
        self.assertIn("COUNTIF", book["Tổng quan"]["B3"].value)
        # Put the first case last, as an Excel sort would.
        last_row = [cell.value for cell in sheet[2]]
        sheet.delete_rows(2)
        sheet.append(last_row)
        sheet.cell(sheet.max_row, 6).data_type = "s"
        for col, value in enumerate(("PASS", "Đã tiếp nhận", "BB-01 mục 3", "BA mẫu", "2026-11-20", "UAT-4"), 10):
            sheet.cell(sheet.max_row, col, value)
        book.save(self.xlsx)
        book.close()
        self.run_cli("import-results", self.base, self.xlsx, self.output)
        result = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual([c["status"] for c in result["cases"]], ["PASS"] + ["NOT_RUN"] * 4)
        self.run_cli("docx", self.output, self.folder / "report.docx")
        doc = Document(self.folder / "report.docx")
        self.assertIn("BB-01 mục 3", "\n".join(p.text for p in doc.paragraphs))
        self.assertEqual([c.text for c in doc.tables[0].rows[1].cells], ["4", "1", "0", "0"])
        self.run_cli("pptx", self.output, self.folder / "report.pptx")
        deck = Presentation(self.folder / "report.pptx")
        chart = next(shape.chart for shape in deck.slides[0].shapes if shape.has_chart)
        self.assertEqual(tuple(chart.series[0].values), (4, 1, 0, 0))
        self.assertIn("UAT-ORD-001", deck.slides[0].notes_slide.notes_text_frame.text)

    def test_missing_evidence_does_not_replace_existing_result(self):
        book = load_workbook(self.xlsx)
        sheet = book["Ca UAT"]
        sheet["J2"], sheet["K2"] = "FAIL", "Sai trạng thái"
        book.save(self.xlsx)
        book.close()
        self.output.write_text("previous round", encoding="utf-8")
        self.run_cli("import-results", self.base, self.xlsx, self.output, ok=False)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "previous round")

    def test_refresh_chart_keeps_notes_and_updates_embedded_excel(self):
        base = self.folder / "base.pptx"
        out = self.folder / "new.pptx"
        self.run_cli("pptx", self.base, base)
        deck = Presentation(base)
        shape = next(s for s in deck.slides[0].shapes if s.has_chart)
        values = self.folder / "chart.json"
        values.write_text('{"categories":["Dot 1","Dot 2"],"series":[{"name":"So don","values":[8,13]}]}', encoding="utf-8")
        run = subprocess.run(
            [sys.executable, "-B", str(ROOT / "03. Documentation/ba-pptx/scripts/chart.py"), "update", str(base),
             "--slide", "1", "--shape-id", str(shape.shape_id), "--data", str(values), "--output", str(out)],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        new_deck = Presentation(out)
        chart = next(s.chart for s in new_deck.slides[0].shapes if s.has_chart)
        self.assertEqual(tuple(chart.series[0].values), (8, 13))
        embedded = load_workbook(BytesIO(chart.part.chart_workbook.xlsx_part.blob), read_only=True)
        self.assertEqual(list(embedded.active.values)[1:], [("Dot 1", 8), ("Dot 2", 13)])
        embedded.close()
        self.assertEqual(deck.slides[0].notes_slide.notes_text_frame.text, new_deck.slides[0].notes_slide.notes_text_frame.text)

    def test_changed_expectation_and_dangling_reference_are_rejected(self):
        book = load_workbook(self.xlsx)
        book["Ca UAT"]["H3"] = "Một kết quả khác"
        book.save(self.xlsx)
        book.close()
        self.run_cli("import-results", self.base, self.xlsx, self.output, ok=False)
        self.assertFalse(self.output.exists())
        data = json.loads(self.base.read_text(encoding="utf-8"))
        data["cases"][0]["refs"].append("BR-UNKNOWN")
        self.base.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("BR-UNKNOWN", self.run_cli("check", self.base, ok=False).stderr)
