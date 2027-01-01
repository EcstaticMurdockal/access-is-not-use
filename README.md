<div align="center">

# Access Is Not Use

### Device Subsidies and Aftercare Capacity in Hearing-Aid Provision

**Ryan** · Shenzhen Middle School · November 2026

[**Read the paper**](paper/access-is-not-use.pdf) &nbsp; / &nbsp; [**Download the simulator**](https://github.com/EcstaticMurdockal/access-is-not-use/releases/download/v1.6.0/simulator.html) &nbsp; / &nbsp; [Reproduce the results](REPLICATION.md) &nbsp; / &nbsp; [Cite](CITATION.cff)

</div>

## Who gives up the next appointment?

A subsidy brings a new hearing-aid buyer to a fully booked clinic. Two weeks later, the buyer needs an adjustment. Whose follow-up time will the clinic use?

**Two clinics can give every patient the same care today and shift the cost of an extra fitting onto different patients tomorrow.** The paper asks when the next public dollar would do more good paying for clinical time than lowering the price of a device.

[![At a fully booked clinic, a lower price can attract new buyers. Sharing the same staff hours reduces time per buyer. The expected benefit of that care feeds back into the purchase decision.](docs/mechanism.svg)](figures/model_mechanism_illustrated.pdf)

**Try it yourself** · Open the [downloaded HTML file](https://github.com/EcstaticMurdockal/access-is-not-use/releases/download/v1.6.0/simulator.html) in a browser. Reset to baseline, select **Subsidize H**, then raise capacity until average care recovers. Watch how much care each group receives. The [simulator](docs/simulator.html) runs offline and exports the curve as CSV.

## What the model predicts

### 1 · More buyers can mean less support per buyer

When all available clinical time is in use, mean support equals capacity divided by the number of buyers. In the [one-group simulation](docs/benchmark.svg), raising a subsidy from 0 to 0.49 on a device priced at 0.50 increases adoption by **52.02%**. With capacity fixed, that implies **34.22% less time per buyer**. Actual hours of hearing-aid use remain unmeasured.

### 2 · Booking rules determine who loses time

Consider two groups with the same reference care requirement. The clinic gives each **H** buyer five times as much follow-up time as each **L** buyer. These labels describe the allocation rule. In this illustration, one service unit represents ten minutes.

[![Existing patients lose 11.60 minutes in total per additional H buyer. With a shared pool, L loses 1.82 minutes and H loses 9.78. With reserved appointments, H bears the entire loss.](docs/booking.svg)](replication/model_checks/policy_incidence.json)

Both rules start from exactly the same schedule. Reserving appointments protects L patients, but H patients value the next minute more in this example. The total value of care lost by existing patients rises from **0.2628 to 0.2844** in model currency.

[Calculation](replication/model_checks/policy_incidence.py) · [Time and value by group](docs/aftercare.svg) · [Five booking rules](replication/robustness/reserved_capacity.py)

### 3 · Purchase counts alone can leave the policy choice open

Suppose a payer knows how purchases and care would respond to either policy. How much do existing patients value the appointments they might lose? The shaded range below varies those valuations while holding the responses fixed.

[![At a capacity cost of 0.25, the worst-case welfare advantage of capacity over an H subsidy crosses zero at an external benefit weight of about 0.407.](docs/policy.svg)](replication/model_checks/ranking_bounds.json)

At an external benefit weight of **0.50**, buying additional capacity beats subsidizing H even at the least favorable valuation. At **0.40**, either policy can lead. These are model bounds at a capacity cost of 0.25. The shaded range reflects assumptions about valuations, not sampling uncertainty.

[Derivation and numerical checks](replication/model_checks/ranking_bounds.py) · [Paper, §8](paper/access-is-not-use.pdf)

## What the public data show

**France** · Outside the low-income CSS scheme, purchasers with no hearing-aid claim in the preceding eight years accounted for **87.2%** of net purchaser growth from 2018 to 2021. Buyers replacing an older device can also have a long gap between claims.

[![French purchaser counts in thousands. Purchasers without a prior claim rose from about 121 to 377, while those with a prior claim rose from 310 to 348.](docs/evidence.svg)](replication/public_hearing_evidence/france/receipt_history.csv)

**Tokyo** · In [Minato City's surveys](replication/public_hearing_evidence/minato), at least **292 of 419** respondents reporting no previous use also reported professional contact after a subsidized purchase. The surveys give separate totals, so only a lower bound on overlap is available.

**United States** · A [randomized screening trial](replication/public_hearing_evidence/peer) recorded **21 additional audiology visits per 100 survivors** in the combined-screening arm relative to usual care over one year. The trial randomized screening and tracked visits.

The missing comparison is how much follow-up the **same existing patients** would have received without the additional fittings. These studies cannot establish that the new buyers displaced their care.

<details>
<summary><strong>What would falsify the shared-capacity model?</strong></summary>

Consider independent changes in a targeted subsidy and in available staff time at the same binding equilibrium. For two untargeted groups, the subsidy responses must be proportional to the capacity responses if both policies act on them only through one shared service intensity.

The [numerical test](replication/pool_response/verify_pool_response.py) checks this restriction and constructs a [counterexample with separate pools](replication/pool_response/pool_results.json). A violation challenges the joint assumptions. Agreement alone cannot establish pooling because some priority rules fit the same pattern. The public studies above lack the two independent policy changes needed for this test.

</details>

## Reproduce a result

With Python 3.9 or later, run four public-data analyses offline from the repository root. The command uses only the standard library.

```sh
python replication/public_hearing_evidence/replicate.py
```

Check the [Minato result](replication/public_hearing_evidence/minato/results.csv) by hand. In 2022, 316 of 382 respondents reported professional contact and 208 reported no prior use. At least **316 + 208 − 382 = 142** belonged to both groups. The 2023 totals add at least 150, giving **292 / 419 = 69.69%** across the two years.

<details>
<summary><strong>Rebuild the charts and verify the model</strong> · Python 3.12</summary>

In a fresh virtual environment, run the commands below. Node.js enables an additional check of the browser calculator against Python across 1,377 parameter combinations.

```sh
python -m pip install -r requirements-tested.txt
python -m unittest discover -s tests -v
python replication/model_checks/policy_incidence.py
python replication/model_checks/ranking_bounds.py
python docs/graphs.py
python docs/aftercare.py
python docs/benchmark.py
python reproduce_all.py --analysis-only
```

The baseline verifies 86 inputs, runs 11 stages in a separate directory and compares 30 freshly generated outputs with their references. See the [replication guide](REPLICATION.md) for optional downloads, exact byte checks and the manuscript build.

</details>

## Research files

| Question | Method | Output |
|:--|:--|:--|
| Who buys an aid? | [Equilibrium solver](src/access_is_not_use/equilibrium.py) | [Model results](results/reference/verification_results.json) |
| Who gives up care? | [Booking rules](replication/robustness/reserved_capacity.py) | [Matched schedules](replication/robustness/reserved_capacity_results.json) |
| Which policy wins? | [Welfare bounds](replication/model_checks/ranking_bounds.py) | [Intervals](replication/model_checks/ranking_bounds.json) |
| What can we observe? | [Six public studies](replication/public_hearing_evidence) | [All results](RESULTS_MAP.csv) |

[Project structure](docs/guide.md) · [Source access notes](docs/sources.md) · [Input ledger](data/provenance.json) · [Tests](tests) · [Version history](docs/versions.md)

## Authorship and citation

**Ryan** is the name used here by **Rhibull Tang**, author of the November 2026 manuscript. The paper develops the adoption model, compares appointment rules and derives welfare bounds. The [research note](docs/guide.md#why-replacement-matters) traces one modeling decision from device replacement to the cohort checks. AI assistance supported repository recovery, software refactoring, testing, illustration and documentation.

Use the manuscript name in [formal citations](CITATION.cff). Appendix N links to the original [v1.5.0 code and data](https://github.com/EcstaticMurdockal/access-is-not-use/tree/v1.5.0). This edition includes the [PDF](paper/access-is-not-use.pdf) and [LaTeX source](paper/access-is-not-use.tex).
