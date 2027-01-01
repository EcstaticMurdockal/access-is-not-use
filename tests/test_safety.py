"""Input domains, coverage guarantees and independent cohort accounting."""

import math
import unittest
from unittest.mock import patch

import numpy as np

import verify_models as model


class DomainTests(unittest.TestCase):
    def test_typed_and_original_interfaces_agree(self):
        params = model.ModelParameters(capacity=.42, requirements=(.6, 1.4))
        result = model.solve_equilibrium(params, subsidies=(.05, .07))
        legacy = model.group(s=(.05, .07), K=.42, need=(.6, 1.4))
        self.assertEqual(result.keys(), legacy.keys())
        for key in result:
            np.testing.assert_equal(result[key], legacy[key])

    def test_nonfinite_scalars_and_vectors(self):
        for x in (math.inf, -math.inf, math.nan):
            for func, params in (
                (model.group, dict(eta=x)),
                (model.group, dict(cx=x)),
                (model.group, dict(lam=x)),
                (model.device_age_aggregation, dict(retain_first=x)),
                (model.device_age_aggregation, dict(stock=[.2, .1, x, 0.])),
                (model.policy_tools, dict(IR=x)),
                (model.policy_tools, dict(request0=[1., x])),
                (model.device_policy_episode_flows, dict(first_slope=x)),
                (model.device_policy_episode_flows, dict(base_refit=[.1, x, .2, .4])),
                (model.use_benefit, dict(upsilon=x)),
                (model.use_benefit_externality, dict(D=x)),
            ):
                with self.subTest(function=func.__name__, params=params):
                    with self.assertRaises(ValueError):
                        func(**params)

    def test_capacity_and_policy_margins(self):
        for params in (dict(IR=-.4), dict(capacity0=-.1), dict(elasticity=[.2])):
            with self.assertRaises(ValueError):
                model.policy_tools(**params)
        for params in (dict(capacity=-.1), dict(request_first=-.1),
                       dict(first_mass=-.1), dict(request_maint=[.1, .1, -.1, .1])):
            with self.assertRaises(ValueError):
                model.device_policy_episode_flows(**params)
        self.assertEqual(model.device_policy_episode_flows(capacity=0.)["delivered"], 0.)
        self.assertEqual(model.policy_tools(IR=-.3)["Y"], 0.)
        eps = 1e-6
        derivative = (model.policy_tools(IR=eps)["Y"] - model.policy_tools(IR=-eps)["Y"]) / (2 * eps)
        self.assertAlmostEqual(derivative, 1., places=9)

    def test_open_terminal_cohort_keeps_survivors_and_entrants(self):
        result = model.device_age_aggregation(
            first_entry=2., stock=[16.], refit=[.25], exit_rate=[.125],
            w_maint=[.5], retain_first=1., retain_refit=.5,
        )
        # 2 first fittings + 2 retained refits + 10 survivors
        np.testing.assert_array_equal(result["next_stock_by_age"], [14.])


class StressTests(unittest.TestCase):
    def test_seeded_interior_sample(self):
        result = model.group_random_stress_check(attempts=20)
        self.assertEqual(result["interior_cases"], 16)
        self.assertEqual(result["skipped_corner_or_infeasible"], 4)
        self.assertEqual(result["failures"], 0)
        self.assertLess(result["worst_absolute_error"], 2e-6)

    def test_empty_or_invalid_audit(self):
        for params in (dict(attempts=0), dict(eps=0.), dict(eps=-1.),
                       dict(eps=math.nan), dict(eps=math.inf)):
            with self.assertRaises(ValueError):
                model.group_random_stress_check(**params)

    def test_solver_exception_is_not_a_corner(self):
        with patch.object(model, "group", side_effect=ValueError("solver failure")):
            with self.assertRaisesRegex(ValueError, "solver failure"):
                model.group_random_stress_check(attempts=20)

    def test_perturbation_must_complete(self):
        with patch.object(model, "group", side_effect=[model.group(), ValueError("bad step")]):
            with self.assertRaisesRegex(ValueError, "bad step"):
                model.group_random_stress_check(attempts=20)

    def test_corner_only_audit_is_not_evidence(self):
        with patch.object(model, "group", return_value={"n": np.array([0., .3])}):
            with self.assertRaisesRegex(ArithmeticError, "coverage"):
                model.group_random_stress_check(attempts=20)

    def test_nonfinite_derivative_fails_closed(self):
        invalid = model.group()
        invalid["dns"][0, 0] = math.nan
        with patch.object(model, "group", return_value=invalid):
            with self.assertRaisesRegex(ArithmeticError, "nonfinite"):
                model.group_random_stress_check(attempts=20)


if __name__ == "__main__":
    unittest.main()
