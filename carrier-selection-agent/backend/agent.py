"""
LLM Agent Layer
Natural language Q&A over carrier data + LLM-based explanations.
Uses a function-calling pattern to answer procurement questions.
"""

import json
import pandas as pd
import numpy as np
from scoring_engine import compute_carrier_stats, score_carriers
from ranking_system import rank_carriers_for_lane


class CarrierAgent:
    """
    AI Agent that answers natural language questions about carriers,
    lanes, and procurement decisions. Uses rule-based NLU + data queries
    to provide intelligent responses with explanations.
    """

    def __init__(self, carriers, lanes, shipments, bids):
        self.carriers = carriers
        self.lanes = lanes
        self.shipments = shipments
        self.bids = bids
        self._build_indexes()

    def _build_indexes(self):
        """Pre-compute useful indexes."""
        self.carrier_names = {
            r["carrier_id"]: r["name"] for _, r in self.carriers.iterrows()
        }
        self.lane_labels = {
            r["lane_id"]: f"{r['origin']} → {r['destination']}"
            for _, r in self.lanes.iterrows()
        }
        self.global_stats = compute_carrier_stats(self.shipments, self.carriers)

    def ask(self, question: str) -> dict:
        """
        Process a natural language question and return an answer.
        Returns: {"answer": str, "data": optional dict/list, "chart_type": optional str}
        """
        q = question.lower().strip()

        # Route to the appropriate handler
        if any(w in q for w in ["best carrier", "top carrier", "recommend carrier", "who should"]):
            return self._handle_best_carrier(q)
        elif any(w in q for w in ["compare", "versus", "vs", "difference between"]):
            return self._handle_compare(q)
        elif any(w in q for w in ["risk", "risky", "unreliable", "worst"]):
            return self._handle_risk(q)
        elif any(w in q for w in ["cost", "cheapest", "expensive", "price", "saving"]):
            return self._handle_cost(q)
        elif any(w in q for w in ["lane", "route", "origin", "destination"]):
            return self._handle_lane_info(q)
        elif any(w in q for w in ["explain", "why", "how is", "score breakdown", "scoring"]):
            return self._handle_explain(q)
        elif any(w in q for w in ["summary", "overview", "dashboard", "kpi", "how many"]):
            return self._handle_summary(q)
        elif any(w in q for w in ["on-time", "on time", "delivery", "reliable"]):
            return self._handle_reliability(q)
        else:
            return self._handle_general(q)

    def _find_carrier_in_query(self, q: str):
        """Find carrier mentioned in query."""
        for cid, name in self.carrier_names.items():
            if name.lower() in q or cid.lower() in q:
                return cid, name
        # Partial match
        for cid, name in self.carrier_names.items():
            words = name.lower().split()
            if any(w in q for w in words if len(w) > 3):
                return cid, name
        return None, None

    def _find_lane_in_query(self, q: str):
        """Find lane mentioned in query. Prioritizes matching both origin+destination."""
        # Pass 1: Try to match lanes where BOTH origin AND destination appear in query
        for lid, label in self.lane_labels.items():
            lane_row = self.lanes[self.lanes["lane_id"] == lid].iloc[0]
            origin = lane_row["origin"].lower()
            dest = lane_row["destination"].lower()
            if origin in q and dest in q:
                return lid, label

        # Pass 2: Score lanes by how well they match (prefer origin match)
        best_lid, best_label, best_score = None, None, 0
        for lid, label in self.lane_labels.items():
            lane_row = self.lanes[self.lanes["lane_id"] == lid].iloc[0]
            origin = lane_row["origin"].lower()
            dest = lane_row["destination"].lower()
            score = 0
            if len(origin) > 3 and origin in q:
                score += 2  # origin match is stronger
            if len(dest) > 3 and dest in q:
                score += 1
            if score > best_score:
                best_score = score
                best_lid = lid
                best_label = label

        if best_lid:
            return best_lid, best_label
        return None, None

    def _handle_best_carrier(self, q: str) -> dict:
        lane_id, lane_label = self._find_lane_in_query(q)

        if lane_id:
            ranking = rank_carriers_for_lane(self.shipments, self.carriers, lane_id, self.bids)
            if not ranking["ranked_carriers"]:
                return {"answer": f"No carrier data available for {lane_label}.", "data": None}

            top = ranking["ranked_carriers"][:3]
            lines = [f"**Top carriers for {lane_label}:**\n"]
            for c in top:
                lines.append(
                    f"**#{c['rank']} {c['name']}** — Score: {c['composite_score']}/100 | "
                    f"On-time: {c['on_time_rate']}% | "
                    f"₹{c['avg_price_per_kg']}/kg | "
                    f"Rating: {c['avg_rating']}/5 | Tier: {c['tier']}"
                )

            explanation = self._generate_explanation(top[0], lane_label)
            lines.append(f"\n💡 **Why #{top[0]['name']}?** {explanation}")

            return {
                "answer": "\n".join(lines),
                "data": top,
                "chart_type": "radar",
            }
        else:
            # Global best
            scored = score_carriers(self.global_stats)
            top3 = scored.head(3)
            lines = ["**Top carriers overall:**\n"]
            for _, r in top3.iterrows():
                lines.append(
                    f"**{r['name']}** — Score: {r['composite_score']}/100 | "
                    f"On-time: {r['on_time_rate']}% | "
                    f"₹{r['avg_price_per_kg']}/kg"
                )
            return {"answer": "\n".join(lines), "data": top3[["name", "composite_score", "on_time_rate", "avg_price_per_kg"]].to_dict("records")}

    def _handle_compare(self, q: str) -> dict:
        # Find two carriers
        found = []
        for cid, name in self.carrier_names.items():
            words = name.lower().split()
            if any(w in q for w in words if len(w) > 3):
                found.append((cid, name))
            if len(found) >= 2:
                break

        if len(found) < 2:
            return {"answer": "Please mention two carrier names to compare. Example: *Compare BlueFreight vs SwiftHaul*", "data": None}

        scored = score_carriers(self.global_stats)
        c1 = scored[scored["carrier_id"] == found[0][0]]
        c2 = scored[scored["carrier_id"] == found[1][0]]

        if c1.empty or c2.empty:
            return {"answer": "Could not find data for one of the carriers.", "data": None}

        c1, c2 = c1.iloc[0], c2.iloc[0]
        dims = ["cost_score", "reliability_score", "performance_score", "experience_score", "compliance_score", "composite_score"]
        lines = [f"**{c1['name']} vs {c2['name']}:**\n"]
        lines.append("| Metric | {} | {} |".format(c1['name'].split()[0], c2['name'].split()[0]))
        lines.append("|---|---|---|")

        labels = {"cost_score": "💰 Cost", "reliability_score": "🎯 Reliability", "performance_score": "⚡ Performance",
                  "experience_score": "🏢 Experience", "compliance_score": "✅ Compliance", "composite_score": "🏆 **Overall**"}

        for d in dims:
            v1, v2 = c1[d], c2[d]
            flag1 = " ✓" if v1 > v2 else ""
            flag2 = " ✓" if v2 > v1 else ""
            lines.append(f"| {labels[d]} | {v1}{flag1} | {v2}{flag2} |")

        winner = c1['name'] if c1['composite_score'] > c2['composite_score'] else c2['name']
        lines.append(f"\n💡 **{winner}** has the higher overall score.")

        comparison_data = {
            "carriers": [c1["name"], c2["name"]],
            "scores": {d: [float(c1[d]), float(c2[d])] for d in dims}
        }
        return {"answer": "\n".join(lines), "data": comparison_data, "chart_type": "comparison"}

    def _handle_risk(self, q: str) -> dict:
        scored = score_carriers(self.global_stats)
        risky = scored.nsmallest(5, "reliability_score")
        lines = ["**⚠️ Carriers with highest risk (lowest reliability):**\n"]
        for _, r in risky.iterrows():
            lines.append(
                f"**{r['name']}** — Reliability: {r['reliability_score']}/100 | "
                f"On-time: {r['on_time_rate']}% | Damage rate: {r['damage_rate']}%"
            )
        return {"answer": "\n".join(lines), "data": risky[["name", "reliability_score", "on_time_rate", "damage_rate"]].to_dict("records")}

    def _handle_cost(self, q: str) -> dict:
        lane_id, lane_label = self._find_lane_in_query(q)
        if lane_id:
            stats = compute_carrier_stats(self.shipments, self.carriers, lane_id=lane_id)
            if stats.empty:
                return {"answer": f"No data for {lane_label}.", "data": None}
            cheapest = stats.nsmallest(5, "avg_price_per_kg")
            lines = [f"**Cheapest carriers for {lane_label}:**\n"]
            for _, r in cheapest.iterrows():
                lines.append(f"**{r['name']}** — ₹{r['avg_price_per_kg']}/kg | On-time: {r['on_time_rate']}%")
            lines.append("\n⚠️ *Cheapest isn't always best — check reliability scores too!*")
            return {"answer": "\n".join(lines), "data": cheapest[["name", "avg_price_per_kg", "on_time_rate"]].to_dict("records")}
        else:
            stats = self.global_stats
            cheapest = stats.nsmallest(5, "avg_price_per_kg")
            lines = ["**Most cost-effective carriers overall:**\n"]
            for _, r in cheapest.iterrows():
                lines.append(f"**{r['name']}** — ₹{r['avg_price_per_kg']}/kg")
            return {"answer": "\n".join(lines), "data": cheapest[["name", "avg_price_per_kg"]].to_dict("records")}

    def _handle_lane_info(self, q: str) -> dict:
        lane_id, lane_label = self._find_lane_in_query(q)
        if lane_id:
            lane = self.lanes[self.lanes["lane_id"] == lane_id].iloc[0]
            stats = compute_carrier_stats(self.shipments, self.carriers, lane_id=lane_id)
            n_carriers = len(stats)
            n_shipments = len(self.shipments[self.shipments["lane_id"] == lane_id])
            avg_rate = stats["avg_price_per_kg"].mean() if not stats.empty else 0
            avg_otd = stats["on_time_rate"].mean() if not stats.empty else 0

            lines = [
                f"**Lane: {lane_label}**\n",
                f"📏 Distance: {lane['distance_km']} km",
                f"🏷️ Market rate: ₹{lane['avg_market_rate_per_kg']}/kg",
                f"🚛 Active carriers: {n_carriers}",
                f"📦 Historical shipments: {n_shipments}",
                f"💰 Avg carrier rate: ₹{avg_rate:.2f}/kg",
                f"🎯 Avg on-time rate: {avg_otd:.1f}%",
            ]
            return {"answer": "\n".join(lines), "data": {"lane_id": lane_id, "origin": lane["origin"], "destination": lane["destination"]}}
        else:
            lines = ["**Available lanes:**\n"]
            for _, l in self.lanes.iterrows():
                lines.append(f"• {l['lane_id']}: {l['origin']} → {l['destination']} ({l['distance_km']} km)")
            return {"answer": "\n".join(lines), "data": self.lanes[["lane_id", "origin", "destination", "distance_km"]].to_dict("records")}

    def _handle_explain(self, q: str) -> dict:
        cid, cname = self._find_carrier_in_query(q)
        if not cid:
            return {"answer": "Please specify a carrier name. Example: *Explain BlueFreight's score*", "data": None}

        scored = score_carriers(self.global_stats)
        carrier = scored[scored["carrier_id"] == cid]
        if carrier.empty:
            return {"answer": f"No data for {cname}.", "data": None}

        c = carrier.iloc[0]
        breakdown = c["score_breakdown"]

        lines = [f"**Score Explanation for {cname}:**\n",
                 f"🏆 **Overall Score: {c['composite_score']}/100**\n"]

        icons = {"cost": "💰", "reliability": "🎯", "performance": "⚡", "experience": "🏢", "compliance": "✅"}
        for dim, data in breakdown.items():
            lines.append(f"{icons.get(dim, '•')} **{dim.title()}**: {data['score']}/100 × {data['weight']:.0%} = {data['weighted']} pts")

        # Natural language explanation
        strongest = max(breakdown.items(), key=lambda x: x[1]["score"])
        weakest = min(breakdown.items(), key=lambda x: x[1]["score"])
        lines.append(f"\n💡 **{cname}** excels in **{strongest[0]}** ({strongest[1]['score']}/100) "
                     f"but has room to improve in **{weakest[0]}** ({weakest[1]['score']}/100).")

        if c["on_time_rate"] >= 85:
            lines.append(f"✅ Strong on-time delivery rate of {c['on_time_rate']}%.")
        elif c["on_time_rate"] < 70:
            lines.append(f"⚠️ On-time rate of {c['on_time_rate']}% is below the 70% threshold — potential risk.")

        if c["damage_rate"] > 3:
            lines.append(f"⚠️ Damage rate of {c['damage_rate']}% is above acceptable levels.")

        return {"answer": "\n".join(lines), "data": breakdown, "chart_type": "breakdown"}

    def _handle_reliability(self, q: str) -> dict:
        scored = score_carriers(self.global_stats)
        reliable = scored.nlargest(5, "reliability_score")
        lines = ["**Most reliable carriers:**\n"]
        for _, r in reliable.iterrows():
            lines.append(
                f"**{r['name']}** — Reliability: {r['reliability_score']}/100 | "
                f"On-time: {r['on_time_rate']}% | Damage: {r['damage_rate']}%"
            )
        return {"answer": "\n".join(lines), "data": reliable[["name", "reliability_score", "on_time_rate", "damage_rate"]].to_dict("records")}

    def _handle_summary(self, q: str) -> dict:
        n_carriers = len(self.carriers)
        n_lanes = len(self.lanes)
        n_shipments = len(self.shipments)
        n_bids = len(self.bids)
        avg_otd = self.shipments["on_time_delivery"].mean() * 100
        avg_cost = self.shipments["price_per_kg"].mean()
        avg_rating = self.shipments["customer_rating"].mean()

        lines = [
            "**📊 Procurement Dashboard Summary:**\n",
            f"🚛 **{n_carriers}** carriers | **{n_lanes}** lanes | **{n_shipments:,}** shipments",
            f"📝 **{n_bids}** active bids in procurement round",
            f"🎯 Avg on-time delivery: **{avg_otd:.1f}%**",
            f"💰 Avg cost: **₹{avg_cost:.2f}/kg**",
            f"⭐ Avg rating: **{avg_rating:.1f}/5**",
        ]
        return {
            "answer": "\n".join(lines),
            "data": {
                "carriers": n_carriers, "lanes": n_lanes, "shipments": n_shipments,
                "bids": n_bids, "avg_otd": round(avg_otd, 1), "avg_cost": round(avg_cost, 2),
            }
        }

    def _handle_general(self, q: str) -> dict:
        return {
            "answer": (
                "I can help you with carrier procurement decisions! Try asking:\n\n"
                "• **\"Who is the best carrier for Mumbai to Delhi?\"**\n"
                "• **\"Compare BlueFreight vs Apex Road Freight\"**\n"
                "• **\"Which carriers are risky?\"**\n"
                "• **\"What is the cheapest option for Chennai to Bangalore?\"**\n"
                "• **\"Explain TruckNation's score\"**\n"
                "• **\"Show me a summary\"**\n"
                "• **\"List all lanes\"**\n"
                "• **\"Most reliable carriers?\"**"
            ),
            "data": None
        }

    def _generate_explanation(self, carrier: dict, lane_label: str) -> str:
        """Generate a natural language explanation for why a carrier is recommended."""
        reasons = []

        if carrier["on_time_rate"] >= 85:
            reasons.append(f"excellent on-time delivery ({carrier['on_time_rate']}%)")
        if carrier["composite_score"] >= 75:
            reasons.append(f"strong overall score ({carrier['composite_score']}/100)")
        if carrier.get("cost_score", 0) >= 70:
            reasons.append("competitive pricing")
        if carrier.get("reliability_score", 0) >= 70:
            reasons.append("high reliability")
        if carrier["avg_rating"] >= 4.0:
            reasons.append(f"high customer satisfaction ({carrier['avg_rating']}/5)")
        if carrier["total_shipments"] >= 50:
            reasons.append(f"proven track record ({carrier['total_shipments']} shipments)")

        if not reasons:
            reasons.append("balanced performance across all metrics")

        return f"Recommended for {lane_label} due to {', '.join(reasons)}."
