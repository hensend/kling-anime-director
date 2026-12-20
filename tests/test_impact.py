import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import director
import impact
from fight import inspect_plan


class Impact(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "examples/duel.txt").read_text(encoding="utf8")
        self.scene = director.read(ROOT / "examples/duel.json")
        self.item = self.scene["impacts"][0]

    def test_modes(self):
        for mode, count in (("eruption", 5), ("strike", 4), ("portraits", 4), ("expression", 4)):
            line = impact.burst(dict(self.item, mode=mode, owner="target", feature="grin"))
            self.assertIn(f"({count})", line)
            self.assertNotIn(f"({count+1})", line)
            self.assertIn(self.item["release"], line)

    def test_missing_drawing(self):
        with self.assertRaisesRegex(ValueError, "differs"):
            inspect_plan(self.text.replace("(4)", ""), self.scene, 4)

    def test_late(self):
        self.scene["staging"][2]["accent_delay"] = .04
        with self.assertRaisesRegex(ValueError, "accent_delay"):
            inspect_plan(self.text, self.scene, 4)

    def test_overrun(self):
        with self.assertRaisesRegex(ValueError, "overruns"):
            impact.validate(self.scene, [(14, 14.2, "short")])

    def test_legacy(self):
        del self.scene["impacts"]
        inspect_plan(self.text, self.scene, 4)

    def test_expression_identity(self):
        with self.assertRaisesRegex(ValueError, "owner"):
            impact.burst(dict(self.item, mode="expression"))
