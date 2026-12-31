"""Historical entry point for the same model checks as verify_models.py."""

from verify_models import (
    baseline,
    capped_benchmark,
    device_age_aggregation,
    device_policy_episode_flows,
    group,
    group_random_stress_check,
    main,
    policy_tools,
    stock_flow,
    use_benefit,
    use_benefit_externality,
)


if __name__ == "__main__":
    main()
