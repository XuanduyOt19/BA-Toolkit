import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NumberObject, TextStringObject

PACKET = Path(__file__).resolve().parents[1] / "03. Documentation/ba-pdf/scripts/packet.py"


class PDFPacketTests(unittest.TestCase):
    def call(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, "-B", str(PACKET), *map(str, args)], capture_output=True,
            text=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"),
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result

    def test_page_selection_merge_and_text(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            source, subset, output = (root / name for name in ("source.pdf", "subset.pdf", "packet.pdf"))
            doc = PdfWriter()
            for width in (100, 200, 300):
                doc.add_blank_page(width, 100)
            doc.write(source)
            self.call("pages", source, "--pages", "3,1-2", "-o", subset)
            self.assertEqual([p.mediabox.width for p in PdfReader(subset).pages], [300, 100, 200])
            self.call("merge", source, subset, "-o", output)
            self.assertEqual(len(PdfReader(output).pages), 6)
            saved = subset.read_bytes()
            self.call("pages", source, "--pages", "4", "-o", subset, ok=False)
            self.assertEqual(subset.read_bytes(), saved)
            self.call("text", source, "-o", root / "text.txt")
            self.assertIn("Trang 3", (root / "text.txt").read_text(encoding="utf-8"))

    def test_form_fields_and_fill(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            doc = PdfWriter()
            page = doc.add_blank_page(200, 200)
            field = DictionaryObject({
                NameObject("/FT"): NameObject("/Tx"), NameObject("/Subtype"): NameObject("/Widget"),
                NameObject("/T"): TextStringObject("MaHoSo"), NameObject("/V"): TextStringObject(""),
                NameObject("/Rect"): ArrayObject(NumberObject(n) for n in (10, 10, 120, 30)),
            })
            ref = doc._add_object(field)
            page[NameObject("/Annots")] = ArrayObject([ref])
            form = DictionaryObject({NameObject("/Fields"): ArrayObject([ref])})
            doc.root_object[NameObject("/AcroForm")] = doc._add_object(form)
            source = root / "form.pdf"
            doc.write(source)
            self.assertEqual(json.loads(self.call("fields", source).stdout), ["MaHoSo"])
            mapping = root / "values.json"
            mapping.write_text('{"MaHoSo": "UAT-001"}', encoding="utf-8")
            target = root / "filled.pdf"
            self.call("fill", source, "--values", mapping, "-o", target)
            self.assertEqual(PdfReader(target).get_fields()["MaHoSo"]["/V"], "UAT-001")
