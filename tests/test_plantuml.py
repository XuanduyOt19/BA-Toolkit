import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "02. Validation & UAT/plantuml-validator/scripts/puml_validator_master.py"
ACTIVITY = ROOT / "01. Requirements & Analysis/ba-epic-studio/shared/templates/activity-diagram.j2"


class EpicValidationTests(unittest.TestCase):
    def run_epic(self, folder):
        return subprocess.run(
            [sys.executable, "-B", str(VALIDATOR), "--epic", "--report", "review.json"],
            cwd=folder, capture_output=True, text=True, encoding="utf-8",
            env=dict(os.environ, PYTHONUTF8="1"),
        )

    def test_nested_diagram_controls_exit_status_and_report(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "overview.puml").write_text("@startuml\nactor BA\n@enduml\n", encoding="utf-8")
            nested = folder / "6.usecases" / "UC-ORD-001_DuyetDon" / "AD_DuyetDon.puml"
            nested.parent.mkdir(parents=True)
            nested.write_text("@startuml\nstart\nif (OK?) then (Có)\n:Tiếp tục;\nstop\n@enduml\n", encoding="utf-8")
            result = self.run_epic(folder)
            report = json.loads((folder / "review.json").read_text(encoding="utf-8"))["validation_report"]
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(report["summary"]["files_validated"], 2)
            self.assertEqual(report["summary"]["files_invalid"], 1)
            self.assertEqual([Path(r["file"]).name for r in report["files"] if not r["valid"]], [nested.name])
            nested.write_text(ACTIVITY.read_text(encoding="utf-8"), encoding="utf-8")
            fixed = self.run_epic(folder)
            self.assertEqual(fixed.returncode, 0, fixed.stdout + fixed.stderr)

    def test_empty_epic_is_not_reported_as_valid(self):
        with TemporaryDirectory() as folder:
            result = self.run_epic(folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("No matching", result.stderr)

    def test_requested_renderer_must_be_available(self):
        with TemporaryDirectory() as temp:
            path = Path(temp, "diagram.puml")
            path.write_text("@startuml\nactor BA\n@enduml\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", str(VALIDATOR), str(path), "--plantuml-jar", str(Path(temp, "missing.jar"))],
                capture_output=True, text=True, encoding="utf-8", cwd=temp,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("JAR not found", result.stdout)
