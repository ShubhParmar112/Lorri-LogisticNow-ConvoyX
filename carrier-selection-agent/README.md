# 🚛 CarrierIQ — AI-Powered Carrier Selection Agent

An intelligent procurement co-pilot that evaluates, scores, and recommends optimal carrier allocation strategies using AI-powered analytics.

## Problem Statement

Carrier selection in procurement lacks a structured, data-driven decision-making system. Teams rely on Excel sheets, tribal knowledge, and manual comparison — a process that is slow, inconsistent, and difficult to scale.

**CarrierIQ** solves this with an AI-powered agent that:
- Scores carriers across 5 dimensions (cost, reliability, performance, experience, compliance)
- Ranks carriers per lane using intelligent algorithms
- Recommends optimal award allocation with cost savings
- Answers natural language procurement questions via an AI agent

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Web Dashboard                       │
│   Dashboard │ Lane Rankings │ Award Simulator │ Chat │
└──────────────────────┬──────────────────────────────┘
                       │ REST API
┌──────────────────────┴──────────────────────────────┐
│                 FastAPI Server                        │
│  ┌──────────┐ ┌──────────┐ ┌─────────────┐          │
│  │ Scoring  │ │ Ranking  │ │ Recommender │          │
│  │ Engine   │ │ System   │ │ Engine      │          │
│  └────┬─────┘ └────┬─────┘ └──────┬──────┘          │
│       │             │              │                  │
│  ┌────┴─────────────┴──────────────┴──────┐          │
│  │         AI Agent (NL Q&A Layer)         │          │
│  └─────────────────────────────────────────┘          │
│  ┌─────────────────────────────────────────┐          │
│  │      Synthetic Data Layer (CSV)          │          │
│  │  Carriers │ Lanes │ Shipments │ Bids     │          │
│  └─────────────────────────────────────────┘          │
└──────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites
- Python 3.10+

### Install & Run
```bash
cd carrier-selection-agent
pip install -r backend/requirements.txt
python backend/main.py
```

Open **http://localhost:8000** in your browser.

## Features

### 1. Procurement Intelligence Dashboard
- KPI cards: carriers, on-time rate, cost, ratings
- Tier distribution (Preferred / Approved / Under Review)
- Score distribution, monthly trends, fleet type charts
- Top 5 carrier leaderboard

### 2. Lane-Level Carrier Rankings
- Select any lane (25 Indian city pairs)
- See ranked carriers with composite scores
- Radar chart comparing top 3 carriers
- Score breakdown: cost, reliability, performance, experience, compliance

### 3. Award Recommendation Simulator
- Adjust scoring weights with interactive sliders
- Run simulations to see optimal allocation
- Cost savings analysis (baseline vs. optimized)
- Per-lane allocation breakdown with visual bars

### 4. AI Agent (Natural Language Q&A)
- Ask: "Who's the best carrier for Mumbai to Delhi?"
- Ask: "Compare BlueFreight vs Apex Road Freight"
- Ask: "Which carriers are risky?"
- Ask: "Explain TruckNation's score"
- Rich formatted responses with data-driven insights

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, Pandas, NumPy, scikit-learn |
| Frontend | HTML5, CSS3, JavaScript, Chart.js |
| AI Agent | Rule-based NLU with data-driven responses |
| Data | Synthetic (20 carriers, 25 lanes, 5000+ shipments) |

## Project Structure

```
carrier-selection-agent/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── data_generator.py    # Synthetic data generation
│   ├── scoring_engine.py    # Multi-criteria carrier scoring
│   ├── ranking_system.py    # Lane-level ranking
│   ├── recommender.py       # Award recommendation engine
│   └── agent.py             # AI agent (NL Q&A)
├── frontend/
│   ├── index.html           # Dashboard SPA
│   ├── css/styles.css       # Premium dark-mode UI
│   └── js/
│       ├── app.js           # Main application logic
│       ├── charts.js        # Chart.js utilities
│       └── api.js           # API client
├── data/                    # Auto-generated CSVs
└── README.md
```

## Team

Built for the LogisticsNow LoRRI's AI Hackathon 2025.
