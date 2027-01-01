"""Illustrative service and device policies under a capacity constraint."""

import math

import numpy as np
from numpy.typing import ArrayLike
from scipy.special import expit

from .allocation import Vector, _vectors


def policy_tools(
    sR: float = .2, IR: float = 0., capacity0: float = .30, n: ArrayLike = (.30, .25),
    request0: ArrayLike = (1., .50), elasticity: ArrayLike = (.60, .60),
) -> dict[str, float | Vector]:
    """Requested versus delivered support under proportional fulfilment.

    IR is an increment. It can be negative, including during differentiation,
    as long as both the initial and final capacity remain nonnegative.
    """
    n, request0, elasticity = _vectors(n, request0, elasticity)
    K = capacity0 + IR
    if not all(map(math.isfinite, (sR, IR, capacity0, K))) or min(capacity0, K) < 0:
        raise ValueError("policy inputs must be finite and capacity nonnegative")
    with np.errstate(over="raise", invalid="raise"):
        d = request0 * np.exp(elasticity * sR)
        R = float(n @ d)
    mu = min(1., K / R) if R > 0 else 1.
    y = mu * d
    Y = float(n @ y)
    return dict(d=d, R=R, K=K, mu=mu, y=y, Y=Y, unmet=R - Y, service_subsidy_spending=sR * Y)


def device_policy_episode_flows(
    s_first: float = .10, s_replace: float = .12, capacity: float = .30,
    first_mass: float = .24, first_index: float = -.8, first_slope: float = 2.,
    stock: ArrayLike = (.24, .20, .16, .12),
    base_refit: ArrayLike = (.01, .03, .08, .35), refit_slope: float = 1.4,
    request_first: float = 1.15, request_refit: float = 1.25,
    request_maint: ArrayLike = (.45, .35, .28, .22),
) -> dict[str, float | Vector]:
    """An incumbent switching to refitting gives up routine maintenance.

    Thus the incremental request is d_R - d_L. The smooth entry and refit
    curves here are illustrative, with separate subsidies at the two margins.
    """
    stock, base_refit, request_maint = _vectors(stock, base_refit, request_maint)
    if not all(map(math.isfinite, (
        s_first, s_replace, capacity, first_mass, first_index,
        first_slope, refit_slope, request_first, request_refit,
    ))):
        raise ValueError("episode parameters must be finite")
    if min(capacity, first_mass, request_first, request_refit) < 0:
        raise ValueError("capacity, population and requested support must be nonnegative")
    if np.any(base_refit <= 0) or np.any(base_refit >= 1):
        raise ValueError("baseline refit probabilities must be strictly between zero and one")

    first_rate = expit(first_index + first_slope * s_first)
    first_entry = first_mass * first_rate
    dfirst = first_mass * first_slope * first_rate * (1 - first_rate)
    rho = expit(np.log(base_refit / (1 - base_refit)) + refit_slope * s_replace)
    drho = refit_slope * rho * (1 - rho)
    replacement = float(stock @ rho)
    maintenance = (1 - rho) * stock
    requested = (
        request_first * first_entry + request_refit * replacement
        + float(request_maint @ maintenance)
    )
    return dict(
        first_entry=first_entry, replacement_flow=replacement,
        maintenance_stock=float(maintenance.sum()), requested=requested,
        delivered=min(requested, capacity),
        device_spending=s_first * first_entry + s_replace * replacement,
        drequested_first=request_first * dfirst,
        drequested_replace=float(((request_refit - request_maint) * stock) @ drho),
        dspending_first=first_entry + s_first * dfirst,
        dspending_replace=replacement + s_replace * float(stock @ drho),
        refit_hazards=rho,
    )
