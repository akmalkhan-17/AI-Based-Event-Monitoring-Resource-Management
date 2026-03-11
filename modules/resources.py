"""
resources.py — Guard Allocation & Resource Estimation

This module takes the risk-scored DataFrame and:
  - Allocates security guards proportionally based on risk score.
  - Estimates water and food demand based on people count.
"""


def allocate_guards(df, total_guards=20):
    """
    Distribute security guards proportionally based on risk score.

    For each frame, the number of guards assigned is proportional
    to that frame's risk score relative to the total risk across
    all frames. This gives a sense of how guards should be deployed
    over time.

    Args:
        df:            DataFrame with a 'risk_score' column.
        total_guards:  Total number of guards available (default 20).

    Returns:
        df: DataFrame with a new 'guards_allocated' column.
    """
    total_risk = df["risk_score"].sum()

    if total_risk > 0:
        # Each frame gets guards proportional to its share of total risk
        df["guards_allocated"] = (
            (df["risk_score"] / total_risk) * total_guards
        ).round(0).astype(int)
    else:
        # If there's no risk at all, distribute evenly
        df["guards_allocated"] = 0

    return df


def estimate_resources(df):
    """
    Estimate water and food demand based on people count.

    Formulas:
        water_demand = people_count × 0.5  (liters)
        food_demand  = people_count × 0.6  (meals)

    Args:
        df: DataFrame with a 'people_count' column.

    Returns:
        df: DataFrame with new 'water_demand' and 'food_demand' columns.
    """
    df["water_demand"] = (df["people_count"] * 0.5).round(1)
    df["food_demand"] = (df["people_count"] * 0.6).round(1)

    return df
