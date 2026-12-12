"""Offline checks for the BA transfer diagrams and native Draw.io conversion."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

GROUP = Path(__file__).resolve().parents[1] / "06. Diagrams"
PUML = GROUP / "puml-drafter/examples"
CONVERTER = GROUP / "puml-to-drawio/scripts/convert.py"
STYLE = GROUP / "diagram-style-learner/examples/style-guide.md"


class DiagramTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.target = self.folder / "chuyển tiền.drawio"

    def run_converter(self, source, style=STYLE, ok=True):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", CONVERTER, source, self.target, "--style", style],
            encoding="utf-8", capture_output=True,
        )
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        if not ok:
            return
        cells = ET.parse(self.target).findall(".//mxCell")
        by_id = {c.get("id"): c for c in cells}
        self.assertEqual(len(cells), len(by_id))
        for cell in cells:
            if cell.get("edge"):
                for end in ("source", "target"):
                    self.assertEqual(by_id[cell.get(end)].get("vertex"), "1")
        return cells

    def test_tables_columns_and_both_account_roles(self):
        cells = self.run_converter(PUML / "transfer-class.puml")
        # Only load the repository's fictional test fixture. Never execute a client's DDL.
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript((PUML / "transfer.sql").read_text(encoding="utf-8"))
        tables = {c.get("value"): c.get("id") for c in cells if "swimlane;" in c.get("style", "")}
        self.assertEqual(set(tables), {"customers", "accounts", "transfer_requests"})
        for table, parent in tables.items():
            expected = [r[0] for r in db.execute("SELECT name FROM pragma_table_info(?)", (table,))]
            fields = [c.get("value") for c in cells if c.get("parent") == parent]
            self.assertEqual(fields, expected)
        edges = [c for c in cells if c.get("edge")]
        self.assertEqual(len(edges), 3)
        account_links = [e for e in edges if e.get("source") == tables["accounts"]
                         and e.get("target") == tables["transfer_requests"]]
        self.assertEqual({e.get("value") for e in account_links}, {"tài khoản nguồn", "tài khoản đích"})
        self.assertEqual(len({e.get("style") for e in account_links}), 2)
        for edge in edges:
            labels = [c.get("value") for c in cells if c.get("parent") == edge.get("id")]
            self.assertEqual(labels, ["1", "0..*"])

    def test_sequence_messages_guards_and_reply(self):
        cells = self.run_converter(PUML / "transfer-sequence.puml")
        edges = [c for c in cells if c.get("edge")]
        self.assertEqual(len(edges), 8)
        self.assertEqual(len({c.get("source") for c in edges}), 8)
        self.assertIn("endArrow=block", edges[0].get("style"))
        self.assertIn("endArrow=open", edges[4].get("style"))
        self.assertIn("dashed=0", edges[4].get("style"))
        self.assertIn("dashed=1", edges[-1].get("style"))
        labels = {c.get("value") for c in cells}
        self.assertTrue({"[số dư khả dụng ≥ số tiền]", "[số dư khả dụng < số tiền]"} <= labels)

    def test_swimlane_has_two_exclusive_paths_and_one_merge(self):
        cells = self.run_converter(PUML / "transfer-swimlane.puml")
        diamonds = [c.get("id") for c in cells if "rhombus;" in c.get("style", "")]
        self.assertEqual(len(diamonds), 2)
        self.assertEqual(sum(c.get("source") == diamonds[0] for c in cells), 2)
        self.assertEqual(sum(c.get("target") == diamonds[1] for c in cells), 2)
        self.assertEqual(sum(c.get("source") == diamonds[1] for c in cells), 1)

    def test_style_is_applied_and_existing_output_is_preserved(self):
        guide = self.folder / "style.md"
        fence = "```"
        guide.write_text(fence+"json\n"+json.dumps({"header": "#FAE008"})+"\n"+fence, encoding="utf-8")
        cells = self.run_converter(PUML / "transfer-class.puml", guide)
        self.assertTrue(any("fillColor=#FAE008;" in c.get("style", "") for c in cells))
        original = self.target.read_bytes()
        self.run_converter(PUML / "transfer-swimlane.puml", ok=False)
        self.assertEqual(original, self.target.read_bytes())

    def test_not_silently_dropping_unsupported_fragments_or_unresolved_relations(self):
        p = self.folder / "bad.puml"
        for body in ("participant A\nA -> B : Chuyển", "participant A\nA -> A : Đọc\nref over A : UC-02",
                     "class A {\n id\n}\nA -- B", "|KH|\nstart\n|CT|\nfork\n:Phát sự kiện;\nstop"):
            with self.subTest(body=body):
                p.write_text("@startuml\n"+body+"\n@enduml", encoding="utf-8")
                self.run_converter(p, ok=False)
                self.assertFalse(self.target.exists())
