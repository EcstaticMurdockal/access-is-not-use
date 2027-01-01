"""Independent regression checks on the numerical claims in the overview."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from replication.clean_reproduction.numeric import compare, compare_file

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "replication/model_checks"))
from policy_incidence import compare as policy_results
from ranking_bounds import analyze


class PolicyTests(unittest.TestCase):
    def test_ranking_is_identified_only_at_higher_weight(self):
        result = analyze()["gaps"]
        h = result["H"]
        self.assertAlmostEqual(h["lower_bound_zero_eta"], 0.40669261650737, places=10)
        self.assertAlmostEqual(h["support_only"][0], 0.0488640047428, places=10)
        self.assertAlmostEqual(h["support_only_eta_040"][0], -0.0035048463746, places=10)
        self.assertGreater(h["support_only_eta_040"][1], 0)
        self.assertLess(result["L"]["support_only"][0], 0)
        self.assertGreater(result["L"]["support_only"][1], 0)

    def test_fixed_total_different_incidence(self):
        result = policy_results()
        minutes = result["lost_follow_up"]["minutes_lost_per_H_entrant"]
        self.assertEqual([round(x, 2) for x in minutes], [1.82, 9.78])
        self.assertAlmostEqual(sum(minutes), 11.60, places=2)
        rule = result["reservation"]
        self.assertAlmostEqual(rule["pooled_loss"][1], .2628, places=4)
        self.assertAlmostEqual(rule["reserved_loss"][1], .2844, places=4)

    def test_pool_restriction_and_counterexample(self):
        script = ROOT / "replication/pool_response/verify_pool_response.py"
        new = json.loads(subprocess.check_output([sys.executable, str(script)]))
        self.assertGreaterEqual(len(new["pooled_checks"]), 2)
        for case in new["pooled_checks"]:
            self.assertLess(abs(case["cross_product"]), 1e-8)
            self.assertLess(case["largest_error"], 1e-8)
        self.assertGreater(abs(new["separate_pools_counterexample"]), 1e-4)


class ComparisonTests(unittest.TestCase):
    def test_roundoff_with_exact_metadata(self):
        compare({"x": [1.0]}, {"x": [1.0 + 4e-15]})
        for a, b in [(1, True), (5, 5.0), (2, 3), (1., 1.0001), (0., float("nan")),
                     ({"x": 1}, {"z": 1}), ([1, 2], [1]), ("H", "L")]:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                compare(a, b)

    def test_derivative_roundoff_is_distinct_from_the_estimate(self):
        compare({"absolute_error": 1.49e-11}, {"absolute_error": 1.57e-12})
        compare({"finite_difference": .1}, {"finite_difference": .100000002})
        with self.assertRaises(ValueError):
            compare({"estimate": .1}, {"estimate": .100000002})
        with self.assertRaises(ValueError):
            compare({"absolute_error": 1e-11}, {"absolute_error": 1e-6})

    def test_csv_drift_strict_mode_and_missing_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = (Path(tmp) / name for name in ("a.csv", "b.csv"))
            a.write_text("id,x\n001,0.1\n")
            b.write_text("id,x\n001,0.10000000000001\n")
            compare_file(a, b)
            with self.assertRaises(ValueError):
                compare_file(a, b, strict=True)
            for row in ("", "1,0.1", "001,0.2", "001,0.1,0", "001,0.1\n002,0.2"):
                b.write_text("id,x\n" + row)
                with self.subTest(row=row), self.assertRaises(ValueError):
                    compare_file(a, b)
