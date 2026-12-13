import unittest

import numpy as np

from src.sae import SAE
from src.steering import add_changes, demo, rank_features, steer


class TestModel(unittest.TestCase):
    def setUp(self):
        # A deliberately imperfect dictionary with a nonzero reconstruction residual.
        self.sae = SAE(np.eye(2, dtype=np.float32), np.zeros(2, np.float32),
                       np.diag([0.25, 1.0]).astype(np.float32),
                       np.zeros(2, np.float32), np.ones(2, np.float32), scale=2)
        self.a = np.array([9, 3], dtype=np.float32)
        self.b = np.array([1, 7], dtype=np.float32)

    def test_activation(self):
        # Pre-activations are [-1, 1] and [4, 1]. An exact threshold tie is off.
        batch = np.array([[-1, 3], self.a])
        np.testing.assert_array_equal(self.sae.encode(batch), [[0, 1], [4, 1]])
        self.sae.rule, self.sae.param = "threshold", 1.0
        np.testing.assert_array_equal(self.sae.encode(batch), [[0, 0], [4, 0]])
        np.testing.assert_array_equal(self.sae.encode(self.a), [4, 0])

    def test_rankings_differ(self):
        a, b = self.sae.encode(self.a), self.sae.encode(self.b)
        # |dz| = [4, 2], but the changes have lengths proportional to [1, 2].
        np.testing.assert_array_equal(rank_features(a, b, self.sae.W_dec, ranking="s1"), [0, 1])
        np.testing.assert_array_equal(rank_features(a, b, self.sae.W_dec, ranking="butterfly"), [1, 0])

    def test_residual_and_raw_scale(self):
        np.testing.assert_array_equal(self.sae.decode(self.sae.encode(self.a)), [3, 3])
        np.testing.assert_array_equal(steer(self.sae, self.a, self.b, [0], dose=0), self.a)
        np.testing.assert_array_equal(steer(self.sae, self.a, self.b, [0]), [7, 3])
        np.testing.assert_array_equal(steer(self.sae, self.a, self.b, [0, 1], dose=1.5), [6, 9])
        np.testing.assert_array_equal(add_changes(self.a, self.sae.W_dec[[0]], [-8], scale=2), [5, 3])

    def test_invalid_ids(self):
        for ids in ([-1], [2], [1, 1], [0.5]):
            with self.assertRaises(ValueError):
                steer(self.sae, self.a, self.b, ids)

    def test_archived_edit(self):
        self.assertTrue(demo().startswith("abc519df"))


if __name__ == "__main__":
    unittest.main()
