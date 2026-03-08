"""
Carrier Scoring Engine
Multi-criteria weighted scoring system for evaluating carriers per lane.
"""

import pandas as pd
import numpy as np


DEFAULT_WEIGHTS = {
    "cost": 0.25,
    "reliability": 0.30,
    "performance": 0.20,
    "experience": 0.10,
    "compliance": 0.15,
}


def _normalize(series: pd.Series, lower_is_better: bool = False) -> pd.Series:
    """Normalize to 35-100 scale (compressed range for realistic distribution)."""
    mn, mx = series.min(), series.max()
    if mx == mn:
        return pd.Series(70.0, index=series.index)
    normed = (series - mn) / (mx - mn)
    # Map to 35-100 range so even lowest-ranked carrier scores 35+
    scaled = 35 + normed * 65
    return (135 - scaled) if lower_is_better else scaled


def compute_carrier_stats(shipments: pd.DataFrame, carriers: pd.DataFrame, lane_id: str = None) -> pd.DataFrame:
    """Aggregate shipment history into carrier-level stats, optionally filtered by lane."""
    df = shipments.copy()
    if lane_id:
        df = df[df["lane_id"] == lane_id]

    if df.empty:
        return pd.DataFrame()

    stats = df.groupby("carrier_id").agg(
        total_shipments=("shipment_id", "count"),
        avg_price_per_kg=("price_per_kg", "mean"),
        on_time_rate=("on_time_delivery", "mean"),
        damage_rate=("damage_reported", "mean"),
        avg_transit_days=("transit_days", "mean"),
        avg_rating=("customer_rating", "mean"),
    ).reset_index()

    stats["on_time_rate"] = (stats["on_time_rate"] * 100).round(1)
    stats["damage_rate"] = (stats["damage_rate"] * 100).round(1)
    stats["avg_price_per_kg"] = stats["avg_price_per_kg"].round(2)
    stats["avg_transit_days"] = stats["avg_transit_days"].round(1)
    stats["avg_rating"] = stats["avg_rating"].round(1)

    # Merge carrier master
    stats = stats.merge(carriers[["carrier_id", "name", "type", "fleet_size",
                                   "years_experience", "certifications", "insurance_coverage_lakhs"]],
                        on="carrier_id", how="left")
    return stats


def score_carriers(stats: pd.DataFrame, weights: dict = None) -> pd.DataFrame:
    """
    Score carriers using multi-criteria weighted scoring.
    Returns DataFrame with individual dimension scores and composite score.
    """
    if stats.empty:
        return stats

    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    # Normalize weights to sum to 1
    total = sum(w.values())
    w = {k: v / total for k, v in w.items()}

    scored = stats.copy()

    # Cost score — lower price is better
    scored["cost_score"] = _normalize(scored["avg_price_per_kg"], lower_is_better=True).round(1)

    # Reliability score — higher on-time, lower damage
    scored["reliability_score"] = (
        _normalize(scored["on_time_rate"]) * 0.7 +
        _normalize(scored["damage_rate"], lower_is_better=True) * 0.3
    ).round(1)

    # Performance score — lower transit days, higher rating
    scored["performance_score"] = (
        _normalize(scored["avg_transit_days"], lower_is_better=True) * 0.5 +
        _normalize(scored["avg_rating"]) * 0.5
    ).round(1)

    # Experience score — fleet size + years
    scored["experience_score"] = (
        _normalize(scored["fleet_size"]) * 0.4 +
        _normalize(scored["years_experience"]) * 0.6
    ).round(1)

    # Compliance score — certifications count + insurance
    scored["cert_count"] = scored["certifications"].apply(
        lambda x: 0 if (not isinstance(x, str) or x == "None" or x == "") else len(x.split(","))
    )
    scored["compliance_score"] = (
        _normalize(scored["cert_count"]) * 0.6 +
        _normalize(scored["insurance_coverage_lakhs"]) * 0.4
    ).round(1)

    # Composite score
    scored["composite_score"] = (
        scored["cost_score"] * w["cost"] +
        scored["reliability_score"] * w["reliability"] +
        scored["performance_score"] * w["performance"] +
        scored["experience_score"] * w["experience"] +
        scored["compliance_score"] * w["compliance"]
    ).round(1)

    # Score breakdown dict for explainability
    scored["score_breakdown"] = scored.apply(lambda r: {
        "cost": {"score": r["cost_score"], "weight": w["cost"], "weighted": round(r["cost_score"] * w["cost"], 1)},
        "reliability": {"score": r["reliability_score"], "weight": w["reliability"], "weighted": round(r["reliability_score"] * w["reliability"], 1)},
        "performance": {"score": r["performance_score"], "weight": w["performance"], "weighted": round(r["performance_score"] * w["performance"], 1)},
        "experience": {"score": r["experience_score"], "weight": w["experience"], "weighted": round(r["experience_score"] * w["experience"], 1)},
        "compliance": {"score": r["compliance_score"], "weight": w["compliance"], "weighted": round(r["compliance_score"] * w["compliance"], 1)},
    }, axis=1)

    scored.drop(columns=["cert_count"], inplace=True)
    return scored.sort_values("composite_score", ascending=False).reset_index(drop=True)
