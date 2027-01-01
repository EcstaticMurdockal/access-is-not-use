# A guide to the research files

[Overview](../README.md) · [Running the analyses](../REPLICATION.md) · [Results index](../RESULTS_MAP.csv)

## Why replacement matters

Suppose a clinic sells two hearing aids. One goes to a first-time buyer. The other replaces an aid for a patient the clinic already sees. Counting both transactions as new patients would overstate the increase in the patient roster. Treating the replacement as if it required no clinical work would miss a possible refitting visit.

The [stock and flow equations](../src/access_is_not_use/allocation.py) track devices by age. The last age bin is open-ended. In the worked example, 0.1392 enter the oldest bin and 0.0684 survive there from the previous period. Their sum, 0.2076, is the next-period stock in that bin. The earlier calculation kept only the entrants. The correction affects two projected terminal stocks and leaves the current allocation unchanged.

The [episode calculation](../src/access_is_not_use/policy.py) then distinguishes purchases from service requests and caps delivery at available capacity. See the [cohort checks](../results/reference/verification_results.json) and [policy validation](../tests/test_safety.py).

## Repository layout

| Location | What to look for |
|---|---|
| [paper](../paper) | Manuscript and editable source. Run LaTeX from the repository root. |
| [src/access_is_not_use](../src/access_is_not_use) | Adoption, allocation, equilibrium, policy tools, welfare and numerical validation. |
| [data](../data) | NHANES and Australian HSP inputs, plus the input ledger. Study-specific workbooks live with their replication scripts. |
| [replication](../replication) | Each study keeps its inputs, analysis and reported outputs together. [Robustness](../replication/robustness) contains the active checks formerly in the dated audit directory. |
| [results/reference](../results/reference) | Archived equilibrium, heterogeneity and NHANES outputs. Full runs write to a fresh working directory. |
| [figures](../figures) · [tikz](../tikz) · [scripts](../scripts) | Print figures, source diagrams and build utilities. The overview illustrations live in [docs](../docs). |
| [tests](../tests) · [benchmarks](../benchmarks) | Regression tests, independent reference implementation and timing comparisons. |

## Use the solver

From the repository root with the numerical dependencies installed, import the compatibility entry point. Installing the package with `python -m pip install -e .` also makes the same interface available as `access_is_not_use`.

```python
from verify_models import ModelParameters, solve_equilibrium

params = ModelParameters(capacity=0.30, weight_L=0.20)
for subsidy in (0.0, 0.10):
    result = solve_equilibrium(params, subsidies=(0.0, subsidy))
    print(subsidy, result["n"], result["h"], result["W"])
```

The array order is always L, H. Service intensity `h` gives time per H buyer in model units. Multiply by `weight_L` for time per L buyer. The [simulator](simulator.html) uses bisection independently of the Python solver. Its policy scenarios use the uniform reference distribution. The [ranking analysis](../replication/model_checks/ranking_bounds.py) varies valuations instead.
