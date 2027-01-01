<div align="center">

# Access Is Not Use

### Device Subsidies and Aftercare Capacity in Hearing-Aid Provision

**Ryan** · Shenzhen Middle School · November 2026

[**Read the paper**](paper/access-is-not-use.pdf) &nbsp; / &nbsp; [Model](verify_models.py) &nbsp; / &nbsp; [Public evidence](replication/public_hearing_evidence) &nbsp; / &nbsp; [Replication guide](REPLICATION.md) &nbsp; / &nbsp; [Citation](CITATION.cff)

</div>

## Who gives up the next appointment?

A hearing aid subsidy brings a new patient to a fully booked clinic. The patient needs an adjustment. Whose follow-up time will the clinic use?

The paper studies how device subsidies and clinical capacity interact when new buyers and existing users rely on the same staff. **Two clinics can provide identical care today and distribute the cost of an extra fitting very differently tomorrow.**

In the model, group H receives five times as much time per patient as group L under the clinic’s allocation rule. Both groups have the same reference care requirement. Holding the rest of the caseload fixed, one additional H buyer draws **11.60 minutes** from existing patients under either booking rule.

[![A shared pool costs L patients 1.82 minutes and H patients 9.78 minutes. With reserved slots, H patients give up all 11.60 minutes. Total private loss rises from 0.2628 to 0.2844 model units.](docs/aftercare.svg)](replication/model_checks/policy_incidence.json)

Reserving appointments by group protects L patients. It also shifts the entire loss to H patients, who value the next minute more in this example. **The same 11.60 minutes now cost patients more.** The conversion to minutes is illustrative.

[§§8.3–8.4 · Calculation](replication/model_checks/policy_incidence.py) · [Numerical results](replication/model_checks/policy_incidence.json) · [Rebuild the figure](docs/aftercare.py)

## How aftercare shapes adoption

A subsidy reduces the price a buyer pays. More buyers share the available clinic time, and the support each buyer expects affects whether buying an aid is worthwhile. Funding extra appointments changes that decision too.

[![The model links the net device price, adoption, shared clinical capacity and benefit from care. Expected benefit feeds back into the purchase decision.](figures/model_mechanism_illustrated.png)](figures/model_mechanism_illustrated.pdf)

In the one-group benchmark, raising the subsidy from 0 to 0.49 on a device priced at 0.50 increases adoption by **52.02%** and reduces support per adopter by **34.22%**. These figures describe a simulation with fixed capacity. They tell us how the clinic divides its time, leaving actual hours of device use unmeasured.

<details>
<summary><strong>View the fixed-capacity benchmark</strong> · §8.1, Figure 5a–b</summary>

[![Adoption rises from 100 to 152.02 while support per adopter falls from 100 to 65.78. Both series are indexed to 100 at zero subsidy.](docs/benchmark.svg)](figures/benchmark_access_support_tradeoff.pdf)

[Original figure](figures/benchmark_access_support_tradeoff.pdf) · [Rebuild the indexed chart](docs/benchmark.py)

</details>

## What the evidence establishes

| Setting | Observed result | Limit of inference |
|:--|:--|:--|
| [France · Purchase histories](replication/public_hearing_evidence/france) | Buyers with no hearing-aid claim in the previous eight years accounted for about **87%** of net purchaser growth outside the low-income CSS scheme in 2018–21. | An eight-year gap can also precede a replacement. |
| [Tokyo · Minato City survey](replication/public_hearing_evidence/minato) | At least **292 of 419** respondents reporting no prior use also reported professional contact after a subsidized purchase in FY2022–23. | Separate totals give a lower bound on overlap. Visit length is unknown. |
| [United States · Screening trial](replication/public_hearing_evidence/peer) | The combined-screening arm recorded **21 more audiology visits per 100 survivors** over one year than the usual-care arm. | The trial randomized screening. It did not measure care displaced from existing patients. |

The missing comparison is how much follow-up those same existing patients would have received without the extra fitting. The paper therefore examines [when the policy ranking changes](replication/model_checks/ranking_bounds.json) as the assumed value of displaced care varies.

## Reproduce a result

From the repository root, run the following command with Python 3.9 or later. It rebuilds four public-data analyses offline using only the standard library.

```sh
python replication/public_hearing_evidence/replicate.py
```

In the [Minato table](replication/public_hearing_evidence/minato/results.csv), 316 of 382 respondents in 2022 reported professional contact and 208 reported no prior use. At least **316 + 208 − 382 = 142** must belong to both groups. The 2023 totals add at least 150 more. Across the two years, the lower bound is **292 / 419 = 69.69%**.

<details>
<summary><strong>Run the model, tests and full offline baseline</strong> · Python 3.12</summary>

In a fresh virtual environment, run these commands from the repository root.

```sh
python -m pip install -r requirements-tested.txt
python -m unittest discover -s tests -v
python reproduce_all.py --analysis-only
```

A successful run verifies 86 inputs and completes 11 stages. The [replication guide](REPLICATION.md) lists expected estimates, optional downloads and paper build instructions.

</details>

## Research files

| Paper | Computation | Results |
|:--|:--|:--|
| §§3–5 · Adoption and capacity | [Equilibrium solver](verify_models.py) | [Baseline and two groups](verification_results.json) |
| §6 · Shared and reserved appointments | [Booking rules](research_audit_20261124/reserved_capacity.py) | [Five allocation rules](research_audit_20261124/reserved_capacity_results.json) |
| §8 · Policy returns per public dollar | [Equal-budget comparison](replication/model_checks/policy_incidence.py) | [Benefits and costs](replication/model_checks/policy_incidence.json) |
| §8 · Sensitivity to valuation | [Ranking bounds](replication/model_checks/ranking_bounds.py) | [Sensitivity results](replication/model_checks/ranking_bounds.json) |
| Appendix L · Numerical validation | [Regression tests](tests) | [Distribution checks](research_audit_20261124/distribution_stress_results.json) |

[All results](RESULTS_MAP.csv) · [Input sources and checksums](data_provenance.json) · [Version history](docs/versions.md) · [v1.5.0 snapshot cited in Appendix N](https://github.com/EcstaticMurdockal/access-is-not-use/tree/v1.5.0)

---

[Manuscript PDF](paper/access-is-not-use.pdf) · [LaTeX source](paper/access-is-not-use.tex) · [Formal citation](CITATION.cff)
