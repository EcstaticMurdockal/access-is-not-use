"""Check the offline calculator against the paper's Python equilibrium."""

import itertools
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from verify_models import group


HTML = Path(__file__).resolve().parents[1] / "docs" / "simulator.html"
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node.js is required for the standalone JavaScript check")
class SimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scripts = re.findall(r"<script[^>]*>(.*?)</script>", HTML.read_text(encoding="utf-8"), re.S)
        cls.model, ui = scripts
        subprocess.run([NODE, "--check"], input=cls.model + ui, text=True, check=True)

    def run_model(self, commands):
        return subprocess.check_output([NODE], input=self.model + commands, text=True, timeout=30)

    def test_curves_against_python(self):
        # Include full subsidy, unequal allocation, equal time and capacity expansion.
        cases = [
            dict(sL=s, wL=w, K=k)
            for s, w, k in itertools.product((0, .1, .5), (.1, .2, 1), (.3, .4, .6))
        ]
        curves = json.loads(self.run_model(f"console.log(JSON.stringify({json.dumps(cases)}.map(sweep)))"))
        self.assertEqual(len(curves), len(cases))
        for params, curve in zip(cases, curves):
            self.assertEqual(len(curve), 51)
            for i, row in enumerate(curve):
                with self.subTest(**params, sH=i / 100):
                    self.assertEqual(row["sH"], i / 100)
                    z = group(s=(params["sL"], i / 100), K=params["K"], wL=params["wL"])
                    total = sum(z["n"])
                    expected = dict(
                        nL=z["n"][0], nH=z["n"][1], N=total, h=z["h"],
                        serviceL=params["wL"] * z["h"], serviceH=z["h"],
                        mean=params["K"] / total, W=z["W"], E=z["E"],
                    )
                    for key, value in expected.items():
                        self.assertAlmostEqual(row[key], value, delta=1e-12, msg=key)
                    self.assertAlmostEqual(
                        row["nL"] * row["serviceL"] + row["nH"] * row["serviceH"],
                        params["K"], delta=1e-12,
                    )

    def test_matched_policies_against_python(self):
        """Audit every budget on the slider, including zero and the capacity limit."""
        budgets = [i / 1000 for i in range(76)]
        policies = json.loads(self.run_model(
            f"console.log(JSON.stringify({json.dumps(budgets)}.map(compareBudget)))"
        ))
        self.assertEqual(len(policies), len(budgets))
        previous = [-1., -1.]
        for budget, rows in zip(budgets, policies):
            self.assertEqual(len(rows), 3)
            for i, row in enumerate(rows):
                with self.subTest(budget=budget, policy=i):
                    self.assertEqual(row["wL"], .20)
                    self.assertAlmostEqual(row["K"], .30 + (budget / .25 if i == 2 else 0))
                    self.assertAlmostEqual(row["E"], budget, delta=1e-12)
                    if i < 2:
                        active, other = ("sH", "sL") if i == 0 else ("sL", "sH")
                        self.assertEqual(row[other], 0.)
                        self.assertGreater(row[active], previous[i])
                        previous[i] = row[active]
                        self.assertEqual(row[active] == 0, budget == 0)
                    else:
                        self.assertEqual((row["sL"], row["sH"]), (0., 0.))
                    z = group(s=(row["sL"], row["sH"]), K=row["K"], wL=row["wL"])
                    self.assertAlmostEqual(z["E"], budget, delta=1e-12)
                    self.assertAlmostEqual(row["N"], sum(z["n"]), delta=1e-12)
                    self.assertAlmostEqual(row["mean"], row["K"] / sum(z["n"]), delta=1e-12)
                    self.assertAlmostEqual(row["W"], z["W"], delta=1e-12)
            if budget:
                self.assertGreater(rows[2]["mean"], rows[0]["mean"])
            else:
                self.assertEqual(rows[0], rows[1])
                self.assertEqual(rows[1], rows[2])

    def test_invalid_budget(self):
        self.run_model("""
            for (const bad of [NaN, Infinity, -.001, .07501, "0.025", null]) {
                try {
                    compareBudget(bad);
                    throw new Error("invalid budget accepted");
                } catch (error) {
                    if (!(error instanceof RangeError)) throw error;
                }
            }
        """)

    def test_invalid_input(self):
        self.run_model("""
            const start = {sH: 0, sL: 0, K: .3, wL: .2};
            for (const bad of [{K: NaN}, {K: -.1}, {sH: -.1}, {sL: .6}, {wL: 0}]) {
                try {
                    solve({...start, ...bad});
                    throw new Error("invalid input accepted");
                } catch (error) {
                    if (!(error instanceof RangeError)) throw error;
                }
            }
        """)


if __name__ == "__main__":
    unittest.main()
