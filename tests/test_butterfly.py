"""Regression checks against the archived trial reports, including missing grades."""

import csv
import tempfile
import unittest
from pathlib import Path

from analysis import butterfly


class ButterflyTests(unittest.TestCase):
    def test_preservation_requires_a_clear_source(self):
        source = dict(band_a="0", band_b="1", blue_a="1", blue_b="2")
        edit = dict(arm="f15574", band_a="2", band_b="2", blue_a="2", blue_b="2")
        result = butterfly.transitions(source, edit)
        self.assertEqual(result["cooccurrence"], 1)
        self.assertEqual(result["joint_hit"], 0)
        self.assertEqual(result["joint_disagree"], 1)
        result = butterfly.transitions(source, dict(edit, blue_b=""))
        self.assertEqual(result["band_hit"], 1)
        self.assertEqual(result["joint_unreadable"], 1)
        self.assertEqual(result["joint_disagree"], 0)


@unittest.skipUnless(butterfly.DATA.is_dir(), "Requires archived butterfly observations")
class ArchivedButterflyTests(unittest.TestCase):
    def test_screen(self):
        bins = butterfly.discovery()
        self.assertEqual(sum(r["n_features"] for r in bins), 95)
        self.assertEqual([sum(r["n_features"] for r in bins if r["max_same_direction"] >= n)
                          for n in (2, 3, 4)], [73, 18, 3])

    def test_formal_pairs(self):
        pairs, summary = butterfly.paired_wings()
        arms = {r["arm"]: r for r in summary}
        sparse = arms["f15574"]
        self.assertEqual([sparse[k] for k in ("n", "b_rising", "base_eligible", "band_hit",
                                              "cooccurrence", "joint_hit", "joint_unreadable",
                                              "joint_disagree")], [16, 15, 3, 4, 2, 0, 6, 1])
        self.assertEqual({r["seed"] for r in pairs if r["arm"] == "f15574" and r["cooccurrence"]},
                         {862010, 862012})
        self.assertEqual([arms[a]["band_hit"] for a in ("f15574_150", "bio50", "top50", "drop50", "mixed")],
                         [2, 4, 1, 1, None])
        self.assertAlmostEqual(sparse["mean_delta_b"], 0.04454038)
        self.assertAlmostEqual(arms["mixed"]["mean_delta_b"], -0.05924111)

    def test_measures_have_separate_visibility_requirements(self):
        arms = butterfly.contrasts()
        self.assertEqual([(r["joint_hits"], r["joint_comparable"]) for r in arms],
                         [(2, 10), (3, 9), (3, 20), (6, 18)])
        dorsal = next(r for r in arms if r["prompt"] == "dorsal" and r["dose"] == "m")
        self.assertEqual((dorsal["eye_n"], dorsal["blue_n"]), (19, 24))
        self.assertAlmostEqual(dorsal["eye_only_eye"], 0.34210526)
        self.assertAlmostEqual(dorsal["blue_only_blue"], -2.61111819)

    def test_export(self):
        with tempfile.TemporaryDirectory() as root:
            butterfly.run(Path(root))
            with (Path(root) / "negative_probe.csv").open() as f:
                self.assertEqual([round(float(r["blue_percent"]), 2) for r in csv.DictReader(f)],
                                 [17.19, 11.29, 10.61])
