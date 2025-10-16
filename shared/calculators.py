# shared/calculators.py

import math
from typing import Dict, List, Optional
import statistics


def calculate_average(values: List[float]) -> float:
    """Calculate average of a list of values"""
    return sum(values) / len(values) if values else 0


def calculate_median(values: List[float]) -> float:
    """Calculate median of a list of values"""
    return statistics.median(values) if values else 0


def calculate_std_dev(values: List[float]) -> float:
    """Calculate standard deviation"""
    return statistics.stdev(values) if len(values) > 1 else 0


def calculate_percentile(values: List[float], percentile: int) -> float:
    """Calculate percentile of a list of values"""
    if not values:
        return 0
    sorted_values = sorted(values)
    index = (percentile / 100) * (len(sorted_values) - 1)
    floor_index = math.floor(index)
    ceil_index = math.ceil(index)

    if floor_index == ceil_index:
        return sorted_values[int(index)]

    d0 = sorted_values[int(floor_index)] * (ceil_index - index)
    d1 = sorted_values[int(ceil_index)] * (index - floor_index)
    return d0 + d1


def calculate_breakeven_users(fixed_costs: float, price: float, variable_cost: float) -> int:
    """Calculate break-even number of users"""
    if price <= variable_cost:
        return float('inf')
    return math.ceil(fixed_costs / (price - variable_cost))


def calculate_gross_margin(price: float, cost: float) -> float:
    """Calculate gross margin percentage"""
    if price == 0:
        return 0
    return ((price - cost) / price) * 100


def calculate_ltv(average_revenue_per_month: float, lifetime_months: int, gross_margin: float = 1.0) -> float:
    """Calculate Lifetime Value"""
    return average_revenue_per_month * lifetime_months * gross_margin


def calculate_cac_ltv_ratio(ltv: float, cac: float) -> float:
    """Calculate CAC to LTV ratio"""
    if cac == 0:
        return 0
    return ltv / cac


def calculate_mrr(customers: int, plan_distribution: Dict[str, float], plan_prices: Dict[str, float]) -> float:
    """Calculate Monthly Recurring Revenue"""
    mrr = 0
    for plan_name, distribution in plan_distribution.items():
        if plan_name in plan_prices:
            mrr += customers * distribution * plan_prices[plan_name]
    return mrr


def calculate_arr(mrr: float) -> float:
    """Calculate Annual Recurring Revenue"""
    return mrr * 12


def calculate_churn_impact(customers: int, churn_rate: float) -> int:
    """Calculate number of customers lost to churn"""
    return int(customers * churn_rate)


def calculate_yearly_discount(monthly_price: float, yearly_price: float) -> float:
    """Calculate discount percentage for yearly pricing"""
    if monthly_price == 0:
        return 0
    annual_equivalent = monthly_price * 12
    discount = ((annual_equivalent - yearly_price) / annual_equivalent) * 100
    return discount


def calculate_value_based_price(value_delivered: float, capture_percentage: float = 0.3) -> float:
    """Calculate price based on value delivered"""
    return (value_delivered * capture_percentage) / 12


def calculate_sample_size(baseline_rate: float, minimum_detectable_effect: float, confidence_level: float = 0.95) -> int:
    """Calculate required sample size for A/B test"""
    # Simplified formula - for production use scipy.stats
    z_score = 1.96 if confidence_level == 0.95 else 2.576  # 95% or 99%
    p1 = baseline_rate
    p2 = baseline_rate * (1 + minimum_detectable_effect)
    p_avg = (p1 + p2) / 2

    n = (2 * (z_score ** 2) * p_avg * (1 - p_avg)) / ((p2 - p1) ** 2)
    return math.ceil(n)


def calculate_good_better_best_ratios(prices: List[float]) -> Dict[str, float]:
    """Calculate price ratios between tiers"""
    ratios = {}
    if len(prices) >= 2:
        ratios['tier_1_to_2'] = prices[1] / prices[0] if prices[0] > 0 else 0
    if len(prices) >= 3:
        ratios['tier_2_to_3'] = prices[2] / prices[1] if prices[1] > 0 else 0
        ratios['tier_1_to_3'] = prices[2] / prices[0] if prices[0] > 0 else 0

    # Check if ratios are optimal (2-3x between tiers)
    ratios['is_optimal'] = all(
        2.0 <= ratio <= 3.5 for key, ratio in ratios.items() if 'to' in key
    )

    return ratios


def apply_charm_pricing(price: float) -> float:
    """Apply charm pricing (ending in 9)"""
    # Round to nearest 10 and subtract 1
    if price < 10:
        return math.ceil(price) - 0.01
    else:
        rounded = round(price / 10) * 10
        return rounded - 1


def calculate_runway_months(current_cash: float, monthly_burn: float, monthly_revenue: float) -> float:
    """Calculate how many months until break-even or cash runs out"""
    net_burn = monthly_burn - monthly_revenue
    if net_burn <= 0:
        return float('inf')  # Already profitable
    return current_cash / net_burn


def project_growth(initial_value: float, growth_rate: float, periods: int) -> List[float]:
    """Project growth over time periods"""
    projections = [initial_value]
    for _ in range(periods - 1):
        projections.append(projections[-1] * (1 + growth_rate))
    return projections
