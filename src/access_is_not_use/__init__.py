"""Illustrative hearing-aid adoption and follow-up models.

The equilibrium functions are pure. Run verify_models.py at the repository
root for the benchmark audit and the published CSV, JSON and TeX outputs.
"""

from .adoption import baseline, capped_benchmark
from .allocation import device_age_aggregation, stock_flow
from .equilibrium import EquilibriumResult, ModelParameters, group, solve_equilibrium
from .policy import device_policy_episode_flows, policy_tools
from .welfare import use_benefit, use_benefit_externality

__all__ = [
    "EquilibriumResult", "ModelParameters", "solve_equilibrium", "group",
    "baseline", "capped_benchmark", "device_age_aggregation", "stock_flow",
    "device_policy_episode_flows", "policy_tools", "use_benefit",
    "use_benefit_externality",
]
