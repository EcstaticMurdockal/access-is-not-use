"""Decompose the benefit of support into use and benefit conditional on use."""

import math

import numpy as np


def use_benefit(upsilon: float = .8) -> dict[str, float]:
    """The smooth extension to either side of zero supports central differences."""
    if not math.isfinite(upsilon):
        raise ValueError("support must be finite")
    chi = .35 + .55 * (-np.expm1(-.8 * upsilon))
    nu = .45 + .75 * (-np.expm1(-.6 * upsilon))
    use = .44 * np.exp(-.8 * upsilon) * nu
    benefit = chi * (.45 * np.exp(-.6 * upsilon))
    return dict(
        upsilon=upsilon, chi=chi, nu=nu, q=chi * nu,
        use_component=use, conditional_benefit_component=benefit,
        analytical_derivative=use + benefit,
    )


def use_benefit_externality(
    h: float = .8, entrant_weight: float = .6, D: float = .5,
) -> dict[str, float]:
    """Return the two channels of the displacement externality per entrant."""
    if not all(map(math.isfinite, (h, entrant_weight, D))) or h < 0 or entrant_weight < 0 or D <= 0:
        raise ValueError("support and weight must be nonnegative and total load positive and finite")
    M = np.array([.28, .19])
    c0, c1, a = np.array([.35, .28]), np.array([.55, .62]), np.array([.8, .55])
    v0, v1, b = np.array([.45, .38]), np.array([.75, .82]), np.array([.6, .72])
    chi = c0 + c1 * (-np.expm1(-a * h))
    nu = v0 + v1 * (-np.expm1(-b * h))
    scale = h * entrant_weight / D
    use = scale * float(M @ (c1 * a * np.exp(-a * h) * nu))
    benefit = scale * float(M @ (chi * (v1 * b * np.exp(-b * h))))
    return dict(
        h=h, entrant_weight=entrant_weight, D=D, use_channel=use,
        conditional_benefit_channel=benefit, total_externality=use + benefit,
        aggregate_value=float(M @ (chi * nu)),
    )
