# Release history

## v1.7.0

- Return the feasible left subsidy derivative at full coverage and the right response at entry. Test purchase, spending, capacity and welfare responses, including cross-group effects.
- Compare device subsidies for L and H with capacity expansion under one budget. Check all 76 spending levels against Python and export the comparison as CSV.
- Add a mobile reader for the original model diagram. Explain the matched schedules, device replacements, shared-pool test and cost sensitivity on the project page.
- Test the installed package on Python 3.10 and 3.13 alongside the Python 3.12 replication run. Exercise the simulator controls, responsive tables and downloads in Chrome.
- Keep the v1.6.0 paper, original figures and historical data snapshot intact. Release original code under [MIT](LICENSE) and document the [separate terms for research materials](REUSE.md).

## v1.6.0

- Separate the equilibrium, adoption, allocation, policy, welfare and validation code into a typed Python package. Preserve the original model and runner entry points.
- Reject nonfinite parameters and impossible service totals. Require complete two-sided checks and a minimum share of eligible draws in the seeded derivative audit.
- Rebuild the baseline and extended runs in independent directories. Check inputs and reference data by digest and compare numerical outputs with documented tolerances or exact bytes.
- Organize the survey data, robustness checks, figure scripts and reference results. Update LaTeX input paths while preserving the manuscript text and v1.5.0 citation. Refresh bibliography destinations for relocated attachments. See [source access notes](docs/sources.md).
- Add the interactive two-group calculator, independent numerical tests, policy and claims charts, and two illustrations. Extend CI to cover the policy bounds and the common-pool prediction.

## v1.5.1

Adds the manuscript and source, a normalized benchmark plot, a replication guide and a Python 3.12 development container. The two-group solver evaluates trial demand with scalars and checks its capacity residual. The offline runner executes the model once and records input verification. The prior script name remains available. The archived data, model assumptions and reported numerical results are unchanged.

## v1.5.0

Adds reproducible analyses of professional consultation after a subsidized purchase in Tokyo, purchase histories in France, US audiology visits and guided rehabilitation for existing Swedish users. Two additional checks cover Korean use surveys and NHS fitting versus pathway counts. Each result includes a cited public input and an offline rebuilding command. These sources leave the subsidy effect on a clinic’s existing patients’ follow-up unidentified.

## v1.4.0

Publishes the finals numerical pipeline, including supporting trial analyses, policy and service-pool checks, and the open-ended device-age calculation. The I-PLAN table now reports the plan contrasts by reminder assignment. The welfare bounds include sensitivity to the external-benefit weight. The editable Figure 1 labels clinical service requirements. The Korean module distinguishes the 2015 benefit reference amount from individual payments.

## v1.3.1

Generate complete 13-specification and key-contrast tables directly from audited JSON. Numerical estimates are unchanged.

## v1.3.0

Adds 240 NHANES influence refits and weight-concentration diagnostics. Records every deletion result without significance-based selection. Inputs, primary estimates and figures remain unchanged.

## v1.2.0

Adds local subsidy-linked supply-response checks and generated results. Verifies the capacity-response threshold that offsets cross-group dilution. All empirical inputs and the existing figures are unchanged. No provider optimization or additional welfare ranking is claimed.

## v1.1.0

Adds matched-baseline shared versus reserved capacity analysis, its analytical derivative checks and result table. HSP figure code now reads the supplied CSV as its single data source. Result mappings use semantic names rather than changing figure numbers. The public repository remains code and data only.

## v1.0.0

Initial code and data replication release.
