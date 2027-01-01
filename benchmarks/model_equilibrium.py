"""Time the seeded two-group derivative audit, optionally against an earlier checkout.

Run from the repository root with Python 3.12 and the numerical dependencies.
    python benchmarks/model_equilibrium.py
    python benchmarks/model_equilibrium.py --reference ../v1.5.0/verify_models.py

Use an independently obtained, trusted copy of the old module. Neither module's
output writer is called. Runs alternate order to reduce timing bias.
"""
import argparse
import importlib.util
import math
from pathlib import Path
from statistics import median
import time
import sys


def load_audit(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.group_random_stress_check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, help="Path to the original verify_models.py")
    parser.add_argument("--repeat", type=int, default=5)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    audits = {"current": load_audit(root / "verify_models.py", "current")}
    if args.reference:
        audits["reference"] = load_audit(args.reference, "reference")
    times = {key: [] for key in audits}
    for audit in audits.values():
        audit(attempts=20)
    expected = None
    for i in range(args.repeat):
        for key in (reversed(audits) if i % 2 else audits):
            start = time.perf_counter()
            result = audits[key](attempts=1000, seed=20261123)
            times[key].append(time.perf_counter() - start)
            if expected is None:
                expected = result
            if result["failures"] or not all(
                math.isclose(value, expected[field], rel_tol=0., abs_tol=1e-9)
                for field, value in result.items()
            ):
                raise RuntimeError(f"Audit diverged for {key}: {result}")
    print(expected)
    for key, seconds in times.items():
        print(f"{key}: median {median(seconds):.4f} s over {args.repeat} runs")
    if args.reference:
        print(f"Ratio of median times (reference/current): "
              f"{median(times['reference']) / median(times['current']):.2f}x")


if __name__ == "__main__":
    main()
