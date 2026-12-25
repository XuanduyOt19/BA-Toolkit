import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from install import KIT, install  # noqa: E402
from sync_registry import TOOLS, entries, registered, sources  # noqa: E402

EXAMPLE = ROOT / "examples/chuyen-tien"


def broken_links(folder, files):
    broken = []
    for path in files:
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8-sig"), flags=re.S)
        for match in re.finditer(r'\]\((<[^>]+>|[^)\s]+)\)|(?:src|href)="([^"]+)"', text):
            link = (match[1] or match[2]).strip("<>")
            if re.match(r"https?:|mailto:|#", link):
                continue
            if not (path.parent / unquote(link.split("#")[0])).exists():
                broken.append(f"{path.relative_to(folder).as_posix()} -> {link}")
    return broken


def tracked_markdown():
    names = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "-co", "--exclude-standard", "*.md"],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout.splitlines()
    return [ROOT / name for name in names if (ROOT / name).is_file()]


class RegistryTests(unittest.TestCase):
    def test_entry_points_match_originals(self):
        expected = entries(ROOT, ROOT)
        self.assertEqual(registered(ROOT), set(expected))
        for path, content in expected.items():
            self.assertEqual(path.read_text(encoding="utf-8"), content, path)

    def test_readme_lists_every_skill_and_agent(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        found = list(sources(ROOT))
        for kind, name, *_ in found:
            self.assertIn(f"| [`{name}`](", readme)
        for kind in ("skill", "agent"):
            self.assertIn(f"badge/{kind}-{sum(row[0] == kind for row in found)}-", readme)

    def test_links_resolve(self):
        self.assertEqual(broken_links(ROOT, tracked_markdown()), [])

    def test_requirements_are_ascii(self):
        for path in ROOT.glob("requirements*.txt"):
            self.assertTrue(path.read_bytes().isascii(), path.name)

    def test_transfer_example_is_current(self):
        with tempfile.TemporaryDirectory() as folder:
            srs = Path(folder) / "srs.md"
            subprocess.run([sys.executable, "-B", str(ROOT / "01. Requirements & Analysis/gen-srs/scripts/render_srs.py"),
                            str(EXAMPLE / "srs.json"), str(srs)], check=True, capture_output=True)
            self.assertEqual(srs.read_text(encoding="utf-8"), (EXAMPLE / "SRS-chuyen-tien.md").read_text(encoding="utf-8"))
            subprocess.run([sys.executable, "-B", str(ROOT / "02. Validation & UAT/ba-uat/scripts/uat.py"), "import-results",
                            str(EXAMPLE / "uat.json"), str(EXAMPLE / "UAT-chuyen-tien.xlsx"), str(Path(folder) / "result.json")],
                           check=True, capture_output=True)


class InstallTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name).resolve() / "Dự án & thử"
        self.project.mkdir()

    def test_install_for_every_tool(self):
        count, kept = install(self.project, TOOLS)
        self.assertEqual((count, kept), (len(entries(ROOT, ROOT)), []))
        stubs = [path for path in registered(self.project) if path.suffix == ".md"]
        self.assertEqual(broken_links(self.project, [*stubs, *(self.project / KIT).rglob("*.md")]), [])
        for path in (self.project / ".codex/agents").glob("*.toml"):
            agent = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(agent["name"], path.stem)
            self.assertTrue((self.project / re.search(r"`(.+?)`", agent["developer_instructions"])[1]).is_file())
        self.assertIn("figma", tomllib.loads((self.project / ".codex/config.toml").read_text(encoding="utf-8"))["mcp_servers"])
        self.assertIn("figma", json.loads((self.project / ".agents/mcp_config.json").read_text(encoding="utf-8"))["mcpServers"])

    def test_single_tool_keeps_existing_config(self):
        (self.project / ".mcp.json").write_text("{}", encoding="utf-8")
        _, kept = install(self.project, ["claude"])
        self.assertEqual(kept, [".mcp.json"])
        self.assertEqual((self.project / ".mcp.json").read_text(encoding="utf-8"), "{}")
        self.assertFalse((self.project / ".codex").exists() or (self.project / ".agents").exists())

    def test_name_clash_writes_nothing(self):
        own = self.project / ".claude/skills/ba-uat/SKILL.md"
        own.parent.mkdir(parents=True)
        own.write_text("bản của dự án", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "trùng tên"):
            install(self.project, TOOLS)
        self.assertEqual(own.read_text(encoding="utf-8"), "bản của dự án")
        self.assertFalse((self.project / KIT).exists())

    def test_update_is_explicit(self):
        install(self.project, ["codex"])
        with self.assertRaisesRegex(ValueError, "--update"):
            install(self.project, ["codex"])
        install(self.project, ["codex"], update=True)

    def test_foreign_kit_folder_is_kept(self):
        (self.project / KIT).mkdir()
        with self.assertRaisesRegex(ValueError, "không do bộ cài"):
            install(self.project, TOOLS, update=True)


if __name__ == "__main__":
    unittest.main()
