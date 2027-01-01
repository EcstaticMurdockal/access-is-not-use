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

## Entry points

Use [verify_models.py](../verify_models.py) for the model audit, [reproduce_all.py](../reproduce_all.py) for the isolated baseline, and [run_finals_replication.py](../run_finals_replication.py) for external data. The historical name [verify_models_round28.py](../verify_models_round28.py) delegates to the model audit so archived commands still work.

## Use the solver

Install the core model from the repository root with `python -m pip install -e .` (Python 3.10 or later).

```python
from access_is_not_use import ModelParameters, solve_equilibrium

params = ModelParameters(capacity=0.30, weight_L=0.20)
for subsidy in (0.0, 0.10):
    result = solve_equilibrium(params, subsidies=(0.0, subsidy))
    print(subsidy, result["n"], result["h"], result["W"])
```

The array order is always L, H. Service intensity `h` gives time per H buyer in model units. Multiply by `weight_L` for time per L buyer. The [simulator](simulator.html) uses bisection independently of the Python solver. Its policy scenarios use the uniform reference distribution. The [ranking analysis](../replication/model_checks/ranking_bounds.py) varies valuations instead.

## Read a boundary response

At full coverage, increasing the subsidy would push the device price below zero. The subsidy column of `dns` therefore uses the slope from below. For example, holding L at zero subsidy gives

```python
at_limit = solve_equilibrium(params, subsidies=(0.0, 0.50))
nearby = solve_equilibrium(params, subsidies=(0.0, 0.50 - 1e-6))
slope = (at_limit["n"][1] - nearby["n"][1]) / 1e-6
print(at_limit["dns"][1, 1], slope)  # both approximately 0.79773
```

At an entry threshold the subsidy and capacity responses use increases in one instrument at a time. A change that raises available time can induce entry in another group. A change that lowers it can leave that group outside the market. At a kink, solve joint changes directly instead of adding columns.

## Compare equal budgets

Each policy starts at zero subsidies, capacity 0.30 and an L/H time ratio of 0.20. The calculator finds the subsidy rate that makes the rate times the resulting number of buyers in the chosen group equal to the budget. At cost 0.25, a budget of 0.025 buys 0.10 extra capacity units. The two subsidy rates that cost the same are about 0.0968 for H and 0.0962 for L.

These are finite changes with uniform valuations. Section 8 of the paper compares marginal returns and allows a range of valuations for existing buyers. The [numerical tests](../tests/test_simulator.py) compare each policy against the Python solver, including zero spending and the largest budget.
