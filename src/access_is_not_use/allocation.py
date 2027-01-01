"""Allocation over new buyers, incumbent users and device-age cohorts."""

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .equilibrium import _BALANCE_RTOL, _at_entry, _solve_intensity

Vector = NDArray[np.float64]


def _vectors(*values: ArrayLike) -> tuple[Vector, ...]:
    """Require conformable nonnegative vectors, without implicit broadcasting."""
    arrays = tuple(np.asarray(x, dtype=float) for x in values)
    if not all(x.ndim == 1 and x.size and x.shape == arrays[0].shape for x in arrays):
        raise ValueError("expected nonempty one-dimensional vectors of equal length")
    if any(not np.isfinite(x).all() or np.any(x < 0) for x in arrays):
        raise ValueError("vector inputs must be finite and nonnegative")
    return arrays


def stock_flow(
    s: float = .05, K: float = .3, incumbent: float = .25,
    wA: float = 1., wL: float = .3, m: float = .5, p: float = .5,
    exit_rate: float = .1, persist: float = .8, incumbent_mean_value: float = .7,
) -> dict[str, float | None]:
    """Solve the quasi-static adoption problem with a given stock of users.

    At full coverage (s = p), dAds and dhds are slopes from below. At the
    zero-adoption entry threshold both subsidy and capacity slopes are from above.
    """
    if not all(map(math.isfinite, (
        s, K, incumbent, wA, wL, m, p, exit_rate, persist, incumbent_mean_value,
    ))):
        raise ValueError("stock-flow primitives must be finite")
    if min(K, wA, m, p) <= 0 or min(incumbent, wL, exit_rate, persist, incumbent_mean_value) < 0:
        raise ValueError("stock-flow primitives outside the maintained domain")
    if exit_rate > 1 or persist > 1:
        raise ValueError("transition probabilities must not exceed one")
    # q(h) approaches one. If new users never enter, only the weighted
    # incumbent stock can support a positive load.
    if p - s >= 1 and wL * incumbent == 0:
        raise ValueError("no finite positive-load stock-flow equilibrium")

    def at(h: float) -> tuple[float, float, float]:
        q = .4 - .6 * np.expm1(-h)
        t = min(1., max(0., (p - s) / q))
        return q, t, m * (1 - t)

    h = _solve_intensity(K, lambda z: wA * at(z)[2] + wL * incumbent)
    q, t, adoption = at(h)
    qp = .6 * np.exp(-h)
    net = p - s
    entry = _at_entry(net, q, qp, h, 1.) and abs(h * wL * incumbent - K) <= _BALANCE_RTOL * K
    if entry:
        t, adoption = 1., 0.
    D = wA * adoption + wL * incumbent
    active = 0 <= net < q or entry
    direct = m / q if active else 0.
    response = direct * t * qp
    denominator = D + h * wA * response
    dhds = -h * wA * direct / denominator
    S = (m * (1 - t * t) / 2 + incumbent * incumbent_mean_value) * qp
    return dict(
        A=adoption, L=incumbent, h=h, D=D, dhds=dhds, dAds=direct + response * dhds,
        dhdK=1 / denominator, C_A=h * wA * S / D,
        L_next=(1 - exit_rate) * incumbent + persist * adoption,
        phase_weight_ratio=wA / wL if wL > 0 else None,
    )


def device_age_aggregation(
    first_entry: float = .08, stock: ArrayLike = (.24, .20, .16, .12),
    refit: ArrayLike = (.01, .03, .08, .35), exit_rate: ArrayLike = (.03, .04, .05, .08),
    w_first: float = 1.15, w_refit: float = 1.25, w_maint: ArrayLike = (.45, .35, .28, .22),
    retain_first: float = .85, retain_refit: float = .90,
) -> dict[str, float | Vector | None]:
    """Aggregate fittings and maintenance without double-counting refitted users."""
    stock, refit, exit_rate, w_maint = _vectors(stock, refit, exit_rate, w_maint)
    scalars = (first_entry, w_first, w_refit, retain_first, retain_refit)
    if not all(map(math.isfinite, scalars)) or min(scalars) < 0:
        raise ValueError("device-age inputs must be finite and nonnegative")
    if np.any(refit + exit_rate > 1) or retain_first > 1 or retain_refit > 1:
        raise ValueError("transition probabilities lie outside the maintained domain")

    replacement = float(refit @ stock)
    maintenance_stock = (1 - refit) * stock
    fitting_load = w_first * first_entry + w_refit * replacement
    maintenance_load = float(w_maint @ maintenance_stock)
    direct_load = fitting_load + maintenance_load
    fittings = first_entry + replacement
    active = float(maintenance_stock.sum())
    wA = fitting_load / fittings if fittings else None
    wL = maintenance_load / active if active else None
    aggregate = (wA or 0.) * fittings + (wL or 0.) * active

    survivors = (1 - exit_rate - refit) * stock
    next_by_age = np.zeros_like(stock)
    next_by_age[0] = retain_first * first_entry + retain_refit * replacement
    next_by_age[1:] = survivors[:-1]
    # The oldest class is open-ended. With one class, entrants and survivors share it.
    next_by_age[-1] += survivors[-1]
    return dict(
        first_entry=first_entry, replacement_flow=replacement,
        maintenance_stock=active, w_first=w_first, w_refit=w_refit,
        aggregate_wA=wA, aggregate_wL=wL, direct_load=direct_load,
        aggregate_load=aggregate, aggregation_identity_error=abs(direct_load - aggregate),
        next_stock_by_age=next_by_age,
    )
