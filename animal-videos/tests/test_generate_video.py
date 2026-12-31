import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import generate_video


class GenerateVideoTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)

    def tearDown(self):
        self.tempdir.cleanup()

    def write_script(self, **overrides):
        data = {
            "title": "Test animal",
            "text": "Premier fait. Deuxième fait !",
            "duration": 10,
        }
        data.update(overrides)
        path = self.root / "script.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_load_script(self):
        path = self.write_script()
        data = generate_video.load_script(path)
        self.assertEqual(data["title"], "Test animal")

    def test_load_script_rejects_invalid_duration(self):
        path = self.write_script(duration=0)
        with self.assertRaises(ValueError):
            generate_video.load_script(path)

    def test_build_subtitle_entries(self):
        entries = generate_video.build_subtitle_entries("Premier fait. Deuxième fait !", 10)
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0][2], "Premier fait.")
        self.assertEqual(entries[1][2], "Deuxième fait !")
        self.assertEqual(entries[-1][1], 10)

    def test_chunk_entries(self):
        entries = generate_video.chunk_entries(
            [(0, 10, "Une phrase beaucoup trop longue pour tenir sur une seule ligne à l’écran.")],
            20,
        )
        self.assertGreater(len(entries), 1)
        self.assertTrue(all(len(text) <= 20 for _, _, text in entries))
        self.assertEqual(entries[-1][1], 10)

    def test_build_subtitle_entries_rejects_too_short_duration(self):
        with self.assertRaises(ValueError):
            generate_video.build_subtitle_entries("Un. Deux. Trois.", 2)

    def test_render_builds_ffmpeg_command(self):
        script = self.write_script()
        font = self.root / "font.ttf"
        font.write_bytes(b"font")
        output = self.root / "output.mp4"
        with patch("generate_video.find_font", return_value=font), patch("generate_video.subprocess.run") as run:
            generate_video.render(script, output)
        command = run.call_args.args[0]
        filters = command[command.index("-vf") + 1]
        self.assertIn("libx264", command)
        self.assertIn("drawtext=fontfile=font.ttf:textfile=title.txt", filters)
        self.assertIn("enable='between(t,", filters)
        self.assertNotIn("subtitles=", filters)
        self.assertTrue(run.call_args.kwargs["check"])

    def test_whisper_requires_audio(self):
        script = self.write_script()
        with self.assertRaises(ValueError):
            generate_video.render(script, self.root / "output.mp4", whisper_model="tiny")


if __name__ == "__main__":
    unittest.main()
