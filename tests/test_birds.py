"""Regression checks against the original frozen and sensitivity results."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from analysis import birds


class BirdAnalysisTest(unittest.TestCase):
    def test_first_upward_crossing(self):
        # Rows of a folded curve are ordered by dose, not by acquisition.
        curve = np.array([[[0, 1, 0], [.75, .4, .2], [.25, .3, .2], [.5, .1, .1]]])
        np.testing.assert_allclose(birds.resolve(curve), [[.5, .6, .2 / 1.5]])
        self.assertTrue(np.isnan(birds.resolve(curve[:, [0, 2]])).all())


@unittest.skipUnless(birds.DATA.is_dir(), "Requires archived bird observations")
class ArchivedBirdTests(unittest.TestCase):
    def test_seed_eligibility_and_reuse(self):
        curves, seeds = birds.measurements()
        self.assertEqual(len(set().union(*seeds.values())), 133)
        for pair in seeds:
            baseline = next(iter(curves[pair, "A"].values()))
            self.assertEqual(set(baseline), set(seeds[pair]))
            self.assertEqual(set(baseline.values()), {(False, True, False)})

    def test_paired_summary(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            birds.run(out)
            rows = {(r["analysis"], r["method"]): r for r in birds.read_csv(out / "bird_summary.csv")}
        frozen = rows["frozen", "sparse"]
        self.assertAlmostEqual(float(frozen["ret"]), 0.54649621)
        self.assertAlmostEqual(float(frozen["J"]), 0.25871212)
        self.assertAlmostEqual(float(rows["frozen", "dense"]["p_holm"]), 0.04142996)
        self.assertEqual(rows["frozen", "name"]["directions"], "2")
        self.assertEqual(rows["frozen", "name"]["p_holm"], "")
        self.assertAlmostEqual(float(rows["resolved", "sparse"]["ret"]), 0.53689214)
        refit = rows["resolved", "top32"]
        self.assertAlmostEqual(float(refit["ret"]), 0.33065476)
        self.assertAlmostEqual(float(refit["delta_ret"]), 0.20623737)
        self.assertAlmostEqual(float(refit["lo_ret"]), 0.00837086)
        self.assertAlmostEqual(float(refit["hi_ret"]), 0.29547704)
        self.assertAlmostEqual(float(refit["dropped_share"]), 0.347)

    def test_global_dose_transfer(self):
        rates = birds.transfer()
        sparse = {r["pair"]: r for r in rates if r["method"] == "sparse"}
        dense = {r["pair"]: r for r in rates if r["method"] == "dense"}
        self.assertEqual((len(sparse), len(dense)), (14, 10))
        self.assertEqual(sum(r["acq"] >= .5 for r in sparse.values()), 3)
        self.assertEqual(sum(r["max_acq"] < .5 for r in sparse.values()), 8)
        self.assertTrue(all(sparse[p]["J"] < dense[p]["J"] for p in dense))


if __name__ == "__main__":
    unittest.main()
