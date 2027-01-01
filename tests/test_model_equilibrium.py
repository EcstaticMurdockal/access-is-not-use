"""Cross-check Appendix L.1 against a vectorized reference and the archived results."""
import json
import math
from pathlib import Path
import unittest

import numpy as np
from scipy.optimize import brentq

import verify_models as model
import verify_models_round28 as legacy

ROOT = Path(__file__).resolve().parents[1]


def reference(s, K, wL, need):
    """Original two-group residual, evaluated independently of the scalar solver."""
    weights = np.array([wL, 1.])
    net = .5 - np.asarray(s)

    def adoption(h):
        q = np.array([.8, .2]) - np.array([.2, 1.]) * np.expm1(-weights * h / need)
        return .5 * (1 - np.clip(net / q, 0., 1.))

    def excess(h):
        return h * np.dot(weights, adoption(h)) - K

    high = 1.
    while excess(high) < 0:
        high *= 2
        if not math.isfinite(high):
            raise ArithmeticError("unbracketed reference case")
    h = brentq(excess, 0., high, xtol=1e-13)
    return h, adoption(h)


class EquilibriumTests(unittest.TestCase):
    def test_scalar_and_vectorized_solutions(self):
        rng = np.random.default_rng(20261123)
        cases = [
            ((0., 0.), .3, 0., (1., 1.)),
            ((0., 0.), .001, .2, (1., 1.)),
            ((.6, .6), .3, 1., (.6, 1.4)),
            ((.05, .07), 20., .2, (.6, 1.4)),
        ]
        for _ in range(64):
            cases.append((rng.uniform(0, .18, 2), rng.uniform(.08, .7),
                          rng.uniform(.01, 2.5), rng.uniform(.25, 3., 2)))
        for s, K, wL, need in cases:
            with self.subTest(s=s, K=K, wL=wL, need=need):
                h, n = reference(s, K, wL, need)
                z = model.group(s=s, K=K, wL=wL, need=need)
                np.testing.assert_allclose(z["n"], n, rtol=1e-12, atol=1e-13)
                self.assertAlmostEqual(z["h"], h, delta=1e-12 * max(1., h))
                self.assertAlmostEqual(z["h"] * z["D"], K, delta=1e-10 * K)

    def test_archived_welfare_and_derivatives(self):
        saved = json.loads((ROOT / "results/reference/verification_results.json").read_text())
        for row in saved["group_results"]:
            z = model.group(wL=row["w_L"])
            for key, left, right in (("n", "n_L", "n_H"), ("C", "C_L", "C_H"),
                                     ("Ws", "W_sL", "W_sH")):
                np.testing.assert_allclose(z[key], [row[left], row[right]], atol=1e-12, rtol=1e-12)
            self.assertAlmostEqual(z["Wx"], row["W_x"], places=12)
            self.assertAlmostEqual(z["dns"][1, 0], row["dnH_dsL"], places=12)
        self.assertIs(legacy.group, model.group)

    def test_small_capacity_still_allocated(self):
        for solve in (model.group, model.stock_flow):
            for K in (1e-15, 1e-21):
                with self.subTest(solver=solve.__name__, K=K):
                    z = solve(K=K)
                    self.assertGreater(z["h"], 0)
                    self.assertAlmostEqual(z["h"] * z["D"] / K, 1., places=12)

    def test_unsupported_load(self):
        with self.assertRaisesRegex(ValueError, "positive-load"):
            model.group(wL=0., s=(0., -.7))
        for kwargs in ({"incumbent": 0}, {"wL": 0}):
            with self.assertRaisesRegex(ValueError, "positive-load"):
                model.stock_flow(p=1., s=0., **kwargs)
        # The same zero inflow is feasible with a positive incumbent load.
        z = model.stock_flow(p=1., s=0.)
        self.assertEqual(z["A"], 0.)
        self.assertAlmostEqual(z["h"], .3 / (.25 * .3))

    def test_invalid_inputs(self):
        for kwargs in ({"K": 0.}, {"K": np.inf}, {"need": (1., 0.)},
                       {"s": (np.nan, 0.)}, {"wL": -1.}):
            with self.assertRaises(ValueError):
                model.group(**kwargs)
        with self.assertRaises(ValueError):
            model.stock_flow(incumbent=float("nan"))


if __name__ == "__main__":
    unittest.main()
