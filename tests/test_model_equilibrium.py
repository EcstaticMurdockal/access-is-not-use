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


def one_sided(base, shift, step, *keys):
    """Second-order finite differences from one side. A negative step looks left."""
    near, far = shift(step), shift(2 * step)
    return {
        key: (4 * (near[key] - base[key]) - (far[key] - base[key])) / (2 * step)
        for key in keys
    }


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

    def check_subsidy_column(self, s, K, j, step):
        z = model.group(s, K=K)

        def shift(ds):
            rates = list(s)
            rates[j] += ds
            return model.group(rates, K=K)

        slope = one_sided(z, shift, step, "n", "h", "W", "E", "V")
        np.testing.assert_allclose(z["dns"][:, j], slope["n"], rtol=0, atol=1e-7)
        for field, key in (("dh_ds", "h"), ("Ws", "W"), ("Es", "E"), ("Vs", "V")):
            self.assertAlmostEqual(z[field][j], slope[key], delta=1e-7)
        if slope["E"] > 1e-7:
            self.assertAlmostEqual(z["Gamma"][j], slope["V"] / slope["E"], delta=1e-7)
        else:
            # At entry there can be no extra outlay or even a fiscal saving.
            self.assertTrue(math.isnan(z["Gamma"][j]))

    def test_full_subsidy_uses_feasible_left_slope(self):
        for j in (0, 1):
            for other in (0., .12, .5):
                with self.subTest(target=j, other=other):
                    s = [other, other]
                    s[j] = .5
                    self.check_subsidy_column(s, .3, j, -1e-6)
        z = model.group((0., .5))
        self.assertAlmostEqual(z["dns"][1, 1], .5 / z["q"][1], places=12)
        # A strictly negative net price is on a flat segment, even one ulp beyond.
        beyond = model.group((0., math.nextafter(.5, math.inf)))
        np.testing.assert_array_equal(beyond["dns"][:, 1], [0., 0.])

    def test_entry_depends_on_which_policy_changes(self):
        # Set K so L uses the pool at exactly the intensity where q_H = price.
        h = -math.log(.7)
        q_L = .8 - .2 * math.expm1(-.2 * h)
        for s_L in (.1, .5):
            with self.subTest(s_L=s_L):
                s = (s_L, 0.)
                K = h * .2 * .5 * (1 - (.5 - s_L) / q_L)
                z = model.group(s, K=K)
                self.assertEqual(z["n"][1], 0.)
                self.check_subsidy_column(s, K, 1, 1e-6)
                self.check_subsidy_column(s, K, 0, -1e-6 if s_L == .5 else 1e-6)
                slope = one_sided(z, lambda dk: model.group(s, K=K + dk), 1e-6, "n", "h", "W")
                np.testing.assert_allclose(z["dn_dK"], slope["n"], rtol=0, atol=1e-7)
                self.assertAlmostEqual(z["dh_dK"], slope["h"], delta=1e-7)
                self.assertAlmostEqual(z["Wx"], slope["W"], delta=1e-7)

    def test_entry_roundoff_does_not_create_positive_spending(self):
        h = -math.log(.7)
        K = h * .05 * .5
        z = model.group((.5, 0.), K=K, wL=.05)
        self.assertEqual(z["Es"][1], 0.)
        self.assertTrue(math.isnan(z["Gamma"][1]))
        self.assertAlmostEqual(z["h"] * z["D"], K, places=12)
        for shift, enters in ((-1e-8, False), (1e-8, True)):
            nearby = model.group((.5, 0.), K=K + shift, wL=.05)
            self.assertEqual(nearby["n"][1] > 0, enters)
            self.assertEqual(nearby["dns"][1, 1] > 0, enters)

    def test_stock_flow_at_full_subsidy_and_entry(self):
        # With no entrants, incumbents use K = wL * incumbent * h.
        entry_K = .3 * .25 * -math.log(5 / 6)
        for s, p, K, step in ((.37, .37, .3, -1e-6), (0., .5, entry_K, 1e-6)):
            with self.subTest(s=s, K=K):
                z = model.stock_flow(s=s, p=p, K=K)
                slope = one_sided(z, lambda ds: model.stock_flow(s=s + ds, p=p, K=K),
                                  step, "A", "h")
                self.assertAlmostEqual(z["dAds"], slope["A"], delta=1e-7)
                self.assertAlmostEqual(z["dhds"], slope["h"], delta=1e-7)
                slope = one_sided(z, lambda dk: model.stock_flow(s=s, p=p, K=K + dk), 1e-6, "h")
                self.assertAlmostEqual(z["dhdK"], slope["h"], delta=1e-7)
        self.assertEqual(model.stock_flow(s=.6)["dAds"], 0.)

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
