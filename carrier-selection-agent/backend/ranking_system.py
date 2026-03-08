"""
Ranking System
Lane-level carrier ranking combining scoring with configurable weights.
"""

import pandas as pd
from scoring_engine import compute_carrier_stats, score_carriers, DEFAULT_WEIGHTS


def rank_carriers_for_lane(
    shipments: pd.DataFrame,
    carriers: pd.DataFrame,
    lane_id: str,
    bids: pd.DataFrame = None,
    weights: dict = None,
    top_n: int = 10,
) -> dict:
    """
    Rank carriers for a specific lane. Returns a dict with ranked list + metadata.
    Optionally incorporates current bid data.
    """
    stats = compute_carrier_stats(shipments, carriers, lane_id=lane_id)

    if stats.empty:
        return {"lane_id": lane_id, "ranked_carriers": [], "total_evaluated": 0}

    scored = score_carriers(stats, weights=weights)

    # If bids exist, merge bid info
    if bids is not None:
        lane_bids = bids[bids["lane_id"] == lane_id][["carrier_id", "bid_price_per_kg", "promised_transit_days", "capacity_tons_per_month"]]
        if not lane_bids.empty:
            scored = scored.merge(lane_bids, on="carrier_id", how="left")

    # Add rank
    scored["rank"] = range(1, len(scored) + 1)

    # Determine tier
    scored["tier"] = scored["composite_score"].apply(
        lambda s: "Preferred" if s >= 70 else ("Approved" if s >= 50 else "Under Review")
    )

    result_carriers = []
    for _, row in scored.head(top_n).iterrows():
        entry = {
            "rank": int(row["rank"]),
            "carrier_id": row["carrier_id"],
            "name": row["name"],
            "type": row["type"],
            "composite_score": float(row["composite_score"]),
            "tier": row["tier"],
            "cost_score": float(row["cost_score"]),
            "reliability_score": float(row["reliability_score"]),
            "performance_score": float(row["performance_score"]),
            "experience_score": float(row["experience_score"]),
            "compliance_score": float(row["compliance_score"]),
            "avg_price_per_kg": float(row["avg_price_per_kg"]),
            "on_time_rate": float(row["on_time_rate"]),
            "damage_rate": float(row["damage_rate"]),
            "avg_transit_days": float(row["avg_transit_days"]),
            "avg_rating": float(row["avg_rating"]),
            "total_shipments": int(row["total_shipments"]),
            "score_breakdown": row["score_breakdown"],
        }
        if "bid_price_per_kg" in row and pd.notna(row.get("bid_price_per_kg")):
            entry["bid_price_per_kg"] = float(row["bid_price_per_kg"])
            entry["promised_transit_days"] = int(row["promised_transit_days"])
            entry["capacity_tons_per_month"] = int(row["capacity_tons_per_month"])
        result_carriers.append(entry)

    return {
        "lane_id": lane_id,
        "total_evaluated": len(scored),
        "weights_used": weights or DEFAULT_WEIGHTS,
        "ranked_carriers": result_carriers,
    }


def rank_all_lanes(
    shipments: pd.DataFrame,
    carriers: pd.DataFrame,
    lanes: pd.DataFrame,
    bids: pd.DataFrame = None,
    weights: dict = None,
) -> list:
    """Rank carriers for every lane. Returns list of ranking results."""
    results = []
    for lane_id in lanes["lane_id"].tolist():
        result = rank_carriers_for_lane(shipments, carriers, lane_id, bids, weights)
        if result["ranked_carriers"]:
            lane_info = lanes[lanes["lane_id"] == lane_id].iloc[0]
            result["origin"] = lane_info["origin"]
            result["destination"] = lane_info["destination"]
            result["distance_km"] = int(lane_info["distance_km"])
            results.append(result)
    return results
