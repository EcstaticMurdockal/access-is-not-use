"""Numerical checks for the equilibrium, accounting identities and policy returns.

These functions do not write files. A failed comparison raises an exception
even when the interpreter disables assert statements.
"""

from collections.abc import Callable
import math

import numpy as np

from .adoption import baseline, capped_benchmark
from .allocation import device_age_aggregation, stock_flow
from .equilibrium import EquilibriumResult, group
from .policy import device_policy_episode_flows, policy_tools
from .welfare import use_benefit, use_benefit_externality

STEP = 1e-6


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise ArithmeticError(message)


def _largest(*errors: float) -> float:
    """Do not allow max() to hide a NaN behind a finite comparison."""
    _check(all(map(math.isfinite, errors)), "nonfinite derivative error")
    return max(map(abs, errors))


def _difference(plus, minus, key: str, step: float = STEP):
    return (plus[key] - minus[key]) / (2 * step)


def _shift(s, j, step):
    plus, minus = s.copy(), s.copy()
    plus[j] += step
    minus[j] -= step
    return plus, minus


def group_random_stress_check(
    attempts: int = 1000, seed: int = 20261123, eps: float = STEP,
    *, solver: Callable[..., EquilibriumResult] = group,
) -> dict[str, int | float]:
    """Check both columns of Proposition 3 at interior cutoffs.

    All draws have feasible prices and weights. Only genuine corners are
    skipped. The reference seed gives 893 interior cases out of 1,000, so
    require at least half the draws to complete both central differences.
    """
    if not isinstance(attempts, (int, np.integer)) or attempts < 1:
        raise ValueError("attempts must be a positive integer")
    if not math.isfinite(eps) or eps <= 0:
        raise ValueError("central difference step must be positive and finite")

    rng = np.random.default_rng(seed)
    tested, worst = 0, 0.
    for _ in range(attempts):
        options = dict(
            wL=float(rng.uniform(.01, 2.5)),
            need=tuple(rng.uniform(.25, 3., 2)),
            K=float(rng.uniform(.08, .7)),
        )
        s = rng.uniform(0, .18, 2)
        result = solver(s=s, **options)
        n = result["n"]
        _check(np.isfinite(n).all() and np.all((0 <= n) & (n <= .5)), "invalid adoption")
        if np.any(n < 1e-5) or np.any(n > .5 - 1e-5):
            continue
        for j in range(2):
            plus, minus = _shift(s, j, eps)
            forward, backward = solver(s=plus, **options), solver(s=minus, **options)
            slope = _difference(forward, backward, "n", eps)
            error = np.max(np.abs(slope - result["dns"][:, j]))
            worst = _largest(worst, error)
            _check(error <= 2e-6, f"derivative error {error} in subsidy column {j}")
        tested += 1
    _check(2 * tested >= attempts, f"insufficient interior coverage ({tested}/{attempts})")
    return dict(
        seed=seed, attempts=attempts, interior_cases=tested,
        skipped_corner_or_infeasible=attempts - tested, failures=0, worst_absolute_error=worst,
    )


def _group_derivatives(weight, need=(1., 1.)):
    options = dict(wL=weight, need=need)
    s = np.array([.05, .07])
    z = group(s, **options)
    errors = []
    for j in range(2):
        plus, minus = _shift(s, j, STEP)
        p, m = group(plus, **options), group(minus, **options)
        errors.append(_difference(p, m, "W") - z["Ws"][j])
        errors.extend(_difference(p, m, "n") - z["dns"][:, j])
    p, m = group(s, K=.300001, **options), group(s, K=.299999, **options)
    errors.append(_difference(p, m, "W") - z["Wx"])
    return z, _largest(*errors)


def _groups(unequal_need):
    rows, ratios = [], []
    worst = 0.
    for weight in (0., .2, 1.):
        r = group(wL=weight)
        rows.append(dict(
            w_L=weight, n_L=r["n"][0], n_H=r["n"][1], h=r["h"],
            C_L=r["C"][0], C_H=r["C"][1], W_sL=r["Ws"][0], W_sH=r["Ws"][1],
            W_x=r["Wx"], dnH_dsL=r["dns"][1, 0],
        ))
        _check(np.all(np.diag(r["dns"]) > 0), "own subsidy response must be positive")
        _, error = _group_derivatives(weight)
        worst = _largest(worst, error)
        if weight:
            z, error = _group_derivatives(weight, unequal_need)
            worst = _largest(worst, error)
            ratio = z["C"][0] / z["C"][1]
            _check(abs(ratio - weight) < 1e-12, "unequal-need allocation ratio")
            ratios.append(dict(w_L=weight, C_L_over_C_H=ratio, absolute_error=abs(ratio - weight)))
    _check(abs(rows[0]["dnH_dsL"]) < 1e-12 and rows[1]["dnH_dsL"] < 0, "cross-group spillover")
    return rows, ratios, worst


def _stock():
    sf = stock_flow()
    p, m = stock_flow(s=.05 + STEP), stock_flow(s=.05 - STEP)
    kp, km = stock_flow(K=.3 + STEP), stock_flow(K=.3 - STEP)
    error = _largest(
        _difference(p, m, "h") - sf["dhds"],
        _difference(p, m, "A") - sf["dAds"],
        _difference(kp, km, "h") - sf["dhdK"],
    )
    return sf, error


def _age_checks():
    # The aggregation identity holds for either ordering of episode weights.
    high, low = device_age_aggregation(), device_age_aggregation(w_refit=.80)
    for z in (high, low):
        _check(z["aggregation_identity_error"] < 1e-12, "device age load mismatch")
        _check(z["replacement_flow"] > 0 and z["maintenance_stock"] > 0, "missing cohort")
    _check(high["w_refit"] > high["w_first"] and low["w_refit"] < low["w_first"], "refit weights")
    return dict(refit_weight_above_first=high, refit_weight_below_first=low)


def _service_policy():
    binding = policy_tools()
    p, m = policy_tools(sR=.2 + STEP), policy_tools(sR=.2 - STEP)
    dR = _difference(p, m, "R")
    dY = _difference(p, m, "Y")
    dy = _difference(p, m, "y")
    capacity = _difference(policy_tools(IR=STEP), policy_tools(IR=-STEP), "Y")
    _check(binding["R"] > binding["K"] and dR > 0, "request response at binding capacity")
    _check(_largest(dY, *dy, capacity - 1.) < 1e-9, "binding service response")

    slack = policy_tools(capacity0=1.)
    p, m = policy_tools(sR=.2 + STEP, capacity0=1.), policy_tools(sR=.2 - STEP, capacity0=1.)
    response = _difference(p, m, "Y")
    _check(slack["R"] < slack["K"] and response > 0, "slack service response")
    return dict(
        binding=binding, dR_dsR=dR, dY_dsR=dY, dy_dsR=dy, dY_dIR=capacity,
        slack=slack, dY_dsR_slack=response,
    )


def _episode_policy():
    levels = device_policy_episode_flows()
    fd = {}
    for field, name in (("requested", "requested"), ("device_spending", "spending"),
                        ("delivered", "delivered")):
        for margin, value in (("first", .10), ("replace", .12)):
            key = f"s_{margin}"
            p = device_policy_episode_flows(**{key: value + STEP})
            m = device_policy_episode_flows(**{key: value - STEP})
            fd[f"d{name}_{margin}"] = _difference(p, m, field)

    error = _largest(*(fd[k] - levels[k] for k in fd if k in levels))
    _check(error < 1e-9 and levels["requested"] > .30, "episode derivative check")
    _check(_largest(fd["ddelivered_first"], fd["ddelivered_replace"]) < 1e-9, "binding delivery")
    _check(fd["dspending_first"] > levels["first_entry"], "first fitting spending")
    _check(fd["dspending_replace"] > levels["replacement_flow"], "refitting spending")
    return dict(levels=levels, finite_difference=fd, finite_difference_error=error)


def _use_channels():
    z = use_benefit()
    p, m = use_benefit(z["upsilon"] + STEP), use_benefit(z["upsilon"] - STEP)
    fd = _difference(p, m, "q")
    error = abs(fd - z["analytical_derivative"])
    _check(error < 1e-9 and min(z["use_component"], z["conditional_benefit_component"]) > 0,
           "use decomposition")
    decomposition = dict(**z, finite_difference_derivative=fd, absolute_error=error)

    z = use_benefit_externality()
    p, m = use_benefit_externality(z["h"] + STEP), use_benefit_externality(z["h"] - STEP)
    fd = z["h"] * z["entrant_weight"] / z["D"] * _difference(p, m, "aggregate_value")
    error = abs(fd - z["total_externality"])
    _check(error < 1e-9 and min(z["use_channel"], z["conditional_benefit_channel"]) > 0,
           "use externality")
    return decomposition, dict(**z, finite_difference_externality=fd, absolute_error=error)


def _capacity_regimes():
    slack, binding = capped_benchmark(), capped_benchmark(K=.3)
    p, m = capped_benchmark(s=STEP), capped_benchmark(s=-STEP)
    dN, dh = _difference(p, m, "N"), _difference(p, m, "h")
    dK = _difference(capped_benchmark(K=.8 + STEP), capped_benchmark(K=.8 - STEP), "N")
    _check(slack["regime"] == "slack" and binding["regime"] == "binding", "capacity regimes")
    _check(abs(dN - 1 / 1.2) < 1e-8 and _largest(dh, dK) < 1e-9, "slack responses")

    # At the kink compare directional derivatives separately.
    K = slack["N"] * slack["hbar"]
    boundary = capped_benchmark(K=K)
    h = boundary["h"]
    derivatives = dict(
        dh_ds_left=(h - capped_benchmark(s=-STEP, K=K)["h"]) / STEP,
        dh_ds_right=(capped_benchmark(s=STEP, K=K)["h"] - h) / STEP,
        dh_dK_left=(h - capped_benchmark(K=K - STEP)["h"]) / STEP,
        dh_dK_right=(capped_benchmark(K=K + STEP)["h"] - h) / STEP,
    )
    _check(boundary["regime"] == "boundary", "capacity boundary")
    _check(_largest(derivatives["dh_ds_left"], derivatives["dh_dK_right"]) < 1e-8,
           "slack side of capacity boundary")
    _check(derivatives["dh_ds_right"] < 0 < derivatives["dh_dK_left"],
           "binding side of capacity boundary")
    return dict(
        slack=slack, binding=binding, slack_dN_ds=dN, slack_dh_ds=dh, slack_dN_dK=dK,
        boundary=boundary, boundary_directional=derivatives,
    )


def _targeted_subsidy():
    """Check financing and the first-order budget-neutral direction from H to L."""
    s = np.array([.05, .07])
    z = group(s)
    expenditure, value = np.empty(2), np.empty(2)
    for j in range(2):
        plus, minus = _shift(s, j, STEP)
        p, m = group(plus), group(minus)
        expenditure[j] = _difference(p, m, "E")
        value[j] = _difference(p, m, "V")
    error = _largest(*(expenditure - z["Es"]), *(value - z["Vs"]))
    _check(error < 1e-8 and np.all(z["Es"] > 0), "targeted subsidy derivatives")
    dsH = -z["Es"][0] / z["Es"][1]
    direct = z["Vs"][0] + z["Vs"][1] * dsH
    ratio = z["Es"][0] * (z["Gamma"][0] - z["Gamma"][1])
    _check(abs(direct - ratio) < 1e-12, "budget-neutral reallocation")
    return dict(
        s=s, w_L=.2, n=z["n"], Es=z["Es"], Vs=z["Vs"], Ws=z["Ws"], Gamma=z["Gamma"],
        net_ratio=z["Ws"] / z["Es"], finite_difference_E=expenditure,
        finite_difference_V=value, finite_difference_error=error,
        budget_neutral_direction=[1., dsH], reallocation_direct=direct,
        reallocation_ratio=ratio, reallocation_identity_error=abs(direct - ratio),
    )


def build_report() -> dict:
    """Run all numerical audits and return the results in the archive's field order."""
    start, end = baseline(), baseline(.49)
    unequal = (.6, 1.4)
    rows, ratios, group_error = _groups(unequal)
    stock, stock_error = _stock()
    worst = _largest(group_error, stock_error)
    _check(worst < 1e-7, "finite difference error exceeds tolerance")
    decomposition, externality = _use_channels()
    return dict(
        baseline=start,
        adoption_change=end["N"] / start["N"] - 1,
        intensity_change=end["h"] / start["h"] - 1,
        max_finite_difference_error=worst,
        unequal_requirement_check=unequal,
        need_allocation_ratio_checks=ratios,
        group_random_stress_check=group_random_stress_check(),
        stock_flow_check=stock,
        stock_flow_finite_difference_error=stock_error,
        device_age_aggregation_checks=_age_checks(),
        policy_tools_check=_service_policy(),
        device_policy_episode_check=_episode_policy(),
        use_benefit_decomposition_check=decomposition,
        use_benefit_externality_check=externality,
        capacity_regime_check=_capacity_regimes(),
        targeted_subsidy_check=_targeted_subsidy(),
        group_results=rows,
    )
