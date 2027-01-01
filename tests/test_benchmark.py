"""Regression checks for the uniform benchmark and the local subsidy criterion."""
import json
import math
from pathlib import Path
import unittest

import verify_models as model


class BenchmarkTests(unittest.TestCase):
    def test_paper_benchmark(self):
        path = Path(__file__).resolve().parents[1] / "results/reference/verification_results.json"
        saved = json.loads(path.read_text(encoding="utf-8"))
        start = model.baseline()
        end = model.baseline(s=.49)
        for key, expected in saved["baseline"].items():
            self.assertAlmostEqual(start[key], expected, places=12)
        for key, name in (("N", "adoption_change"), ("h", "intensity_change")):
            self.assertAlmostEqual(end[key] / start[key] - 1, saved[name], places=12)

    def test_threshold_requires_unsubsidized_interior_and_rho_below_one(self):
        z = model.baseline()
        self.assertAlmostEqual(z["eta_c"] * (1 - z["rho"]), z["rho"] + .1 * z["delta_F"])
        self.assertGreater(model.baseline(K=4.)["rho"], 1.)
        for kwargs in ({"K": 4.}, {"s": .1}, {"s": .5}):
            with self.subTest(kwargs=kwargs):
                self.assertIsNone(model.baseline(**kwargs)["eta_c"])

    def test_tiny_binding_markets(self):
        for K in (1e-9, 1e-12, 1e-15, 1e-21):
            for solve in (model.baseline, model.capped_benchmark):
                with self.subTest(K=K, solver=solve.__name__):
                    z = solve(K=K)
                    self.assertGreater(z["N"], 0.)
                    self.assertAlmostEqual(z["N"] * z["h"] / K, 1., places=12)
                    self.assertAlmostEqual((1 - z["N"]) * (.2 + math.sqrt(z["h"])), .5, places=12)
                    if solve is model.capped_benchmark:
                        self.assertEqual(z["regime"], "binding")
                        self.assertEqual(z["Y"], K)

    def test_empty_market_and_free_device(self):
        for price in (1.2, 2.):
            z = model.capped_benchmark(p=price)
            self.assertEqual((z["N"], z["R"], z["Y"], z["utilization"]), (0., 0., 0., 0.))
            self.assertEqual(z["regime"], "slack")
        for solve in (model.baseline, model.capped_benchmark):
            self.assertEqual(solve(s=.5)["N"], 1.)

    def test_capacity_boundary_at_different_scales(self):
        for cap in (1., 1e-12):
            # With a full subsidy everyone adopts, so requested care equals cap.
            for ratio, expected in ((.5, "binding"), (1., "boundary"), (2., "slack")):
                with self.subTest(cap=cap, ratio=ratio):
                    z = model.capped_benchmark(s=.5, K=ratio * cap, hbar=cap)
                    self.assertEqual(z["regime"], expected)
                    self.assertEqual(z["Y"], min(cap, ratio * cap))

    def test_invalid_inputs(self):
        for solve in (model.baseline, model.capped_benchmark):
            for kwargs in ({"K": 0.}, {"K": -1.}, {"K": math.inf}, {"s": math.nan}):
                with self.subTest(solver=solve.__name__, kwargs=kwargs):
                    with self.assertRaises(ValueError):
                        solve(**kwargs)
        for cap in (0., -1., math.nan, math.inf):
            with self.assertRaises(ValueError):
                model.capped_benchmark(hbar=cap)


if __name__ == "__main__":
    unittest.main()
