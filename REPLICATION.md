# Replication guide

[Paper](paper/access-is-not-use.pdf) · [Overview](README.md) · [Results index](RESULTS_MAP.csv) · [Input ledger](data/provenance.json)

The paper cites the [v1.5.0 snapshot](https://github.com/EcstaticMurdockal/access-is-not-use/tree/v1.5.0). The [version index](docs/versions.md) records the original release dates and corresponding commits. The main branch includes the paper and subsequent numerical checks.

The working tree includes the published inputs for the offline analyses and the reference outputs. Run from the repository root. The two pipeline commands build in a fresh `reproduction_run/run-*/work/` directory. The runner excludes all compared reference outputs when preparing the work tree. See `reproduction_run/report.json` for the latest directory, step timings and status. Pass `--output-dir PATH` to put runs elsewhere. Individual study scripts still write beside their own inputs. Run those on a clean copy. Use Python 3.12 without optimization flags so that numerical assertions run.

## Choose a run

| Scope | Command | Requirements |
|---|---|---|
| Four studies of purchase and aftercare | `python replication/public_hearing_evidence/replicate.py` | Python 3.9+, offline |
| Six studies including Korea and England | `python replication/public_hearing_evidence/replicate.py --extended` | Above plus xlrd |
| Core model only | `python verify_models.py` | NumPy and SciPy |
| Offline baseline, including NHANES and NHS | `python reproduce_all.py --analysis-only` | [Tested versions](requirements-tested.txt) |
| Extended numerical pipeline | `python run_finals_replication.py` | [Full requirements](requirements-finals.txt), network, Poppler pdftotext |
| README welfare and claims graphs | `python docs/graphs.py` | Python 3.12 standard library, archived results |
| Browser simulator | [Run online](https://ecstaticmurdockal.github.io/access-is-not-use/) or open [simulator.html](docs/simulator.html) locally | Standalone file. Install Node.js to include its numerical tests. |
| Equal budgets | [Compare three policies](https://ecstaticmurdockal.github.io/access-is-not-use/#compare) | 76 budgets, 228 scenarios. See the [method](docs/guide.md#compare-equal-budgets). |
| README booking comparison | `python docs/aftercare.py` | Python 3.9+, supplied [policy results](replication/model_checks/policy_incidence.json) |
| README benchmark | `python docs/benchmark.py` | NumPy and SciPy |

For local setup, create a virtual environment with `python -m venv .venv`. Activate with `source .venv/bin/activate` on macOS or Linux, or `.venv\Scripts\Activate.ps1` in PowerShell. Install the dependencies for the chosen run with `python -m pip install -r requirements-tested.txt` or `python -m pip install -r requirements-finals.txt`. The [development container](.devcontainer/devcontainer.json) sets up the baseline dependencies and runs the unit tests.

## Check the release

Run `python scripts/check_archive.py` before regenerating any tracked files. This checks the SHA-256 manifest, Markdown paths, SVG references, manuscript inputs and its historical snapshot and source-note links. It requires Poppler. The [overview](README.md) uses original vector illustrations and [data-driven SVG charts](docs/graphs.py). The printed manuscript retains its original figures. The [project guide](docs/guide.md) includes a typed Python example.

## Interface checks

For the optional browser test install `playwright==1.56.0` in your virtual environment. Use an installed Chrome or Chromium, or run `python -m playwright install chromium`. Run `python scripts/check_interface.py` to exercise both CSV exports, resets and the budget slider at four viewport widths. This check needs no external data. The [model guide](docs/guide.md#read-a-boundary-response) documents how to read one-sided responses at full coverage and entry.

## How the model is checked

In a binding shared pool, each group contributes its allocation weight times its number of adopters to caseload. The solver finds the service intensity that exhausts capacity. Trial evaluations use scalar demand for the two groups, then compute the response matrix at the solution. A residual check catches extremely small capacities. Cases with no feasible positive load produce an explicit error.

```sh
python -m unittest discover -s tests -v
python benchmarks/model_equilibrium.py
```

The [benchmark tests](tests/test_benchmark.py) cover small markets, zero demand and the local welfare threshold. The threshold field `eta_c` is defined for the initial subsidy at zero when `rho < 1`. Otherwise the solver returns `None`.

The two-group tests compare the optimized code with an independent vector implementation across 68 parameter choices, check archived derivatives, and exercise small capacities, corner solutions and invalid inputs. To compare timings with a trusted checkout of [v1.5.0](https://github.com/EcstaticMurdockal/access-is-not-use/tree/v1.5.0), pass `--reference ../access-is-not-use-v1.5.0/verify_models.py --repeat 5`. The benchmark times only the 1,000-case two-group derivative check. It alternates run order and verifies that the numerical summaries agree. The broader distribution check below uses a different seed and sample.

## Expected offline results

| Check | Expected result |
|---|---|
| Input verification | All 86 ledger entries match their SHA-256 digests |
| Runner | 11 successful stages, recorded in `reproduction_run/report.json` |
| NHANES | Primary sample 197, adjusted odds ratio 2.8162646562 within 1e−8 |
| NHS | 32 original workbooks yield a panel of 6,754 rows and 76 columns |
| Distribution stress test | 1,495 eligible cases among 1,500 draws, zero sign failures, seed 20261124 |
| Influence diagnostics | 197 participant deletions and 43 masked primary sampling unit exclusions |

The full command uses about 200 MB of additional public downloads from CMS, Census, PRICE and Jiang. The PRICE workbook stays in memory. The CMS and Census modules cache their raw inputs locally. The full runner compares the same 30 baseline files and six Medicare outputs. It verifies downloaded inputs before analysis. A changed source, unavailable publisher or failed analysis stops that run. For both runners, the default comparison requires identical schema, text labels and integer counts. Floating-point CSV or JSON fields allow absolute and relative tolerances of 1e−10. Numerical derivatives, solver error diagnostics and the finite-difference policy witnesses allow absolute differences up to 1e−8 because division by a small step amplifies roundoff. The underlying analytic and sign tests remain mandatory. TeX outputs require exact bytes. Use `--strict` for a byte comparison across the entire output inventory. The historical byte comparison expects the original Linux numerical environment. Differences in BLAS, operating system, serialization and fonts can affect exact bytes. Inspect a failure before interpreting a difference. The [clean reproduction notes](replication/clean_reproduction/README.md) describe historical checks, including the earlier duplicate solver invocation.

## Build the paper

The [94-page manuscript](paper/access-is-not-use.pdf) omits the competition cover. Its section and printed page numbers match the original. The editable [source](paper/access-is-not-use.tex) reads the PDF figures and table fragments in this repository. With a full TeX Live installation, run the following command three times from the root to settle references and the contents page.

```sh
pdflatex -no-shell-escape -halt-on-error -output-directory=paper paper/access-is-not-use.tex
```

## Supplementary analyses

The waiting-list and registration analyses and the booking checks run offline. From the archive root, run the scripts below with Python 3. The Lewisham PDF check requires Poppler's pdftotext. The parliamentary return is archived as HTML and requires only the Python standard library. Each module README identifies its source, population and unit. To regenerate the signed wait-gap figure, run the plot command in replication/uk_queues/README.md.

    python replication/uk_queues/reproduce.py
    python replication/london_queues/verify_lewisham_queues.py
    python replication/ni_audiology/reproduce.py
    python replication/korea_registration/standardize.py
    python replication/booking_release/check_appointment_release.py

The proof checks cover the constrained optimum, cross-group adoption, buyer surplus, one-sided capacity responses, individual use and benefit, and the open-ended device-age stock. The `targeted_buyer_surplus` result re-solves the market after small subsidy increases. In the three Appendix A.3 examples the adoption derivative is 5/12 throughout and the target group's surplus derivatives are -1/16, 0 and 1/16, per unit increase in the subsidy rate. Run the checks independently with the Python standard library. The baseline model runner also compares its actual age projections to the cohort ledger.

    python replication/model_checks/check_revision.py

The policy ranking bounds use the same two-group reference equilibrium. Run `python replication/model_checks/ranking_bounds.py` to rebuild `ranking_bounds.json` and `ranking_bounds_table.tex` in that directory. The script checks a ranking reversal by solving policy changes under two valuation distributions. The midpoint bid is a sensitivity assumption. At fixed cost and policy responses, changing the external-benefit weight from 0.50 to 0.40 changes the H lower bound from +0.048864 to −0.003505. The break-even value is stored under gaps.H.lower_bound_zero_eta in ranking_bounds.json. To reproduce the linked clinical-pool example, run `python replication/pool_response/verify_pool_response.py`. It prints the exact and numerical responses for additive and complementary care. The full runner saves them in `pool_results.json`.

To reproduce the equal-outlay comparison in the paper, run the following command from the archive root after installing the listed dependencies:

    python replication/model_checks/policy_incidence.py

This writes `policy_incidence.json`, `incumbent_valuation_table.tex` (panel A) and `policy_incidence_table.tex` (panel B) next to the script. The JSON field `lost_follow_up` reports displaced minutes by incumbent group, private values in model money per minute, and the components of net welfare per marginal dollar of the group-H subsidy. One effective unit is displayed as ten minutes for illustration. It compares two group subsidies, a purchase of clinical capacity, and a subsidy coupled with enough capacity to preserve support. The JSON also gives the distribution of losses under pooling and reservation, the break-even cost of capacity and the break-even welfare weight. All values are illustrative. The checks independently re-solve each policy for the same small positive budgets.


The clean-run record and verification scripts are in `replication/clean_reproduction/`. Its dated validation record documents the audited baseline and Medicare outputs and the source download checks. The additional trial analyses use the external studies' randomized assignments. The Norwegian analysis uses published coefficients. HSP series are transcribed.

## Match paper notation to output fields

In `results/reference/verification_results.json`, the row of `group_results` with `w_L = 0.2` is the worked two-group example. The eligible population is normalized to one, `w_H = 1`, and `K = 0.3`. Add `n_L` and `n_H` to recover total adoption (0.421). Weight them by `w_L` and `w_H` before adding to obtain load (0.259). The output `h` is service per load unit (1.160). Multiplying it by the corresponding group weight gives service per adopter (0.232 and 1.160). These are rounded illustrative model outputs.

| Output fields | Interpretation |
| --- | --- |
| `C_L` and `C_H` in each `group_results` row | Loss of gross benefit across existing users per additional entrant from the indicated group, holding capacity and the other group mass fixed. |
| `W_sL` and `W_sH` in each `group_results` row | Marginal welfare per unit increase in the specified group subsidy rate. A per-budget-dollar comparison also requires the marginal change in public outlay. |
| `device_policy_episode_check.levels.refit_hazards` | Age-specific refitting probabilities, written as σ in the paper. |
| `illustrative_units` in `replication/booking_release/checks.json` | `rostered` and `booked` are available time and time reserved for new users. `new_users` and `incumbents` are time delivered to the two cohorts. |

In this archive the final entry of `device_age_aggregation_checks` → `next_stock_by_age` includes survivors already in the open-ended class. In both four-bin examples, 0.1392 enter that class and 0.0684 remain there, for a total of 0.2076. The earlier v1.3.1 calculation recorded only the 0.1392 entering. This changes those two projected terminal values in `results/reference/verification_results.json`. The current-period allocation and empirical results are the same.

To check the shipped files against historical hashes, run the following command from the repository root. For an extended run, substitute the fresh work directory for `.` and prefix the CMS path with that directory. For pre-reorganization archives the command still accepts legacy paths. Omit the last flag for the historical base tag.

    python replication/clean_reproduction/verify_outputs.py --base . --cms replication/medicare_spillover_pilot --current-supplement

## Optional figure regeneration

`python reproduce_all.py` and `python reproduce_all.py --analysis-only` both run the baseline numerical analyses. To also regenerate programmatic figures, use:

```sh
python reproduce_all.py --figures
```

Figure regeneration requires licensed Arial, XeLaTeX, TikZ, standalone and fontspec. Arial must be discoverable by both Matplotlib and XeLaTeX; font files are not redistributed. The builder checks fonts before overwriting supplied plots. The mechanism diagram is rebuilt from tikz/model_mechanism_illustrated.tex. Its typeset PDF and a PNG preview are included.

The record in `validation/` describes the historical v1.1.0 numerical run. Dependency installation has not been independently tested in a new virtual environment on every operating system. For the subsequent same-host validation of the 11 programmatic baseline figures, see the records under `replication/clean_reproduction/`.



## Navigate the results

`RESULTS_MAP.csv` covers the 12 baseline figures and three additional figures in the finals manuscript (Medicare event study, school voucher trial and English wait distributions). It gives the source, output path and applicable command for each figure and computational result family. Static conceptual/evidence tables and proofs are authored in the manuscript with citations; they are not estimated outputs. The paper appendices contain proofs, empirical sensitivity, algorithms and replication instructions; consult the current paper for appendix numbering.

## Source data and limitations
NHANES P_DEMO, P_AUQ and P_AUX are public CDC 2017–March 2020 pre-pandemic data. Source URLs and SHA-256 hashes are in data/provenance.json. AUQ144=1 is less than ONE year since specialist testing; AUQ153=3 or4 means at least four hours/day. The five-year alternative uses AUQ144=1 or2. The primary OR is a selected-user cross-sectional association, not a service or congestion effect.

HSP CSVs are manual transcriptions of cited official statistics. The HSP plot reads the transcribed CSV directly; it is not an automated download from the official source. The package includes all 32 original NHS workbooks and their source-URL/hash manifest. replication/build_nhs_aqp_panel.py --offline reconstructs ccg_month_panel.csv before the diagnostic script runs. The reconstructed 6,754-row, 76-column CSV matched the earlier panel byte for byte. Provisional Monitor treatment dates remain disputed; reproducible outcomes do not validate treatment timing.

MANIFEST_SHA256.json lists the project files at release time, excluding the manifest and hosted workflow configuration; data/provenance.json identifies immutable inputs. Outputs may be overwritten by reproduction. PDF bytes can differ because of timestamps/font/rendering versions; numerical validation uses tolerances. The baseline calculations run offline with the supplied public inputs once dependencies are installed. The full numerical run uses the additional public inputs listed above. External articles cited in the paper are not all archived here.


## Scientific scope and reuse

The core model concerns a selected locally substitutable post-fitting support pool, `K = K^A`, not total health-system capacity. Institutional roles and separate task pools are described in the manuscript. Broader applications require the stated complementarity, congestion, allocation and valuation assumptions; they do not inherit hearing-aid estimates. NHANES associations, HSP administrative counts, and AQP diagnostics do not identify the complete congestion mechanism.

See [reuse terms](LICENSE.md) for project code, manuscript, figures and third-party materials. The input ledger records provenance and checksums. Third-party data retain their source terms.

For errors, open a GitHub issue with the release tag, command, Python/package versions, and the relevant non-sensitive error log. Do not upload credentials or private records.

## Matched-baseline institutional check (v1.3.1)

`replication/robustness/reserved_capacity.py` compares pooled support with group-reserved capacity. Group reservation shares are set once from the reference equilibrium and held fixed during subsidy perturbations. All five institutional rules have the same baseline adoption and delivered support. The code verifies the analytical response matrix, the resource identity, the pooled limit and the fully reserved limit. It writes CSV/JSON results and the generated table. Within-group congestion persists at full reservation. These are illustrative local comparative statics, not an estimated institutional effect.

## Local supply-response boundary

`replication/robustness/supply_response.py` holds the reference equilibrium fixed and varies the local response of capacity to a group subsidy. Contraction, partial expansion, exact offset and stronger expansion are checked using analytic, centered-difference and feasible right derivatives. This is a conditional comparative-static check, not an estimated supply function or welfare ranking.

## Influence diagnostics

`replication/robustness/nhanes_influence.py` refits the primary model after each participant deletion and each contributing masked-PSU exclusion (240 fits). Outputs include every deletion and survey-weight concentration. Deletion ranges are not confidence intervals; weights are not recalibrated. This check does not address unmeasured confounding or selection into current use.

## Exploratory policy-spillover extension

The [Medicare spillover pilot](replication/medicare_spillover_pilot/README.md) contains a separate public-data state-level DiD analysis and a Census insurance-coverage check. The full runner includes this module. The offline baseline command omits it. The primary utilization estimate is imprecise and indistinguishable from zero; this is not a validated hearing-aid congestion estimate. Source downloads, hashes, commands, all outcomes and diagnostics are provided.
