<div align="center">

# Access Is Not Use

### Device Subsidies and Aftercare Capacity in Hearing-Aid Provision

**Ryan** · Shenzhen Middle School · November 2026

[**Read the paper**](paper/access-is-not-use.pdf) &nbsp; / &nbsp; [**Run the simulator**](https://ecstaticmurdockal.github.io/access-is-not-use/) &nbsp; / &nbsp; [Reproduce the results](REPLICATION.md) &nbsp; / &nbsp; [Cite](CITATION.cff)

</div>

## Who gives up the next appointment?

A subsidy brings a new hearing-aid buyer to a fully booked clinic. Two weeks later, the buyer needs an adjustment. Whose follow-up time will the clinic use?

**Two clinics can give every patient the same care today and shift the cost of an extra fitting onto different patients tomorrow.** The paper asks when the next public dollar would do more good paying for clinical time than lowering the price of a device.

[![At a fully booked clinic, a lower price can attract new buyers. Sharing the same staff hours reduces time per buyer. The expected benefit of that care feeds back into the purchase decision.](docs/mechanism.svg)](https://ecstaticmurdockal.github.io/access-is-not-use/model.html)

[Read the figure on mobile](https://ecstaticmurdockal.github.io/access-is-not-use/model.html) · [Full-size SVG](https://ecstaticmurdockal.github.io/access-is-not-use/mechanism.svg) · [Paper diagram](figures/model_mechanism_illustrated.pdf)

**[Try the same budget three ways](https://ecstaticmurdockal.github.io/access-is-not-use/#compare)** · At baseline, the clinic gives an H buyer five times the follow-up time of an L buyer. Spend the same amount on either group’s devices or on more clinic time. Which policy brings in the most buyers? Which leaves them the most time? [Download the offline version](https://github.com/EcstaticMurdockal/access-is-not-use/releases/download/v1.7.0/simulator.html) to run both experiments and export the results as CSV.

## What I held fixed

I compared five [booking rules](replication/robustness/reserved_capacity.py). For each group, I held the initial number of buyers and time per buyer fixed across all five rules. That way, when I added one more fitting, I could see how the rule itself changed who gave up time.

I also had to decide [how to count replacements](docs/guide.md#why-replacement-matters). When a patient replaces an aid, the clinic may have another fitting to do. I counted that work without adding a new patient to the roster.

## What the model predicts

### 1 · More buyers can mean less support per buyer

When all available clinical time is in use, mean support equals capacity divided by the number of buyers. In the [one-group simulation](docs/benchmark.svg), raising a subsidy from 0 to 0.49 on a device priced at 0.50 increases adoption by **52.02%**. With capacity fixed, that implies **34.22% less time per buyer**. Actual hours of hearing-aid use remain unmeasured.

### 2 · Booking rules determine who loses time

Consider two groups with the same reference care requirement. The labels **L** and **H** describe the time the clinic allocates to each buyer. In this illustration, one service unit represents ten minutes.

[![Existing patients lose 11.60 minutes in total per additional H buyer. With a shared pool, L loses 1.82 minutes and H loses 9.78. With reserved appointments, H bears the entire loss.](docs/booking.svg)](replication/model_checks/policy_incidence.json)

Both rules start from exactly the same schedule. Reserving appointments protects L patients, but H patients value the next minute more in this example. The total value of care lost by existing patients rises from **0.2628 to 0.2844** in model currency.

[Calculation](replication/model_checks/policy_incidence.py) · [Time and value by group](docs/aftercare.svg) · [Five booking rules](replication/robustness/reserved_capacity.py)

### 3 · Purchase counts alone can leave the policy choice open

Now compare the return on the next public dollar. Suppose a payer knows how purchases and care would respond to either policy. How much do existing patients value the appointments they might lose? The shaded range below varies those valuations while holding the responses fixed.

[![At a capacity cost of 0.25, the worst-case welfare advantage of capacity over an H subsidy crosses zero at an external benefit weight of about 0.407.](docs/policy.svg)](replication/model_checks/ranking_bounds.json)

At a unit cost of **0.25**, expanding capacity beats an H subsidy across the full range of valuations when the external benefit weight is **0.50**. At a weight of **0.40**, either policy can lead. The shaded band shows uncertainty about how much existing patients value care. The calculation holds the observed responses fixed and excludes sampling uncertainty.

**How sensitive is that result to cost?** At a weight of 0.50, increasing the cost per service unit by just **5.3%**, from 0.25 to about 0.26328, brings the [worst-case advantage of capacity](replication/model_checks/ranking_bounds.json) down to zero. A payer needs a local estimate of what it costs to deliver extra care.

[Derivation and numerical checks](replication/model_checks/ranking_bounds.py) · [Paper, §8](paper/access-is-not-use.pdf)

## What the public data show

**France** · Outside the low-income CSS scheme, purchasers with no hearing-aid claim in the preceding eight years accounted for **87.2%** of net purchaser growth from 2018 to 2021. Buyers replacing an older device can also have a long gap between claims.

[![French purchaser counts in thousands. Purchasers without a prior claim rose from about 121 to 377, while those with a prior claim rose from 310 to 348.](docs/evidence.svg)](replication/public_hearing_evidence/france/receipt_history.csv)

**Tokyo** · In [Minato City's surveys](replication/public_hearing_evidence/minato), at least **292 of 419** respondents reporting no previous use also reported professional contact after a subsidized purchase. The surveys give separate totals, so only a lower bound on overlap is available.

**United States** · A [randomized screening trial](replication/public_hearing_evidence/peer) recorded **21 additional audiology visits per 100 survivors** in the combined-screening arm relative to usual care over one year. The trial randomized screening and tracked visits.

The missing comparison is how much follow-up the **same existing patients** would have received without the additional fittings. These studies cannot establish that the new buyers displaced their care.

## How could a clinic test the model?

Suppose one clinic faces two independent changes, a subsidy for one group and an increase in staff time. If both affect other groups only through the same shared pool, then **one capacity adjustment must offset the effect of the subsidy for every untargeted group** whose purchases respond to capacity. This prediction applies to small changes at a fully booked clinic.

The [numerical test](replication/pool_response/verify_pool_response.py) shows why the responses must be proportional and gives a [counterexample with separate pools](replication/pool_response/pool_results.json). If the groups imply different adjustments, at least one assumption fails. Agreement alone cannot establish pooling. The public studies above lack the two independent changes needed for this test.

## Reproduce a result

With Python 3.9 or later, run four public-data analyses offline from the repository root. The command uses only the standard library.

```sh
python replication/public_hearing_evidence/replicate.py
```

Check the [Minato result](replication/public_hearing_evidence/minato/results.csv) by hand. In 2022, 316 of 382 respondents reported professional contact and 208 reported no prior use. At least **316 + 208 − 382 = 142** belonged to both groups. The 2023 totals add at least 150, giving **292 / 419 = 69.69%** across the two years.

<details>
<summary><strong>Rebuild the charts and verify the model</strong> · Python 3.12</summary>

In a fresh virtual environment, run the commands below. Node.js enables an additional check of the browser calculator against Python across 1,377 parameter combinations and all 228 equal-budget scenarios.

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

**Ryan** is the name I use here. The November 2026 manuscript and formal citations use my name **Rhibull Tang**. I used AI assistance for repository recovery, software refactoring, numerical checks, the simulator, illustrations and documentation.

Appendix N links to the original [v1.5.0 code and data](https://github.com/EcstaticMurdockal/access-is-not-use/tree/v1.5.0). This edition includes the [PDF](paper/access-is-not-use.pdf) and [LaTeX source](paper/access-is-not-use.tex). See [citation metadata](CITATION.cff).

**License** · The [MIT License](LICENSE) covers original code only. The paper, figures, data and third-party materials have [separate terms](REUSE.md).
