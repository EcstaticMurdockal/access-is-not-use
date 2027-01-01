<div align="center">

# Access Is Not Use

### Device Subsidies and Aftercare Capacity in Hearing-Aid Provision

**Ryan** · Shenzhen Middle School  
Research paper · November 2026

[**Read the paper**](paper/access-is-not-use.pdf) &nbsp; · &nbsp; [Model](verify_models.py) &nbsp; · &nbsp; [Public evidence](replication/public_hearing_evidence) &nbsp; · &nbsp; [Results index](RESULTS_MAP.csv) &nbsp; · &nbsp; [Replication guide](REPLICATION.md)

</div>

## Who gets the next appointment?

A public hearing program can pay for another hearing aid or for another hour of an audiologist’s time. A new user may need several adjustments. If the clinic is fully booked, whose appointment moves, and how much does that lost visit matter?

### How adoption and aftercare interact

[![A subsidy lowers the purchase price. Adoption determines the caseload sharing clinic time. Expected benefit from that care feeds back into the purchase decision. Investment expands the available time.](figures/model_mechanism_illustrated.png)](figures/model_mechanism_illustrated.pdf)

*Figure 1 · [Model of adoption and shared aftercare](figures/model_mechanism_illustrated.pdf).* The return arrow shows how expected aftercare shapes the purchase decision. Someone who expects a long wait for adjustments may be less willing to buy an aid.

**Two clinics can deliver the same care today and distribute the cost of an extra fitting differently tomorrow.** If a clinic reserves appointments by group, the new user draws time from that group. With a common appointment pool, even patients who receive no subsidy can lose time.

### What changes when capacity stays fixed?

[![Illustrative model at fixed capacity. Raising the subsidy from 0 to 0.49 increases adoption by 52.02 percent and reduces support per adopter by 34.22 percent.](docs/benchmark.svg)](figures/benchmark_access_support_tradeoff.pdf)

*Figure 2 · [Benchmark from §8.1, Figure 5 of the paper](figures/benchmark_access_support_tradeoff.pdf) · [Rebuild the chart](docs/benchmark.py).* As more people adopt hearing aids, each receives a smaller share of the same clinic time. These simulated changes tell us how clinic time is divided. They cannot establish how many hours people wear their devices.

## What can the data tell us?

| Question | Evidence | What remains unknown |
|:--|:--|:--|
| Who bought a device? | In [France](replication/public_hearing_evidence/france), buyers with no claim in the previous eight years accounted for about **87%** of the 2018–21 increase in purchasers outside the low-income CSS scheme. | An eight-year gap can also precede a replacement. |
| Did new users seek help? | In [Minato City, Tokyo](replication/public_hearing_evidence/minato), at least **292 of 419** survey respondents reporting no prior use also reported professional consultation after a subsidized purchase in FY2022–23. | The published totals bound the overlap. They omit appointment length. |
| How much did visits increase? | In a [US randomized screening trial](replication/public_hearing_evidence/peer), combined screening yielded **21 more audiology visits per 100 survivors** over a year than usual care. | The study varied screening and did not track care lost by existing users. |

The missing comparison is the care an existing user would have received if a new fitting had not taken place. Estimating that effect requires patient histories linked to the same clinic’s appointment records. The paper therefore reports how policy rankings change with the assumed value of displaced care.

## From the model to the paper

| Manuscript | Computation | Inspect the result |
|:--|:--|:--|
| §§3–5 · Adoption and shared capacity | [Equilibrium solver](verify_models.py) | [Baseline and two-group results](verification_results.json) |
| §6 · Who gives up care? | [Pooled and reserved appointments](research_audit_20261124/reserved_capacity.py) | [Allocation responses](research_audit_20261124/reserved_capacity_results.json) |
| §8 · What does an extra public dollar buy? | [Equal-budget policy comparison](replication/model_checks/policy_incidence.py) | [Benefits, displaced time and costs](replication/model_checks/policy_incidence.json) |
| §8 · When does the ranking change? | [Valuation bounds](replication/model_checks/ranking_bounds.py) | [Sensitivity results](replication/model_checks/ranking_bounds.json) |
| Appendix L · Numerical validation | [Equilibrium tests](tests/test_model_equilibrium.py) | [Stress checks](research_audit_20261124/distribution_stress_results.json) |

## Reproduce a result

From the repository root, run the following command with Python 3.9 or later. It rebuilds four public-data analyses offline using only the standard library.

```sh
python replication/public_hearing_evidence/replicate.py
```

Open the [Minato results](replication/public_hearing_evidence/minato/results.csv) and find the 2022–23 row. The separate annual totals imply a minimum overlap of 142 + 150 = 292 respondents. Dividing by 419 gives the **69.69% lower bound** above.

For the model and the full offline baseline, use a fresh Python 3.12 environment.

```sh
python -m pip install -r requirements-tested.txt
python -m unittest discover -s tests -v
python reproduce_all.py --analysis-only
```

See the [replication guide](REPLICATION.md) for expected values, optional downloads, figure generation and the paper build. The [input ledger](data_provenance.json) records data checksums. [Version 1.5.0](https://github.com/EcstaticMurdockal/access-is-not-use-codes/tree/6e1b7185721ce3d5dcc38c899fa3d1ede6ec9064) preserves the original computations cited in the paper.

---

**Manuscript** · [PDF](paper/access-is-not-use.pdf) · [LaTeX source](paper/access-is-not-use.tex) · [Formal citation](CITATION.cff)
