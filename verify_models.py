"""Run the paper's numerical audit or import the original model functions.

The model lives in src/access_is_not_use. This entry point retains the
paper's function names and works without installing the local package.
"""

import csv
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from access_is_not_use import (
    ModelParameters, baseline, capped_benchmark, device_age_aggregation,
    device_policy_episode_flows, group, policy_tools, solve_equilibrium,
    stock_flow, use_benefit, use_benefit_externality,
)
from access_is_not_use.adoption import _adoption, _uniform_adoption
from access_is_not_use.equilibrium import _solve_intensity
from access_is_not_use import validation


def group_random_stress_check(attempts=1000, seed=20261123, eps=1e-6):
    """Check the currently imported solver against central differences."""
    return validation.group_random_stress_check(attempts, seed, eps, solver=group)


def _encode(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(f"Unexpected model output type {type(value).__name__}")


def _write_tables(directory: Path, rows: list[dict]) -> None:
    with (directory / "heterogeneity_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)

    fields = ("w_L", "n_L", "n_H", "C_L", "C_H", "W_sL", "W_sH")
    lines = [
        r"\begin{tabular}{rrrrrrr}", r"\toprule",
        r"$w_L$ & $n_L$ & $n_H$ & $C_L$ & $C_H$ & $W_{s_L}$ & $W_{s_H}$\\",
        r"\midrule",
    ]
    for row in rows:
        lines.append(" & ".join(f"{row[key]:.4f}" for key in fields) + r"\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (directory / "heterogeneity_table.tex").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    from replication.model_checks.check_revision import age_bins

    age_bins(project=device_age_aggregation)
    result = validation.build_report()
    text = json.dumps(result, indent=2, allow_nan=False, default=_encode)
    directory = ROOT / "results" / "reference"
    directory.mkdir(parents=True, exist_ok=True)
    _write_tables(directory, result["group_results"])
    (directory / "verification_results.json").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
