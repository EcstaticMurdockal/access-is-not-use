"""Uniform valuation benchmark and support cap in Section 8.1."""

import math

from scipy.optimize import brentq


def _uniform_adoption(net: float, K: float, hbar: float | None = None) -> float:
    """Adoption for uniform values and q(h) = 0.2 + sqrt(h)."""
    if not math.isfinite(net) or not math.isfinite(K) or K <= 0:
        raise ValueError("net price must be finite and capacity positive and finite")
    if hbar is not None:
        if not math.isfinite(hbar) or hbar <= 0:
            raise ValueError("support cap must be positive and finite")
        # Demand at the cap is feasible in a slack market, including zero demand.
        at_cap = _adoption(net, .2 + math.sqrt(hbar), 1.)
        if at_cap * hbar <= K:
            return at_cap
    if net <= 0:
        return 1.

    def gap(n):
        h = K / n if hbar is None else min(hbar, K / n)
        return (1 - n) * (.2 + math.sqrt(h)) - net

    # Keep the published Brent bracket and tolerances for well-resolved roots.
    # Below this scale an absolute tolerance cannot ensure relative accuracy.
    xtol = 2e-12 if hbar is None else 1e-14
    if gap(1e-12) > 0:
        n = brentq(gap, 1e-12, 1., xtol=xtol)
        if xtol <= 1e-10 * n:
            return n

    # At a binding solution h = K/n. Multiply the gap by sqrt(n) to
    # include n = 0 in the bracket without dividing by zero.
    root_K = math.sqrt(K)

    def scaled_gap(n):
        return (1 - n) * root_K + ((.2 - net) - .2 * n) * math.sqrt(n)

    n = brentq(scaled_gap, 0., 1., xtol=math.ulp(0.), maxiter=1100)
    if n <= 0 or abs(gap(n)) > 1e-10 * max(1., net):
        raise ArithmeticError("unresolved adoption equilibrium")
    return n


def baseline(s: float = 0., K: float = 1.) -> dict[str, float | None]:
    """The initial subsidy threshold applies only at s = 0 with rho < 1."""
    n = _uniform_adoption(.5 - s, K)
    h = K / n
    qp = .5 / math.sqrt(h)
    H = (.2 + math.sqrt(h)) + (1 - n) * h * qp / n
    rho = h * qp * (1 - n / 2) / .5
    delta_F = n * H / .5
    eta_c = (rho + .1 * delta_F) / (1 - rho) if s == 0 and rho < 1 else None
    return dict(N=n, h=h, rho=rho, delta_F=delta_F, eta_c=eta_c)


def _adoption(net_price: float, benefit: float, mass: float) -> float:
    """Adopter mass for a uniform [0, 1] valuation with clipped cutoffs."""
    if net_price <= 0:
        return mass
    if net_price >= benefit:
        return 0.0
    return mass * (1.0 - net_price / benefit)


def capped_benchmark(
    s: float = 0., K: float = .8, hbar: float = 1., p: float = .5,
) -> dict[str, float | str]:
    """With no adopters, h is available support and delivered care is zero."""
    n = _uniform_adoption(p - s, K, hbar)
    h = min(hbar, K / n) if n else hbar
    qv = .2 + math.sqrt(h)
    requested = n * hbar
    delivered = min(requested, K)
    if math.isclose(requested, K, rel_tol=1e-10):
        regime = "boundary"
    else:
        regime = "slack" if requested < K else "binding"
    return dict(
        N=n, K=K, hbar=hbar, h=h, q=qv, R=requested, Y=delivered,
        utilization=delivered / K, regime=regime,
    )
