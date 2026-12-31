import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import generate_video


class ScriptsTests(unittest.TestCase):
    def test_all_scripts_are_valid(self):
        scripts_dir = Path(__file__).resolve().parents[1] / "scripts"
        paths = sorted(scripts_dir.glob("*.json"))
        self.assertEqual(len(paths), 14)
        ids = []
        for path in paths:
            with self.subTest(script=path.name):
                data = generate_video.load_script(path)
                self.assertIn("source", data)
                self.assertTrue(data["source"].startswith("http"))
                self.assertGreaterEqual(data["duration"], 20)
                self.assertLessEqual(data["duration"], 35)
                ids.append(data["id"])
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
