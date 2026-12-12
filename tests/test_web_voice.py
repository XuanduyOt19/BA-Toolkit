import asyncio
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "04. Training & User Guides/web-tutorial-video/scripts/prepare_audio.py"


class VoiceCacheTests(unittest.TestCase):
    def test_storyboard_edits_select_the_matching_audio(self):
        def communicate(text, voice, rate):
            async def save(filename):
                Path(filename).write_bytes((f"{text}|{voice}|{rate}\n" * 160).encode())
            return SimpleNamespace(save=save)

        service = Mock(side_effect=communicate)
        spec = importlib.util.spec_from_file_location("web_voice", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, edge_tts=SimpleNamespace(Communicate=service)):
            spec.loader.exec_module(module)
        with TemporaryDirectory() as temp, patch.object(module, "measure_duration_ms", return_value=1300):
            folder = Path(temp)
            config = folder / "story.json"
            def prepare(text, voice, rate, force=False):
                config.write_text(json.dumps({"steps": [{"id": "step_01", "tts_text": text}]}), encoding="utf-8")
                manifest = asyncio.run(module.prepare_audio(config, folder, voice, rate, force))
                item = json.loads(manifest.read_text(encoding="utf-8"))["steps"][0]
                path = Path(item["audio_file"])
                self.assertEqual(path.read_bytes(), (folder / "audio/step_01.mp3").read_bytes())
                return path

            first = prepare("Gửi đơn", "voice1", "+0%")
            self.assertEqual(prepare("Gửi   đơn", "voice1", "+0%"), first)
            self.assertEqual(service.call_count, 1)
            second = prepare("Duyệt đơn", "voice1", "+0%")
            third = prepare("Duyệt đơn", "voice2", "+0%")
            fourth = prepare("Duyệt đơn", "voice2", "+10%")
            self.assertEqual(len({first, second, third, fourth}), 4)
            self.assertEqual(service.call_count, 4)
            self.assertEqual(prepare("Duyệt đơn", "voice2", "+10%", force=True), fourth)
            self.assertEqual(service.call_count, 5)
            self.assertIn("Gửi đơn", first.read_text(encoding="utf-8"))
