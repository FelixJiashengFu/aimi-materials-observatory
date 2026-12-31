"""Fast numerical checks. Run with the graph environment; no data or checkpoints needed."""

import unittest

import numpy as np
from benchmark import family_metrics, fractions, neighbors, order_probabilities, paired
from pd_predict import unique_inputs


class Controls(unittest.TestCase):
    def test_ties_include_every_neighbor_on_boundary(self):
        distances = np.array([[0, 3], [1, 2], [1, 1], [3, 0]])
        temperatures = np.array([12, 3, 6, 10])
        expected, sizes = neighbors(distances, temperatures, k=2)
        np.testing.assert_equal(expected, [7, 8])
        np.testing.assert_equal(sizes, [3, 2])
        reversed_order, _ = neighbors(distances[::-1], temperatures[::-1], k=2)
        np.testing.assert_equal(expected, reversed_order)

    def test_composition_and_zero_mass(self):
        result = fractions(["Pb2Bi2Pd", "Pd4Bi8Pb8", "PdBi2Pb2Sn0"])
        np.testing.assert_allclose(result, np.tile(result[0], (3, 1)))
        with self.assertRaises(ValueError):
            fractions(["Au/Pb"])

    def test_equal_prior_is_uniform_across_orders(self):
        cov = np.eye(3) + 0.4 * np.ones((3, 3))
        probabilities = order_probabilities(np.array([3, 3, 3]), cov)
        np.testing.assert_allclose(
            list(probabilities.values()), [1 / 6] * 6, atol=1e-11
        )

    def test_shared_offset_does_not_change_ranking(self):
        mean = np.array([3.2, 3.1, 2.9])
        a = order_probabilities(mean, np.eye(3))
        b = order_probabilities(mean + 8, np.eye(3) + 11)
        np.testing.assert_allclose(list(a.values()), list(b.values()), atol=1e-11)
        self.assertGreater(a["Au>Pd>Rh"], a["Rh>Pd>Au"])

    def test_constant_ties_and_anchor_exclusion(self):
        y = np.array([2.98, 4.9, 4.2, 3.4])
        scores = family_metrics(np.array([4000.0, 3, 3, 3]), y)
        self.assertEqual(scores["ties"], 3)
        self.assertAlmostEqual(scores["followup_mae_K"], 3.5 / 3)
        result = paired(y, y, y, np.array(["x", "y", "z", "z"]))
        self.assertEqual(result["delta_percentiles_K"], [0.0, 0.0])
        self.assertEqual(result["ties"], 4)

    def test_factorial_ids_keep_mixed_reference(self):
        h = np.array([[2, 0], [0, 2], [0, 2], [2, 0]])
        s = np.array([[0.0], [1.0], [1.0], [1.0]])
        unique_h, unique_s, index, pairs = unique_inputs(h, s)
        self.assertEqual(len(pairs), 4)
        for i, (both, hist, symmetry) in enumerate(index):
            for row, hi, si in [(both, i, i), (hist, i, 0), (symmetry, 0, i)]:
                np.testing.assert_equal(unique_h[row], h[hi])
                np.testing.assert_equal(unique_s[row], s[si])
        np.testing.assert_equal(index[1], index[2])


if __name__ == "__main__":
    unittest.main()
