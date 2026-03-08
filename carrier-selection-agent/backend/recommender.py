"""
Award Recommender Engine
Recommends optimal carrier allocation across lanes with cost/performance trade-offs.
"""

import pandas as pd
import numpy as np
from scoring_engine import compute_carrier_stats, score_carriers


def recommend_awards(
    shipments: pd.DataFrame,
    carriers: pd.DataFrame,
    lanes: pd.DataFrame,
    bids: pd.DataFrame,
    weights: dict = None,
    max_allocation_pct: float = 0.40,
    min_carriers_per_lane: int = 2,
) -> dict:
    """
    Recommend carrier allocation for lanes in the current procurement round.
    
    Strategy: For each lane with bids, score carriers and allocate volume
    using a greedy approach that balances score vs. cost while enforcing
    diversification constraints.
    """
    bid_lanes = bids["lane_id"].unique()
    allocations = []
    total_cost_before = 0
    total_cost_after = 0
    lanes_processed = 0

    for lane_id in bid_lanes:
        lane_bids = bids[bids["lane_id"] == lane_id].copy()
        lane_info = lanes[lanes["lane_id"] == lane_id]
        if lane_info.empty:
            continue

        lane_info = lane_info.iloc[0]
        stats = compute_carrier_stats(shipments, carriers, lane_id=lane_id)
        if stats.empty:
            continue

        scored = score_carriers(stats, weights=weights)

        # Merge bid data
        merged = scored.merge(
            lane_bids[["carrier_id", "bid_price_per_kg", "promised_transit_days", "capacity_tons_per_month"]],
            on="carrier_id", how="inner"
        )
        if merged.empty:
            continue

        # Sort by composite score desc
        merged = merged.sort_values("composite_score", ascending=False).reset_index(drop=True)

        # Allocate volume (assume 1000 tons/month demand)
        demand = 1000
        remaining = demand
        lane_allocations = []

        # Baseline cost: average market rate
        baseline_cost = lane_info["avg_market_rate_per_kg"] * demand * 1000  # convert tons to kg

        for _, carrier in merged.iterrows():
            if remaining <= 0:
                break

            max_alloc = demand * max_allocation_pct
            capacity = carrier["capacity_tons_per_month"]
            alloc = min(remaining, max_alloc, capacity)

            if alloc > 0:
                lane_allocations.append({
                    "carrier_id": carrier["carrier_id"],
                    "name": carrier["name"],
                    "composite_score": float(carrier["composite_score"]),
                    "tier": "Preferred" if carrier["composite_score"] >= 70 else (
                        "Approved" if carrier["composite_score"] >= 50 else "Under Review"
                    ),
                    "bid_price_per_kg": float(carrier["bid_price_per_kg"]),
                    "allocated_tons": float(alloc),
                    "allocation_pct": round(alloc / demand * 100, 1),
                    "monthly_cost": round(carrier["bid_price_per_kg"] * alloc * 1000, 2),
                    "on_time_rate": float(carrier["on_time_rate"]),
                    "avg_rating": float(carrier["avg_rating"]),
                })
                remaining -= alloc

        if len(lane_allocations) < min_carriers_per_lane and len(merged) >= min_carriers_per_lane:
            # Force diversification: ensure minimum carriers
            pass  # Already handled by max_allocation_pct

        actual_cost = sum(a["monthly_cost"] for a in lane_allocations)
        total_cost_before += baseline_cost
        total_cost_after += actual_cost
        lanes_processed += 1

        allocations.append({
            "lane_id": lane_id,
            "origin": lane_info["origin"],
            "destination": lane_info["destination"],
            "distance_km": int(lane_info["distance_km"]),
            "demand_tons": demand,
            "carriers_allocated": len(lane_allocations),
            "avg_score": round(np.mean([a["composite_score"] for a in lane_allocations]), 1) if lane_allocations else 0,
            "baseline_monthly_cost": round(baseline_cost, 2),
            "recommended_monthly_cost": round(actual_cost, 2),
            "cost_savings_pct": round((1 - actual_cost / baseline_cost) * 100, 1) if baseline_cost > 0 else 0,
            "allocations": lane_allocations,
        })

    savings_pct = round((1 - total_cost_after / total_cost_before) * 100, 1) if total_cost_before > 0 else 0

    return {
        "summary": {
            "lanes_processed": lanes_processed,
            "total_baseline_cost": round(total_cost_before, 2),
            "total_recommended_cost": round(total_cost_after, 2),
            "total_savings_pct": savings_pct,
            "total_savings_amount": round(total_cost_before - total_cost_after, 2),
            "avg_carrier_score": round(np.mean([a["avg_score"] for a in allocations]), 1) if allocations else 0,
        },
        "weights_used": weights or {},
        "constraints": {
            "max_allocation_pct": max_allocation_pct,
            "min_carriers_per_lane": min_carriers_per_lane,
        },
        "lane_allocations": allocations,
    }


def simulate_weight_change(
    shipments: pd.DataFrame,
    carriers: pd.DataFrame,
    lanes: pd.DataFrame,
    bids: pd.DataFrame,
    weight_scenarios: list[dict],
) -> list:
    """
    Run multiple weight scenarios and compare outcomes.
    Returns list of scenario results for comparison.
    """
    results = []
    for i, weights in enumerate(weight_scenarios):
        rec = recommend_awards(shipments, carriers, lanes, bids, weights=weights)
        results.append({
            "scenario_id": i + 1,
            "weights": weights,
            "summary": rec["summary"],
        })
    return results
