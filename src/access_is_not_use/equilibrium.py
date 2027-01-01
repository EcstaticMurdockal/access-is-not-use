"""The two-group equilibrium in §5.2, using the scalar solver in Appendix L.1."""

from collections.abc import Callable
from dataclasses import dataclass
import math
import sys
from typing import TypedDict

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.optimize import brentq

from .adoption import _adoption


@dataclass(frozen=True)
class ModelParameters:
    """Inputs for the (L, H) equilibrium, with the H allocation weight fixed at one."""

    capacity: float = .3
    weight_L: float = .2
    requirements: tuple[float, float] = (1., 1.)
    external_benefit: float = .5
    financing_cost: float = .1
    capacity_cost: float = .25

    def __post_init__(self) -> None:
        if not all(map(math.isfinite, (
            self.capacity, self.weight_L, self.external_benefit,
            self.financing_cost, self.capacity_cost,
        ))):
            raise ValueError("capacity, allocation weight and welfare parameters must be finite")
        if self.capacity <= 0 or self.weight_L < 0:
            raise ValueError("capacity must be positive and allocation weights nonnegative")
        if self.capacity_cost < 0 or self.financing_cost < 0:
            raise ValueError("capacity and financing costs must be nonnegative")
        if len(self.requirements) != 2 or not all(
            math.isfinite(r) and r > 0 for r in self.requirements
        ):
            raise ValueError("two positive finite support requirements are required")


Vector = NDArray[np.float64]


class EquilibriumResult(TypedDict):
    """Group vectors use L,H order. dns[i,j] differentiates n[i] by subsidy j.

    W is welfare net of the excess financing cost, V adds it back, and E is
    public spending. Gamma is undefined (NaN) for nonpositive marginal outlay.
    """

    n: Vector
    h: float
    q: Vector
    C: Vector
    dns: NDArray[np.float64]
    Es: Vector
    Vs: Vector
    Gamma: Vector
    Ws: Vector
    Wx: float
    V: float
    W: float
    E: float
    D: float
    M: Vector
    qp: Vector
    prices: Vector
    weights: Vector
    dh_ds: Vector
    dh_dK: float
    dn_dK: Vector


def _solve_intensity(capacity: float, load: Callable[[float], float]) -> float:
    """Solve h D(h) = K for a nondecreasing load with positive limiting demand.

    Appendix L.1 uses a doubling bracket and Brent's method. Reuse both
    endpoint residuals because evaluating demand is the costly step.
    """
    high = 1.0
    while True:
        upper_residual = high * load(high) - capacity
        if not math.isfinite(upper_residual):
            raise ArithmeticError("nonfinite load while bracketing the equilibrium")
        if upper_residual >= 0:
            break
        if high == sys.float_info.max:
            raise ArithmeticError("no finite intensity bracket for the given load")
        high = min(2 * high, sys.float_info.max)

    def residual(h: float) -> float:
        if h == 0:
            return -capacity
        if h == high:
            return upper_residual
        return h * load(h) - capacity

    h = brentq(residual, 0, high, xtol=1e-13)
    # At very small K an absolute tolerance alone can give h = 0. Retry
    # with relative precision and reject a numerically unresolved allocation.
    if h <= 0 or abs(residual(h)) > 1e-10 * capacity:
        h = brentq(residual, 0, high, xtol=math.ulp(0.0), maxiter=1100)
        if h <= 0 or abs(residual(h)) > 1e-10 * capacity:
            raise ArithmeticError("equilibrium does not exhaust capacity")
    return h


def group(
    s: ArrayLike = (0., 0.), K: float = .3, wL: float = .2,
    need: ArrayLike = (1., 1.), eta: float = .5, lam: float = .1, cx: float = .25,
) -> EquilibriumResult:
    """Paper-notation interface. A scalar need applies to both groups."""
    r = np.asarray(need, dtype=float)
    if r.ndim == 0:
        r = np.full(2, r.item())
    if r.shape != (2,):
        raise ValueError("two positive finite support requirements are required")
    params = ModelParameters(K, wL, (float(r[0]), float(r[1])), eta, lam, cx)
    return solve_equilibrium(params, s)


def solve_equilibrium(
    params: ModelParameters, subsidies: ArrayLike = (0., 0.),
) -> EquilibriumResult:
    """Compute adoption, welfare and their local responses to subsidies and capacity."""
    K, wL = params.capacity, params.weight_L
    eta, lam, cx = params.external_benefit, params.financing_cost, params.capacity_cost
    rneed = np.asarray(params.requirements, dtype=float)
    s = np.asarray(subsidies, dtype=float)
    if s.shape != (2,) or not np.isfinite(s).all():
        raise ValueError("two finite subsidy rates are required")
    m = np.array([.5, .5])
    w = np.array([wL, 1.])
    a = np.array([.8, .2])
    b = np.array([.2, 1.])
    p = np.array([.5, .5])
    net = p - s
    price_L, price_H = net.tolist()
    need_L, need_H = rneed.tolist()
    if not ((wL > 0 and price_L < a[0] + b[0]) or price_H < a[1] + b[1]):
        raise ValueError("no finite positive-load equilibrium at these net prices and weights")

    # Brent needs just one scalar per trial. Avoid constructing several
    # two-element arrays per evaluation. Keep expm1 accurate near h = 0.
    a_L, a_H = a.tolist()
    b_L, b_H = b.tolist()
    mass_L, mass_H = m.tolist()

    def load(h: float) -> float:
        q_L = a_L - b_L * np.expm1(-wL * h / need_L)
        q_H = a_H - b_H * np.expm1(-h / need_H)
        return wL * _adoption(price_L, q_L, mass_L) + _adoption(price_H, q_H, mass_H)

    h = _solve_intensity(K, load)
    q = a + b * (-np.expm1(-w * h / rneed))
    raw_t = net / q
    t = np.clip(raw_t, 0, 1)
    n = m * (1 - t)
    D = w @ n
    M = m * (1 - t * t) / 2
    qp = b * (w / rneed) * np.exp(-w * h / rneed)
    S = M @ qp
    # Local derivatives use only active interior groups. At a cutoff exactly
    # on the support endpoint derivatives are directional, not two-sided.
    active = (raw_t > 0) & (raw_t < 1)
    A = np.where(active, m / q, 0.)
    B = A * t * qp
    L = D + h * (w @ B)
    dhds = -h * w * A / L
    dns = np.diag(A) + np.outer(B, dhds)
    dnK = B / L
    C = w * h * S / D
    J = (1 + eta) * (t * q - C) - p - lam * s
    Ws = J @ dns - lam * n
    Es = n + s @ dns
    Vs = Ws + lam * Es
    Gamma = np.divide(Vs, Es, out=np.full_like(Vs, np.nan), where=Es > 0)
    Wx = (1 + eta) * S / D + J @ dnK - (1 + lam) * cx
    E = s @ n + cx * (K - .3)
    W = (1 + eta) * (M @ q) - p @ n - cx * (K - .3) - lam * E
    V = W + lam * E
    if not math.isfinite(W) or not np.isfinite(Ws).all() or not math.isfinite(Wx):
        raise ArithmeticError("nonfinite welfare or marginal response")
    return EquilibriumResult(
        n=n, h=h, q=q, C=C, dns=dns, Es=Es, Vs=Vs, Gamma=Gamma, Ws=Ws,
        Wx=Wx, V=V, W=W, E=E, D=D, M=M, qp=qp, prices=p, weights=w,
        dh_ds=dhds, dh_dK=1 / L, dn_dK=dnK,
    )
