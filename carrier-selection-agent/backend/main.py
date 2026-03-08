"""
FastAPI Server for Carrier Selection Agent
Serves the REST API + static frontend files.
"""

import os, sys, json
from pathlib import Path
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional

# Add backend dir to path
sys.path.insert(0, os.path.dirname(__file__))

from data_generator import generate_all
from scoring_engine import compute_carrier_stats, score_carriers, DEFAULT_WEIGHTS
from ranking_system import rank_carriers_for_lane, rank_all_lanes
from recommender import recommend_awards, simulate_weight_change
from agent import CarrierAgent

# ─── Initialize ──────────────────────────────────────────────────────────────

DATA_DIR = Path(__file__).parent.parent / "data"
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

# Generate data if not exists
if not (DATA_DIR / "carriers.csv").exists():
    print("Generating synthetic data...")
    generate_all()

import pandas as pd
carriers = pd.read_csv(DATA_DIR / "carriers.csv")
lanes = pd.read_csv(DATA_DIR / "lanes.csv")
shipments = pd.read_csv(DATA_DIR / "shipments.csv")
bids = pd.read_csv(DATA_DIR / "bids.csv")

# Init agent
agent = CarrierAgent(carriers, lanes, shipments, bids)

# ─── FastAPI App ─────────────────────────────────────────────────────────────

app = FastAPI(title="Carrier Selection Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Pydantic Models ─────────────────────────────────────────────────────────

class WeightsInput(BaseModel):
    cost: float = 0.25
    reliability: float = 0.30
    performance: float = 0.20
    experience: float = 0.10
    compliance: float = 0.15

class RecommendInput(BaseModel):
    weights: Optional[WeightsInput] = None
    max_allocation_pct: float = 0.40
    min_carriers_per_lane: int = 2

class AgentQuery(BaseModel):
    question: str

class SimulateInput(BaseModel):
    scenarios: list[dict]

# ─── API Endpoints ───────────────────────────────────────────────────────────

@app.get("/api/dashboard")
def get_dashboard():
    """Dashboard KPIs and summary stats."""
    global_stats = compute_carrier_stats(shipments, carriers)
    scored = score_carriers(global_stats)

    # Tier distribution
    tiers = {"Preferred": 0, "Approved": 0, "Under Review": 0}
    for _, r in scored.iterrows():
        tier = "Preferred" if r["composite_score"] >= 70 else ("Approved" if r["composite_score"] >= 50 else "Under Review")
        tiers[tier] += 1

    # Type distribution
    type_dist = carriers["type"].value_counts().to_dict()

    # Monthly shipment volume
    monthly = shipments.groupby(["year", "month"]).agg(
        count=("shipment_id", "count"),
        avg_cost=("price_per_kg", "mean"),
        otd=("on_time_delivery", "mean"),
    ).reset_index()
    monthly["otd"] = (monthly["otd"] * 100).round(1)
    monthly["avg_cost"] = monthly["avg_cost"].round(2)
    monthly["period"] = monthly.apply(lambda r: f"{int(r['year'])}-{int(r['month']):02d}", axis=1)

    # Top 5 carriers
    top5 = scored.head(5)[["carrier_id", "name", "composite_score", "on_time_rate", "avg_price_per_kg", "avg_rating"]].to_dict("records")

    # Score distribution
    score_dist = {
        "90-100": len(scored[scored["composite_score"] >= 90]),
        "70-89": len(scored[(scored["composite_score"] >= 70) & (scored["composite_score"] < 90)]),
        "50-69": len(scored[(scored["composite_score"] >= 50) & (scored["composite_score"] < 70)]),
        "0-49": len(scored[scored["composite_score"] < 50]),
    }

    return {
        "kpis": {
            "total_carriers": int(len(carriers)),
            "total_lanes": int(len(lanes)),
            "total_shipments": int(len(shipments)),
            "active_bids": int(len(bids)),
            "avg_on_time": round(float(shipments["on_time_delivery"].mean() * 100), 1),
            "avg_cost_per_kg": round(float(shipments["price_per_kg"].mean()), 2),
            "avg_rating": round(float(shipments["customer_rating"].mean()), 1),
            "avg_composite_score": round(float(scored["composite_score"].mean()), 1),
        },
        "tier_distribution": tiers,
        "type_distribution": type_dist,
        "score_distribution": score_dist,
        "monthly_trend": monthly[["period", "count", "avg_cost", "otd"]].to_dict("records"),
        "top_carriers": top5,
    }


@app.get("/api/carriers")
def get_carriers():
    """List all carriers with scores."""
    global_stats = compute_carrier_stats(shipments, carriers)
    scored = score_carriers(global_stats)

    result = []
    for _, r in scored.iterrows():
        result.append({
            "carrier_id": r["carrier_id"],
            "name": r["name"],
            "type": r["type"],
            "fleet_size": int(r["fleet_size"]),
            "years_experience": int(r["years_experience"]),
            "certifications": r["certifications"],
            "composite_score": float(r["composite_score"]),
            "cost_score": float(r["cost_score"]),
            "reliability_score": float(r["reliability_score"]),
            "performance_score": float(r["performance_score"]),
            "experience_score": float(r["experience_score"]),
            "compliance_score": float(r["compliance_score"]),
            "on_time_rate": float(r["on_time_rate"]),
            "damage_rate": float(r["damage_rate"]),
            "avg_price_per_kg": float(r["avg_price_per_kg"]),
            "avg_transit_days": float(r["avg_transit_days"]),
            "avg_rating": float(r["avg_rating"]),
            "total_shipments": int(r["total_shipments"]),
        })
    return {"carriers": result}


@app.get("/api/lanes")
def get_lanes():
    """List all lanes."""
    result = []
    for _, l in lanes.iterrows():
        n_shipments = len(shipments[shipments["lane_id"] == l["lane_id"]])
        n_carriers = shipments[shipments["lane_id"] == l["lane_id"]]["carrier_id"].nunique()
        n_bids = len(bids[bids["lane_id"] == l["lane_id"]])
        result.append({
            "lane_id": l["lane_id"],
            "origin": l["origin"],
            "destination": l["destination"],
            "distance_km": int(l["distance_km"]),
            "region": l["region"],
            "avg_market_rate": float(l["avg_market_rate_per_kg"]),
            "total_shipments": int(n_shipments),
            "active_carriers": int(n_carriers),
            "active_bids": int(n_bids),
        })
    return {"lanes": result}


@app.get("/api/rank/{lane_id}")
def get_lane_ranking(lane_id: str, top_n: int = Query(default=10)):
    """Get ranked carriers for a specific lane."""
    result = rank_carriers_for_lane(shipments, carriers, lane_id, bids, top_n=top_n)
    if not result["ranked_carriers"]:
        raise HTTPException(status_code=404, detail=f"No data for lane {lane_id}")

    lane_info = lanes[lanes["lane_id"] == lane_id]
    if not lane_info.empty:
        l = lane_info.iloc[0]
        result["origin"] = l["origin"]
        result["destination"] = l["destination"]
        result["distance_km"] = int(l["distance_km"])

    return result


@app.post("/api/rank/{lane_id}")
def get_lane_ranking_with_weights(lane_id: str, weights_input: WeightsInput):
    """Get ranked carriers for a lane with custom weights."""
    w = weights_input.model_dump()
    result = rank_carriers_for_lane(shipments, carriers, lane_id, bids, weights=w)
    if not result["ranked_carriers"]:
        raise HTTPException(status_code=404, detail=f"No data for lane {lane_id}")

    lane_info = lanes[lanes["lane_id"] == lane_id]
    if not lane_info.empty:
        l = lane_info.iloc[0]
        result["origin"] = l["origin"]
        result["destination"] = l["destination"]
        result["distance_km"] = int(l["distance_km"])
    return result


@app.post("/api/recommend")
def get_recommendations(input: RecommendInput):
    """Get award recommendations."""
    w = input.weights.model_dump() if input.weights else None
    result = recommend_awards(
        shipments, carriers, lanes, bids,
        weights=w,
        max_allocation_pct=input.max_allocation_pct,
        min_carriers_per_lane=input.min_carriers_per_lane,
    )
    return result


@app.post("/api/simulate")
def simulate_scenarios(input: SimulateInput):
    """Simulate multiple weight scenarios."""
    results = simulate_weight_change(shipments, carriers, lanes, bids, input.scenarios)
    return {"scenarios": results}


@app.post("/api/agent")
def agent_query(query: AgentQuery):
    """Natural language Q&A agent."""
    result = agent.ask(query.question)
    return result


# ─── Serve Frontend ──────────────────────────────────────────────────────────

# Mount static files
if FRONTEND_DIR.exists():
    app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
    app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")

    @app.get("/")
    def serve_frontend():
        return FileResponse(str(FRONTEND_DIR / "index.html"))


if __name__ == "__main__":
    import uvicorn
    print(">> Starting Carrier Selection Agent API on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
