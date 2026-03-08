"""
Synthetic Data Generator for Carrier Selection Agent.
Generates realistic logistics data: carriers, lanes, shipments, and bids.
"""

import pandas as pd
import numpy as np
import os, json

SEED = 42
np.random.seed(SEED)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

# ─── Carrier profiles ────────────────────────────────────────────────────────

CARRIER_PROFILES = [
    {"name": "BlueFreight Logistics",   "type": "FTL",     "fleet": 320, "years": 18, "certs": ["ISO 9001","GDP"],        "region": "North"},
    {"name": "SwiftHaul Transport",     "type": "FTL",     "fleet": 185, "years": 12, "certs": ["ISO 9001"],              "region": "North"},
    {"name": "GreenLine Carriers",      "type": "LTL",     "fleet": 95,  "years": 8,  "certs": ["ISO 14001"],             "region": "South"},
    {"name": "Apex Road Freight",       "type": "FTL",     "fleet": 410, "years": 22, "certs": ["ISO 9001","AEO"],        "region": "West"},
    {"name": "NovaTrans India",         "type": "Express", "fleet": 60,  "years": 5,  "certs": [],                        "region": "North"},
    {"name": "Pinnacle Movers",         "type": "FTL",     "fleet": 250, "years": 15, "certs": ["ISO 9001","GDP"],        "region": "South"},
    {"name": "RoadStar Express",        "type": "Express", "fleet": 130, "years": 10, "certs": ["ISO 9001"],              "region": "East"},
    {"name": "TruckNation Pvt Ltd",     "type": "FTL",     "fleet": 500, "years": 25, "certs": ["ISO 9001","ISO 14001","AEO"], "region": "North"},
    {"name": "QuickShip Logistics",     "type": "LTL",     "fleet": 70,  "years": 6,  "certs": [],                        "region": "West"},
    {"name": "SteadyHaul Freight",      "type": "FTL",     "fleet": 290, "years": 20, "certs": ["ISO 9001","GDP"],        "region": "South"},
    {"name": "MetroLink Transport",     "type": "LTL",     "fleet": 110, "years": 9,  "certs": ["ISO 9001"],              "region": "East"},
    {"name": "Continental Carriers",    "type": "FTL",     "fleet": 380, "years": 17, "certs": ["ISO 9001","AEO"],        "region": "West"},
    {"name": "FastTrack Movers",        "type": "Express", "fleet": 45,  "years": 3,  "certs": [],                        "region": "North"},
    {"name": "ShieldFreight Corp",      "type": "FTL",     "fleet": 200, "years": 14, "certs": ["ISO 9001","GDP","ISO 14001"], "region": "South"},
    {"name": "EagleHaul Logistics",     "type": "FTL",     "fleet": 340, "years": 19, "certs": ["ISO 9001"],              "region": "East"},
    {"name": "PrimeCargo Solutions",    "type": "LTL",     "fleet": 85,  "years": 7,  "certs": ["ISO 14001"],             "region": "West"},
    {"name": "VelocityFreight",         "type": "Express", "fleet": 55,  "years": 4,  "certs": [],                        "region": "North"},
    {"name": "OmniTruck Services",      "type": "FTL",     "fleet": 270, "years": 16, "certs": ["ISO 9001","GDP"],        "region": "South"},
    {"name": "CargoWave Transport",     "type": "LTL",     "fleet": 100, "years": 11, "certs": ["ISO 9001"],              "region": "East"},
    {"name": "TitanRoad Logistics",     "type": "FTL",     "fleet": 450, "years": 23, "certs": ["ISO 9001","AEO","GDP"],  "region": "West"},
]

# ─── Indian city pairs as lanes ──────────────────────────────────────────────

LANE_DEFS = [
    ("Mumbai",    "Delhi",      1400, "North-West"),
    ("Delhi",     "Kolkata",    1500, "North-East"),
    ("Chennai",   "Bangalore",  350,  "South"),
    ("Mumbai",    "Ahmedabad",  530,  "West"),
    ("Delhi",     "Jaipur",     280,  "North"),
    ("Hyderabad", "Pune",       560,  "South-West"),
    ("Kolkata",   "Guwahati",   1000, "East"),
    ("Bangalore", "Hyderabad",  570,  "South"),
    ("Mumbai",    "Pune",       150,  "West"),
    ("Delhi",     "Lucknow",    550,  "North"),
    ("Chennai",   "Mumbai",     1330, "South-West"),
    ("Ahmedabad", "Indore",     400,  "West"),
    ("Pune",      "Nagpur",     720,  "Central"),
    ("Jaipur",    "Ahmedabad",  670,  "North-West"),
    ("Lucknow",   "Patna",      540,  "North-East"),
    ("Hyderabad", "Chennai",    630,  "South"),
    ("Bangalore", "Kochi",      560,  "South"),
    ("Kolkata",   "Bhubaneswar",440,  "East"),
    ("Delhi",     "Chandigarh", 250,  "North"),
    ("Mumbai",    "Nagpur",     840,  "Central"),
    ("Chennai",   "Coimbatore", 510,  "South"),
    ("Pune",      "Bangalore",  840,  "South-West"),
    ("Indore",    "Bhopal",     200,  "Central"),
    ("Guwahati",  "Siliguri",   570,  "East"),
    ("Kochi",     "Trivandrum", 210,  "South"),
]


def generate_carriers() -> pd.DataFrame:
    """Generate carrier master data."""
    rows = []
    for i, c in enumerate(CARRIER_PROFILES):
        rows.append({
            "carrier_id": f"CR{i+1:03d}",
            "name": c["name"],
            "type": c["type"],
            "fleet_size": c["fleet"],
            "years_experience": c["years"],
            "certifications": ",".join(c["certs"]) if c["certs"] else "None",
            "home_region": c["region"],
            "insurance_coverage_lakhs": int(np.random.choice([50, 100, 200, 500], p=[0.2, 0.35, 0.3, 0.15])),
        })
    return pd.DataFrame(rows)


def generate_lanes() -> pd.DataFrame:
    """Generate lane master data."""
    rows = []
    for i, (orig, dest, dist, region) in enumerate(LANE_DEFS):
        rows.append({
            "lane_id": f"LN{i+1:03d}",
            "origin": orig,
            "destination": dest,
            "distance_km": dist,
            "region": region,
            "avg_market_rate_per_kg": round(np.random.uniform(1.5, 6.0) * (dist / 500), 2),
        })
    return pd.DataFrame(rows)


def generate_shipments(carriers: pd.DataFrame, lanes: pd.DataFrame, n: int = 5000) -> pd.DataFrame:
    """Generate historical shipment records."""
    rows = []
    carrier_ids = carriers["carrier_id"].tolist()
    lane_ids = lanes["lane_id"].tolist()

    for _ in range(n):
        cid = np.random.choice(carrier_ids)
        lid = np.random.choice(lane_ids)
        carrier = carriers[carriers["carrier_id"] == cid].iloc[0]
        lane = lanes[lanes["lane_id"] == lid].iloc[0]

        # Better carriers (more experience, bigger fleet) get better baselines
        exp_factor = min(carrier["years_experience"] / 25, 1.0)
        fleet_factor = min(carrier["fleet_size"] / 500, 1.0)
        # Higher baseline (0.3) + tighter spread so most carriers score well
        quality = 0.3 + 0.3 * exp_factor + 0.2 * fleet_factor + 0.2 * np.random.random()

        base_rate = lane["avg_market_rate_per_kg"]
        on_time = min(99, max(60, 75 + quality * 22 + np.random.normal(0, 4)))
        damage_rate = max(0, min(6, 3 - quality * 2.5 + np.random.normal(0, 0.8)))
        transit_days = max(1, int(lane["distance_km"] / (350 + quality * 200) + np.random.normal(0, 0.4)))
        price_per_kg = round(base_rate * (1.15 - quality * 0.3 + np.random.normal(0, 0.08)), 2)
        weight_kg = int(np.random.choice([500, 1000, 2000, 5000, 10000, 15000], p=[0.1, 0.2, 0.25, 0.25, 0.15, 0.05]))

        month = np.random.randint(1, 13)
        year = np.random.choice([2023, 2024, 2025], p=[0.3, 0.4, 0.3])

        rows.append({
            "shipment_id": f"SH{len(rows)+1:05d}",
            "carrier_id": cid,
            "lane_id": lid,
            "year": year,
            "month": month,
            "weight_kg": weight_kg,
            "price_per_kg": max(0.5, price_per_kg),
            "total_cost": round(max(0.5, price_per_kg) * weight_kg, 2),
            "transit_days": transit_days,
            "on_time_delivery": 1 if np.random.random() * 100 < on_time else 0,
            "damage_reported": 1 if np.random.random() * 100 < damage_rate else 0,
            "customer_rating": round(min(5.0, max(1.0, 3.0 + quality * 1.8 + np.random.normal(0, 0.5))), 1),
        })

    return pd.DataFrame(rows)


def generate_bids(carriers: pd.DataFrame, lanes: pd.DataFrame, n_lanes: int = 15) -> pd.DataFrame:
    """Generate carrier bids for upcoming procurement round."""
    rows = []
    bid_lanes = lanes.sample(n=min(n_lanes, len(lanes)), random_state=SEED)

    for _, lane in bid_lanes.iterrows():
        # 5-10 carriers bid per lane
        n_bidders = np.random.randint(5, min(11, len(carriers) + 1))
        bidding_carriers = carriers.sample(n=n_bidders, random_state=np.random.randint(10000))

        for _, carrier in bidding_carriers.iterrows():
            exp_factor = min(carrier["years_experience"] / 25, 1.0)
            fleet_factor = min(carrier["fleet_size"] / 500, 1.0)
            quality = 0.4 * exp_factor + 0.3 * fleet_factor + 0.3 * np.random.random()

            base = lane["avg_market_rate_per_kg"]
            bid_price = round(base * (1.15 - quality * 0.3 + np.random.normal(0, 0.08)), 2)
            promised_transit = max(1, int(lane["distance_km"] / (350 + quality * 150) + np.random.normal(0, 0.3)))

            rows.append({
                "bid_id": f"BD{len(rows)+1:04d}",
                "lane_id": lane["lane_id"],
                "carrier_id": carrier["carrier_id"],
                "bid_price_per_kg": max(0.5, bid_price),
                "promised_transit_days": promised_transit,
                "capacity_tons_per_month": int(np.random.choice([50, 100, 200, 500]) * (0.5 + fleet_factor)),
                "valid_until": "2025-12-31",
            })

    return pd.DataFrame(rows)


def generate_all():
    """Generate all datasets and save to CSV."""
    os.makedirs(DATA_DIR, exist_ok=True)

    carriers = generate_carriers()
    lanes = generate_lanes()
    shipments = generate_shipments(carriers, lanes)
    bids = generate_bids(carriers, lanes)

    carriers.to_csv(os.path.join(DATA_DIR, "carriers.csv"), index=False)
    lanes.to_csv(os.path.join(DATA_DIR, "lanes.csv"), index=False)
    shipments.to_csv(os.path.join(DATA_DIR, "shipments.csv"), index=False)
    bids.to_csv(os.path.join(DATA_DIR, "bids.csv"), index=False)

    print(f"Generated: {len(carriers)} carriers, {len(lanes)} lanes, {len(shipments)} shipments, {len(bids)} bids")
    return carriers, lanes, shipments, bids


if __name__ == "__main__":
    generate_all()
