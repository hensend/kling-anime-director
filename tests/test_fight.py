import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import director
from check import check
from fight import inspect_plan


class Fight(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "examples/duel.txt").read_text(encoding="utf8")
        self.scene = director.read(ROOT / "examples/duel.json")

    def test_fast_and_classic(self):
        info, notes = inspect_plan(self.text, self.scene, 4)
        self.assertIn("7 takes", info)
        self.assertFalse(any("held 3" in n for n in notes))
        self.assertTrue(any("four-take" in f for f in check(self.text, 4)[0]))

    def test_missing_contact(self):
        self.scene["exchanges"][0][1] = 2.5
        with self.assertRaisesRegex(ValueError, "ordered"):
            inspect_plan(self.text, self.scene, 4)

    def test_cut(self):
        with self.assertRaisesRegex(ValueError, "cuts"):
            inspect_plan(self.text.replace("at 2.0,", "at 2.5,"), self.scene, 4)

    def test_panel(self):
        with self.assertRaisesRegex(ValueError, "panel"):
            inspect_plan(self.text, self.scene, 3)

    def test_cause(self):
        del self.scene["causes"]["damage"]
        with self.assertRaisesRegex(ValueError, "changed field"):
            inspect_plan(self.text, self.scene, 4)

    def test_motion(self):
        previous = {"part": 1, "exit": self.scene["entry"].copy()}
        self.scene["part"] = 2
        inspect_plan(self.text, self.scene, 4, previous)
        previous["exit"]["motion"] = "sliding left"
        with self.assertRaisesRegex(ValueError, "motion"):
            inspect_plan(self.text, self.scene, 4, previous)

    def test_distant_wall(self):
        self.scene["staging"][0].update(gap=20, closing=1)
        with self.assertRaisesRegex(ValueError, "impossible reach"):
            inspect_plan(self.text, self.scene, 4)

    def test_slow_or_late(self):
        for key in ("travel", "reaction_delay", "accent_delay", "hit_sound_delay"):
            scene = director.read(ROOT / "examples/duel.json")
            scene["staging"][0][key] = .5
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                inspect_plan(self.text, scene, 4)

    def test_missing_physical_response(self):
        with self.assertRaisesRegex(ValueError, "reaction"):
            inspect_plan(self.text.replace("forearm jolts back", "arm glows"), self.scene, 4)

    def test_no_teleport(self):
        with self.assertRaisesRegex(ValueError, "approach"):
            inspect_plan(self.text.replace("closes to arm", "appears at arm"), self.scene, 4)
