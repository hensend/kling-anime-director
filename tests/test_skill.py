import json
import sys
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "scripts"
sys.path.insert(0, str(TOOLS))
import director
from check import check


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        director.init(self.folder)
        self.scene = director.read(ROOT / "examples" / "scene.json")

    def tool(self, script, *args, fail=False):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", TOOLS / (script + ".py"), *args],
            cwd=self.folder,
            capture_output=True,
            encoding="utf8",
        )
        self.assertEqual(
            result.returncode == 0, not fail, result.stderr + result.stdout
        )
        return result.stdout

    def test_prompt(self):
        text = (ROOT / "examples" / "part.txt").read_text(encoding="utf8")
        self.assertFalse(check(text)[0])
        self.assertTrue(check(text.replace("20 seconds", "24 seconds"))[0])
        self.assertTrue(check(text.replace("at 10.0", "at 9.0"))[0])
        for broken in [
            text.replace("3.0-6.0", "4.0-6.0"),
            text.replace("PANEL 2", "PANEL 9"),
            text.replace("20.0 |", "48.0 |"),
            text.replace("いたんだ。", "え」「あ"),
        ]:
            self.assertTrue(check(broken)[0])

    def test_archive(self):
        path = self.folder / "scene.json"
        director.save(path, self.scene)
        self.tool("director", "check", ".", path)
        self.tool("director", "accept", ".", path, fail=True)
        self.scene["review"] = "synthetic test only"
        path.write_text(json.dumps(self.scene))
        self.tool("director", "accept", ".", path)
        self.tool("director", "accept", ".", path, fail=True)
        second = dict(self.scene, part=2)
        with self.assertRaises(ValueError):
            director.validate(second, self.scene)
        second.update(entry=self.scene["exit"], causes={})
        self.assertFalse(director.validate(second, self.scene))
        with self.assertRaises(ValueError):
            director.init(self.folder)

    def test_evidence(self):
        with self.assertRaises(ValueError):
            director.score(director.read(self.folder / "scores.json"))
        self.assertEqual(director.score(dict.fromkeys(director.WEIGHTS, 8)), 80)
        with self.assertRaises(ValueError):
            director.experiment(self.folder, {})
        self.scene["causes"] = {}
        with self.assertRaises(ValueError):
            director.validate(self.scene, {})

    def test_media(self):
        import imageio_ffmpeg
        from PIL import Image

        ff = imageio_ffmpeg.get_ffmpeg_exe()
        for path in ("film.mp4", "film.wav"):
            (self.folder / path).write_bytes(b"keep")
        (self.folder / "effects.py").write_text(
            "raise RuntimeError('unexpected execution')"
        )
        subprocess.run(
            [
                ff,
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=s=424x240:r=24:d=3.25",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=400:duration=3.25",
                "-vf",
                "drawbox=color=black:t=fill:enable='lt(n,6)'",
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                "01.mp4",
            ],
            cwd=self.folder,
            check=True,
        )
        (self.folder / "film.json").write_text(
            json.dumps(
                {
                    "parts": {
                        "1": {"first": 6, "end": 30},
                        "2": {"src": "01.mp4", "first": 6, "echo": False},
                    }
                }
            )
        )
        self.assertIn("first film frame 6 ", self.tool("opening", "01.mp4"))
        subprocess.run(
            [
                ff,
                "-v",
                "error",
                "-ss",
                "0.25",
                "-i",
                "01.mp4",
                "-frames:v",
                "1",
                "ref.png",
            ],
            cwd=self.folder,
            check=True,
        )
        self.assertIn("scale 1.00", self.tool("match", "ref.png", "01.mp4", "6"))
        self.assertIn(
            "plain join", self.tool("opening", "01.mp4", "ref.png", "compare.jpg")
        )
        config = director.read(self.folder / "film.json")
        config["parts"]["2"]["bend"] = {
            "last": "ref.png",
            "boxes": {"tile": [0, 0, 848, 480]},
        }
        (self.folder / "film.json").write_text(json.dumps(config))
        self.tool("bend", "2")
        self.tool("film", "cut.mp4", "2")
        self.tool("film", "cut.mp4", "2", fail=True)
        for path in ("film.mp4", "film.wav"):
            self.assertEqual((self.folder / path).read_bytes(), b"keep")
        self.assertEqual(director.read(self.folder / "starts.json")["2"], [24, 6])
        self.assertEqual(
            imageio_ffmpeg.count_frames_and_secs(str(self.folder / "cut.mp4"))[0], 96
        )
        self.tool("joins", "cut.mp4", "join.jpg", "24")
        self.tool("strip", "cut.mp4", "strip.jpg", "12", "32", "2")
        self.tool("sheet", "grid.png", "1920x1080", "last.png", "+", "last.png")
        self.tool("bigsheet", "big.png", *(["last.png"] * 5), "+", "grid.png")
        with Image.open(self.folder / "big.png") as im:
            self.assertEqual(im.size, (1920, 1080))
        (self.folder / "subs.json").write_text(
            json.dumps({"lines": [[2, 0.5, 1.5, "A", "Test"]]})
        )
        self.tool("subs", "cut.mp4", "captioned.mp4", "2")
        self.assertIn(
            "0:00:01.25", (self.folder / "subs.ass").read_text(encoding="utf-8-sig")
        )


if __name__ == "__main__":
    unittest.main()
