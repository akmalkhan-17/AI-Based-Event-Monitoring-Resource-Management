"""
risk.py — Crowd Density & Risk Score Calculation

This module takes the per-frame people count data and calculates:
  - Crowd density  (people per unit area)
  - Count change   (frame-to-frame jump in people)
  - Risk score     (0–1 weighted combination)
  - Risk level     (Low / Medium / High / Critical)
"""

import numpy as np


def calculate_risk(df, frame_area=None):
    """
    Add crowd density, count change, risk score, and risk level
    columns to the DataFrame.

    Args:
        df:          DataFrame with a 'people_count' column.
        frame_area:  Total pixel area of the frame (width × height).
                     If None, we use a default of 1920×1080.

    Returns:
        df: The same DataFrame with new columns added.
    """
    if frame_area is None:
        frame_area = 1920 * 1080  # Default HD resolution

    # --- Step 1: Crowd Density ---
    # Density = people_count / frame_area
    # Multiply by 10000 to get a readable number (people per 10k pixels)
    df["crowd_density"] = (df["people_count"] / frame_area) * 10000
    df["crowd_density"] = df["crowd_density"].round(4)

    # --- Step 2: Count Change (frame-to-frame difference) ---
    # How much the count jumped compared to the previous frame
    df["count_change"] = df["people_count"].diff().abs().fillna(0).astype(int)

    # --- Step 3: Normalize values to 0–1 range for scoring ---
    max_density = df["crowd_density"].max()
    max_change = df["count_change"].max()

    # Avoid division by zero
    if max_density > 0:
        norm_density = df["crowd_density"] / max_density
    else:
        norm_density = 0

    if max_change > 0:
        norm_change = df["count_change"] / max_change
    else:
        norm_change = 0

    # --- Step 4: Risk Score ---
    # Weighted combination: 60% density + 40% sudden change
    df["risk_score"] = (0.6 * norm_density + 0.4 * norm_change).round(3)

    # --- Step 5: Risk Level labels ---
    df["risk_level"] = df["risk_score"].apply(_risk_label)

    return df


def _risk_label(score):
    """Convert a numeric risk score (0–1) to a text label."""
    if score < 0.25:
        return "Low"
    elif score < 0.50:
        return "Medium"
    elif score < 0.75:
        return "High"
    else:
        return "Critical"
