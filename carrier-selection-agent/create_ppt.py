"""
Generate CarrierIQ Hackathon Presentation
Covers all deliverables: Architecture, User Flow, Scoring Engine, Demo, etc.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ─── Color Palette ──────────────────────────────────────────────────────────
DARK_BG = RGBColor(0x0A, 0x0E, 0x1A)
CARD_BG = RGBColor(0x1E, 0x29, 0x3B)
ACCENT_BLUE = RGBColor(0x63, 0x66, 0xF1)
ACCENT_CYAN = RGBColor(0x06, 0xB6, 0xD4)
ACCENT_GREEN = RGBColor(0x10, 0xB9, 0x81)
ACCENT_AMBER = RGBColor(0xF5, 0x9E, 0x0B)
ACCENT_ROSE = RGBColor(0xF4, 0x3F, 0x5E)
ACCENT_PURPLE = RGBColor(0xA8, 0x55, 0xF7)
WHITE = RGBColor(0xF1, 0xF5, 0xF9)
LIGHT_GRAY = RGBColor(0x94, 0xA3, 0xB8)
MID_GRAY = RGBColor(0x64, 0x74, 0x8B)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


# ─── Helper Functions ───────────────────────────────────────────────────────

def set_slide_bg(slide, color=DARK_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_shape(slide, left, top, width, height, fill_color=CARD_BG, border_color=None, radius=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, left, top, width, height, text, font_size=18, color=WHITE, bold=False, alignment=PP_ALIGN.LEFT, font_name="Calibri"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_multiline(slide, left, top, width, height, lines, font_size=16, color=WHITE, line_spacing=1.5, bullet=False):
    """Add multiple lines of text. lines = list of (text, bold, color) or just str."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        if isinstance(line, str):
            text, bld, clr = line, False, color
        else:
            text, bld, clr = line[0], line.get("bold", False) if isinstance(line, dict) else line[1], line.get("color", color) if isinstance(line, dict) else (line[2] if len(line) > 2 else color)

        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        
        if bullet:
            p.text = "  " + text
        else:
            p.text = text
        p.font.size = Pt(font_size)
        p.font.color.rgb = clr
        p.font.bold = bld
        p.font.name = "Calibri"
        p.space_after = Pt(font_size * 0.4)
    return txBox


def add_accent_bar(slide, left, top, width, color=ACCENT_BLUE):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Pt(4))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_card(slide, left, top, width, height, title, body_lines, accent_color=ACCENT_BLUE, icon=""):
    card = add_shape(slide, left, top, width, height, fill_color=CARD_BG, border_color=RGBColor(0x30, 0x3B, 0x50))
    add_accent_bar(slide, left + Pt(1), top + Pt(1), width - Pt(2), accent_color)
    title_text = f"{icon}  {title}" if icon else title
    add_text(slide, left + Pt(16), top + Pt(16), width - Pt(32), Pt(28), title_text, font_size=16, bold=True, color=WHITE)
    add_multiline(slide, left + Pt(16), top + Pt(48), width - Pt(32), height - Pt(64), body_lines, font_size=13, color=LIGHT_GRAY)


def add_slide_number(slide, num, total):
    add_text(slide, Inches(12.2), Inches(7.05), Inches(1), Inches(0.4), f"{num}/{total}", font_size=10, color=MID_GRAY, alignment=PP_ALIGN.RIGHT)


TOTAL_SLIDES = 12

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 1 — Title Slide                                                 ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
set_slide_bg(slide)

# Accent shapes
add_shape(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.06), ACCENT_BLUE)

# Logo area
add_text(slide, Inches(0.8), Inches(1.5), Inches(12), Inches(1),
         "CarrierIQ", font_size=60, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(2.6), Inches(2), ACCENT_BLUE)
add_text(slide, Inches(0.8), Inches(2.8), Inches(10), Inches(0.8),
         "AI-Powered Carrier Selection Agent for Procurement", font_size=28, color=ACCENT_CYAN)

add_multiline(slide, Inches(0.8), Inches(4.0), Inches(8), Inches(2), [
    ("An intelligent procurement co-pilot that evaluates, scores, and recommends", False, LIGHT_GRAY),
    ("optimal carrier allocation strategies using multi-criteria AI analytics.", False, LIGHT_GRAY),
], font_size=18)

# Right side — key stats
add_card(slide, Inches(9), Inches(3.8), Inches(3.5), Inches(3),
         "At a Glance", [
             ("20 Carriers Evaluated", True, WHITE),
             ("25 Indian City-Pair Lanes", False, LIGHT_GRAY),
             ("5,000+ Historical Shipments", False, LIGHT_GRAY),
             ("5-Dimensional Scoring Engine", False, LIGHT_GRAY),
             ("Natural Language AI Agent", False, LIGHT_GRAY),
         ], ACCENT_BLUE, "")

add_text(slide, Inches(0.8), Inches(6.4), Inches(8), Inches(0.5),
         "LogisticsNow LoRRI's AI Hackathon 2025  |  Problem Statement 1: Carrier Selection Agent in Procurement",
         font_size=12, color=MID_GRAY)

add_slide_number(slide, 1, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 2 — Problem Statement                                           ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "The Problem", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_ROSE)

add_text(slide, Inches(0.8), Inches(1.4), Inches(11), Inches(0.8),
         "Carrier selection in procurement lacks a structured, data-driven decision-making system.",
         font_size=20, color=ACCENT_CYAN)

# Pain points cards
pain_points = [
    ("Manual Process", "Teams rely on Excel sheets and fragmented historical data to compare carriers", ACCENT_ROSE),
    ("Tribal Knowledge", "Decisions are reactive and depend on individual experience, not analytics", ACCENT_AMBER),
    ("No Standardization", "No system to normalize bids across different formats and structures", ACCENT_PURPLE),
    ("Limited Visibility", "Cannot predict service risk, delivery reliability, or optimal allocation", ACCENT_BLUE),
]

for i, (title, desc, color) in enumerate(pain_points):
    x = Inches(0.8 + (i % 2) * 6)
    y = Inches(2.6 + (i // 2) * 2.2)
    add_card(slide, x, y, Inches(5.5), Inches(1.8), title, [
        (desc, False, LIGHT_GRAY),
    ], color, "")

add_slide_number(slide, 2, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 3 — Our Solution                                                ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "Our Solution: CarrierIQ", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_GREEN)

add_text(slide, Inches(0.8), Inches(1.4), Inches(11), Inches(0.6),
         "An AI-powered Procurement Co-Pilot Agent that evaluates carriers and recommends optimal award decisions.",
         font_size=18, color=LIGHT_GRAY)

features = [
    ("Carrier Scoring Engine", "Multi-criteria weighted scoring across 5 dimensions: Cost, Reliability, Performance, Experience, Compliance", ACCENT_BLUE, "Score"),
    ("Lane-Level Rankings", "Rank carriers per lane using intelligent algorithms with configurable weights and real bid data", ACCENT_CYAN, "Rank"),
    ("Award Simulator", "Simulate allocation scenarios with adjustable weights and see cost savings vs. baseline", ACCENT_GREEN, "Simulate"),
    ("AI Agent (NL Q&A)", "Natural language interface — ask questions like 'Who is the best carrier for Delhi to Lucknow?'", ACCENT_PURPLE, "Ask"),
    ("Model Explainability", "Full score breakdown with per-dimension weighted contributions and natural language explanations", ACCENT_AMBER, "Explain"),
    ("Risk Assessment", "Identify at-risk carriers with low reliability scores and high damage rates", ACCENT_ROSE, "Alert"),
]

for i, (title, desc, color, label) in enumerate(features):
    col = i % 3
    row = i // 3
    x = Inches(0.8 + col * 4)
    y = Inches(2.3 + row * 2.4)
    add_card(slide, x, y, Inches(3.7), Inches(2.0), title, [
        (desc, False, LIGHT_GRAY),
    ], color)

add_slide_number(slide, 3, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 4 — Architecture Diagram                                        ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "System Architecture", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_BLUE)

# Frontend layer
add_shape(slide, Inches(1.5), Inches(1.6), Inches(10.3), Inches(1.3), RGBColor(0x1A, 0x25, 0x44), RGBColor(0x63, 0x66, 0xF1))
add_text(slide, Inches(1.8), Inches(1.7), Inches(3), Inches(0.4), "FRONTEND", font_size=12, color=ACCENT_BLUE, bold=True)

fe_items = ["Dashboard", "Lane Rankings", "Award Simulator", "AI Chat Agent"]
for i, item in enumerate(fe_items):
    x = Inches(1.8 + i * 2.5)
    add_shape(slide, x, Inches(2.15), Inches(2.1), Inches(0.55), RGBColor(0x25, 0x33, 0x55), RGBColor(0x40, 0x50, 0x70))
    add_text(slide, x + Pt(8), Inches(2.2), Inches(2), Inches(0.45), item, font_size=13, color=WHITE, alignment=PP_ALIGN.CENTER)

# Arrow down
add_text(slide, Inches(6.2), Inches(2.95), Inches(1), Inches(0.4), "REST API", font_size=11, color=MID_GRAY, alignment=PP_ALIGN.CENTER)
arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(6.4), Inches(3.25), Inches(0.5), Inches(0.4))
arrow.fill.solid()
arrow.fill.fore_color.rgb = ACCENT_BLUE
arrow.line.fill.background()

# Backend layer
add_shape(slide, Inches(1.5), Inches(3.8), Inches(10.3), Inches(2.6), RGBColor(0x14, 0x1E, 0x33), RGBColor(0x06, 0xB6, 0xD4))
add_text(slide, Inches(1.8), Inches(3.9), Inches(4), Inches(0.4), "BACKEND — FastAPI + Python", font_size=12, color=ACCENT_CYAN, bold=True)

# Backend modules
be_modules = [
    ("Scoring Engine", "Multi-criteria\nweighted scoring", ACCENT_BLUE),
    ("Ranking System", "Lane-level\ncarrier ranking", ACCENT_CYAN),
    ("Recommender", "Award allocation\noptimization", ACCENT_GREEN),
    ("AI Agent", "Natural language\nQ&A layer", ACCENT_PURPLE),
]

for i, (name, desc, color) in enumerate(be_modules):
    x = Inches(1.8 + i * 2.5)
    card = add_shape(slide, x, Inches(4.4), Inches(2.1), Inches(1.0), RGBColor(0x1E, 0x29, 0x3B), color)
    add_text(slide, x + Pt(8), Inches(4.45), Inches(2), Inches(0.35), name, font_size=13, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_text(slide, x + Pt(8), Inches(4.8), Inches(2), Inches(0.5), desc, font_size=10, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

# Data layer
add_shape(slide, Inches(1.8), Inches(5.6), Inches(9.8), Inches(0.6), RGBColor(0x1A, 0x25, 0x3B), ACCENT_AMBER)
add_text(slide, Inches(2), Inches(5.65), Inches(9), Inches(0.45),
         "Synthetic Data Layer (CSV)  |  20 Carriers  |  25 Lanes  |  5,000+ Shipments  |  108 Bids",
         font_size=12, color=ACCENT_AMBER, alignment=PP_ALIGN.CENTER)

# Tech stack box
add_card(slide, Inches(1.5), Inches(6.6), Inches(10.3), Inches(0.7),
         "Tech Stack:  Python  |  FastAPI  |  Pandas  |  NumPy  |  scikit-learn  |  Chart.js  |  HTML5/CSS3/JS", [], ACCENT_GREEN)

add_slide_number(slide, 4, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 5 — Carrier Scoring Engine (Deliverable 1)                      ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "Carrier Scoring Engine", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_BLUE)
add_text(slide, Inches(0.8), Inches(1.3), Inches(11), Inches(0.5),
         "Deliverable 1: Multi-Criteria Weighted Scoring System", font_size=16, color=ACCENT_CYAN)

# Scoring dimensions
dimensions = [
    ("Cost Score", "25%", "Lower price/kg = better\nNormalized avg cost", ACCENT_GREEN),
    ("Reliability Score", "30%", "On-time delivery (70%)\nDamage rate inverse (30%)", ACCENT_BLUE),
    ("Performance Score", "20%", "Transit speed (50%)\nCustomer rating (50%)", ACCENT_CYAN),
    ("Experience Score", "10%", "Fleet size (40%)\nYears in operation (60%)", ACCENT_AMBER),
    ("Compliance Score", "15%", "Certifications count (60%)\nInsurance coverage (40%)", ACCENT_PURPLE),
]

for i, (name, weight, desc, color) in enumerate(dimensions):
    x = Inches(0.8 + i * 2.4)
    card = add_shape(slide, x, Inches(2.1), Inches(2.2), Inches(2.2), CARD_BG, color)
    add_accent_bar(slide, x + Pt(1), Inches(2.1) + Pt(1), Inches(2.2) - Pt(2), color)
    add_text(slide, x + Pt(12), Inches(2.3), Inches(2), Inches(0.4), name, font_size=14, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_text(slide, x + Pt(12), Inches(2.7), Inches(2), Inches(0.4), weight, font_size=28, color=color, bold=True, alignment=PP_ALIGN.CENTER)
    add_text(slide, x + Pt(12), Inches(3.3), Inches(2), Inches(0.8), desc, font_size=11, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

# Formula box
add_shape(slide, Inches(0.8), Inches(4.6), Inches(11.5), Inches(1.1), RGBColor(0x14, 0x1E, 0x33), ACCENT_BLUE)
add_text(slide, Inches(1.2), Inches(4.7), Inches(11), Inches(0.4),
         "Composite Score Formula", font_size=14, color=ACCENT_BLUE, bold=True)
add_text(slide, Inches(1.2), Inches(5.1), Inches(11), Inches(0.4),
         "Composite = (Cost x 0.25) + (Reliability x 0.30) + (Performance x 0.20) + (Experience x 0.10) + (Compliance x 0.15)",
         font_size=14, color=WHITE)

# How it works
add_text(slide, Inches(0.8), Inches(6.0), Inches(12), Inches(0.4),
         "How It Works", font_size=18, color=WHITE, bold=True)
add_multiline(slide, Inches(0.8), Inches(6.4), Inches(11), Inches(1), [
    ("1. Aggregate 5,000+ historical shipments into carrier-level statistics per lane", False, LIGHT_GRAY),
    ("2. Normalize each metric to a 35-100 scale (compressed range for realistic distribution)", False, LIGHT_GRAY),
    ("3. Apply configurable weights and compute weighted composite score", False, LIGHT_GRAY),
    ("4. Rank carriers and assign tiers: Preferred (70+) | Approved (50-69) | Under Review (<50)", False, LIGHT_GRAY),
], font_size=12)

add_slide_number(slide, 5, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 6 — Lane-Level Carrier Rankings (Deliverable 2)                 ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "Lane-Level Carrier Rankings", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_CYAN)
add_text(slide, Inches(0.8), Inches(1.3), Inches(11), Inches(0.5),
         "Deliverable 2: Rank Carriers Per Lane with Intelligent Scoring", font_size=16, color=ACCENT_CYAN)

# Lane network stats
stats = [
    ("25", "City-Pair Lanes", ACCENT_BLUE),
    ("20", "Carriers Evaluated", ACCENT_CYAN),
    ("108", "Active Bids", ACCENT_GREEN),
    ("5,000+", "Historical Shipments", ACCENT_AMBER),
]

for i, (val, label, color) in enumerate(stats):
    x = Inches(0.8 + i * 3)
    add_shape(slide, x, Inches(2.0), Inches(2.7), Inches(1.2), CARD_BG, RGBColor(0x30, 0x3B, 0x50))
    add_text(slide, x, Inches(2.1), Inches(2.7), Inches(0.6), val, font_size=32, color=color, bold=True, alignment=PP_ALIGN.CENTER)
    add_text(slide, x, Inches(2.65), Inches(2.7), Inches(0.4), label, font_size=13, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

# Features
add_text(slide, Inches(0.8), Inches(3.6), Inches(12), Inches(0.4),
         "Key Features", font_size=20, color=WHITE, bold=True)

features_left = [
    ("Select any of 25 Indian city-pair lanes", False, LIGHT_GRAY),
    ("See ranked carriers with composite scores, tier badges", False, LIGHT_GRAY),
    ("Radar chart comparing top 3 carriers across 5 dimensions", False, LIGHT_GRAY),
    ("Integrates current bid data (price, transit, capacity)", False, LIGHT_GRAY),
]

features_right = [
    ("Configurable scoring weights for custom prioritization", False, LIGHT_GRAY),
    ("Click any carrier for AI-generated score explanation", False, LIGHT_GRAY),
    ("Full score breakdown: cost, reliability, performance, experience, compliance", False, LIGHT_GRAY),
    ("Coverage: Mumbai, Delhi, Chennai, Bangalore, Kolkata, Hyderabad, and more", False, LIGHT_GRAY),
]

add_multiline(slide, Inches(0.8), Inches(4.1), Inches(5.5), Inches(3), features_left, font_size=14, bullet=True)
add_multiline(slide, Inches(6.8), Inches(4.1), Inches(5.5), Inches(3), features_right, font_size=14, bullet=True)

# Example lanes
add_shape(slide, Inches(0.8), Inches(6.2), Inches(11.5), Inches(0.9), RGBColor(0x14, 0x1E, 0x33), ACCENT_CYAN)
add_text(slide, Inches(1.1), Inches(6.25), Inches(11), Inches(0.4),
         "Sample Lanes", font_size=12, color=ACCENT_CYAN, bold=True)
add_text(slide, Inches(1.1), Inches(6.55), Inches(11), Inches(0.4),
         "Mumbai-Delhi (1400km)  |  Chennai-Bangalore (350km)  |  Delhi-Kolkata (1500km)  |  Hyderabad-Pune (560km)  |  Mumbai-Pune (150km)  |  +20 more",
         font_size=12, color=LIGHT_GRAY)

add_slide_number(slide, 6, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 7 — Award Recommendation Simulator (Deliverable 3)             ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "Award Recommendation Simulator", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_GREEN)
add_text(slide, Inches(0.8), Inches(1.3), Inches(11), Inches(0.5),
         "Deliverable 3: Simulate Optimal Carrier Allocation Strategies", font_size=16, color=ACCENT_CYAN)

# How it works - left
add_card(slide, Inches(0.8), Inches(2.1), Inches(5.8), Inches(4.5),
         "How It Works", [
    ("1. User adjusts 5 scoring weight sliders (cost, reliability, performance, experience, compliance)", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("2. System recalculates carrier scores across all lanes with bids", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("3. Greedy allocation algorithm distributes demand (1000 tons/month) to top-scored carriers", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("4. Enforces diversification constraints (max 40% per carrier, min 2 carriers/lane)", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("5. Compares recommended cost vs. market baseline and shows savings", False, LIGHT_GRAY),
], ACCENT_GREEN)

# Results - right
add_card(slide, Inches(7), Inches(2.1), Inches(5.5), Inches(2.0),
         "Simulation Output", [
    ("Cost savings % vs. baseline", False, LIGHT_GRAY),
    ("Per-lane allocation breakdown with visual bars", False, LIGHT_GRAY),
    ("Carrier-level: score, bid price, allocation %, monthly cost", False, LIGHT_GRAY),
], ACCENT_BLUE)

add_card(slide, Inches(7), Inches(4.4), Inches(5.5), Inches(2.2),
         "Business Impact", [
    ("Demonstrate measurable procurement cost reduction", False, LIGHT_GRAY),
    ("What-if analysis: prioritize reliability vs. cost", False, LIGHT_GRAY),
    ("Multi-scenario comparison capability", False, LIGHT_GRAY),
    ("Data-driven award decisions replacing manual process", False, LIGHT_GRAY),
], ACCENT_AMBER)

add_slide_number(slide, 7, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 8 — Model Explainability (Deliverable 4)                        ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "Model Explainability Layer", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_PURPLE)
add_text(slide, Inches(0.8), Inches(1.3), Inches(11), Inches(0.5),
         "Deliverable 4: Transparent, Interpretable AI Decisions", font_size=16, color=ACCENT_CYAN)

# Explainability features
add_card(slide, Inches(0.8), Inches(2.0), Inches(3.7), Inches(2.5),
         "Score Breakdown", [
    ("Every carrier score decomposes into 5 weighted dimensions", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("Each dimension shows:", True, WHITE),
    ("  Raw score (0-100)", False, LIGHT_GRAY),
    ("  Weight applied (%)", False, LIGHT_GRAY),
    ("  Weighted contribution (pts)", False, LIGHT_GRAY),
], ACCENT_BLUE)

add_card(slide, Inches(4.8), Inches(2.0), Inches(3.7), Inches(2.5),
         "Natural Language Explanations", [
    ("AI Agent auto-generates human-readable explanations", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("'TruckNation excels in experience (92/100) but has room to improve in cost (58/100)'", False, ACCENT_CYAN),
    ("", False, LIGHT_GRAY),
    ("Includes risk flags and recommendations", False, LIGHT_GRAY),
], ACCENT_GREEN)

add_card(slide, Inches(8.8), Inches(2.0), Inches(3.7), Inches(2.5),
         "Visual Analytics", [
    ("Radar charts for multi-dimensional comparison", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("Tier badges (Preferred / Approved / Under Review)", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("Score distribution and trend charts", False, LIGHT_GRAY),
    ("Color-coded performance indicators", False, LIGHT_GRAY),
], ACCENT_PURPLE)

# Example explanation box
add_shape(slide, Inches(0.8), Inches(4.8), Inches(11.5), Inches(2.3), RGBColor(0x14, 0x1E, 0x33), ACCENT_BLUE)
add_text(slide, Inches(1.1), Inches(4.9), Inches(8), Inches(0.4),
         "Example: \"Explain TruckNation's score\"", font_size=14, color=ACCENT_BLUE, bold=True)

example_lines = [
    ("Overall Score: 88.5/100", True, ACCENT_GREEN),
    ("", False, LIGHT_GRAY),
    ("  Cost:        72.3/100 x 25% = 18.1 pts", False, LIGHT_GRAY),
    ("  Reliability:  91.0/100 x 30% = 27.3 pts", False, LIGHT_GRAY),
    ("  Performance:  85.7/100 x 20% = 17.1 pts", False, LIGHT_GRAY),
    ("  Experience:   100.0/100 x 10% = 10.0 pts", False, LIGHT_GRAY),
    ("  Compliance:   95.2/100 x 15% = 14.3 pts", False, LIGHT_GRAY),
    ("", False, LIGHT_GRAY),
    ("TruckNation excels in experience (100/100) with 25 years and 500 vehicles.", False, ACCENT_CYAN),
    ("Strong on-time delivery rate of 91%. ISO 9001 + AEO + GDP certified.", False, ACCENT_CYAN),
]
add_multiline(slide, Inches(1.1), Inches(5.25), Inches(10), Inches(2), example_lines, font_size=12)

add_slide_number(slide, 8, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 9 — AI Agent (NL Q&A)                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "AI Agent — Natural Language Interface", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_PURPLE)

# Agent capabilities
queries = [
    ("Best Carrier Queries", "\"Who is the best carrier for Delhi to Lucknow?\"", "Returns ranked carriers for specific lane with scores, metrics, and recommendation reasons", ACCENT_BLUE),
    ("Carrier Comparison", "\"Compare BlueFreight vs Apex Road Freight\"", "Side-by-side table comparing all 6 scoring dimensions with winner indicators", ACCENT_CYAN),
    ("Risk Assessment", "\"Which carriers are risky?\"", "Identifies carriers with lowest reliability scores, high damage rates, and on-time issues", ACCENT_ROSE),
    ("Cost Analysis", "\"What is the cheapest option for Chennai to Bangalore?\"", "Lists cost-effective carriers per lane with pricing and reliability warnings", ACCENT_GREEN),
    ("Score Explanation", "\"Explain TruckNation's score\"", "Full score breakdown with weighted contributions and natural language insights", ACCENT_AMBER),
    ("Lane Intelligence", "\"Show me lane info for Mumbai to Pune\"", "Lane details: distance, market rate, active carriers, historical volume, avg metrics", ACCENT_PURPLE),
]

for i, (title, example, desc, color) in enumerate(queries):
    col = i % 2
    row = i // 2
    x = Inches(0.8 + col * 6.2)
    y = Inches(1.6 + row * 1.85)
    add_card(slide, x, y, Inches(5.8), Inches(1.6), title, [
        (example, True, color),
        (desc, False, LIGHT_GRAY),
    ], color)

add_slide_number(slide, 9, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 10 — User Flow Diagram                                         ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "User Flow Diagram", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_CYAN)

# Flow steps
flow_steps = [
    ("1", "Open Dashboard", "View KPIs, tier distribution,\nscore trends, top carriers", ACCENT_BLUE),
    ("2", "Explore Lanes", "Select a lane from 25 routes,\nsee ranked carriers", ACCENT_CYAN),
    ("3", "Compare Carriers", "Radar chart of top 3,\nscore breakdowns", ACCENT_GREEN),
    ("4", "Run Simulation", "Adjust weights, simulate\nallocation strategies", ACCENT_AMBER),
    ("5", "Ask AI Agent", "Natural language queries\nabout any carrier or lane", ACCENT_PURPLE),
    ("6", "Make Decision", "Award carriers based on\ndata-driven insights", ACCENT_ROSE),
]

for i, (num, title, desc, color) in enumerate(flow_steps):
    x = Inches(0.5 + i * 2.1)
    y = Inches(2.0)
    
    # Step circle
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.6), y, Inches(0.8), Inches(0.8))
    circle.fill.solid()
    circle.fill.fore_color.rgb = color
    circle.line.fill.background()
    add_text(slide, x + Inches(0.65), y + Pt(8), Inches(0.8), Inches(0.6), num, font_size=24, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    
    # Arrow (except last)
    if i < len(flow_steps) - 1:
        arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + Inches(1.5), y + Inches(0.25), Inches(0.5), Inches(0.3))
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = MID_GRAY
        arrow.line.fill.background()
    
    # Title and desc
    add_text(slide, x, y + Inches(1.0), Inches(2), Inches(0.4), title, font_size=14, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_text(slide, x, y + Inches(1.35), Inches(2), Inches(0.8), desc, font_size=11, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

# Detailed flow description
add_shape(slide, Inches(0.8), Inches(4.2), Inches(11.5), Inches(2.8), CARD_BG, RGBColor(0x30, 0x3B, 0x50))
add_text(slide, Inches(1.1), Inches(4.3), Inches(8), Inches(0.4),
         "Detailed User Journey", font_size=16, color=WHITE, bold=True)

journey_lines = [
    ("Procurement Manager opens CarrierIQ and sees the real-time dashboard with KPIs across 20 carriers.", False, LIGHT_GRAY),
    ("They navigate to Lane Rankings and select 'Delhi -> Lucknow' to evaluate carriers for an upcoming bid.", False, LIGHT_GRAY),
    ("The system shows ranked carriers with composite scores; a radar chart compares the top 3 visually.", False, LIGHT_GRAY),
    ("They open the Award Simulator, adjust weights to prioritize reliability (40%), and run a simulation.", False, LIGHT_GRAY),
    ("The simulator shows optimal allocation with 8.5% cost savings vs. market baseline.", False, LIGHT_GRAY),
    ("They ask the AI Agent: 'Why is TruckNation ranked #1?' and get a full explainability breakdown.", False, LIGHT_GRAY),
    ("Armed with data-driven insights, they finalize the award decision with confidence.", False, LIGHT_GRAY),
]
add_multiline(slide, Inches(1.1), Inches(4.7), Inches(10.5), Inches(2.2), journey_lines, font_size=12)

add_slide_number(slide, 10, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 11 — Measurable Improvement & Impact                           ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_text(slide, Inches(0.8), Inches(0.4), Inches(12), Inches(0.8),
         "Measurable Improvement & Impact", font_size=36, color=WHITE, bold=True)
add_accent_bar(slide, Inches(0.8), Inches(1.1), Inches(1.5), ACCENT_GREEN)
add_text(slide, Inches(0.8), Inches(1.3), Inches(11), Inches(0.5),
         "Deliverable 5: Demonstration of Improved Procurement Decision Accuracy & Efficiency", font_size=16, color=ACCENT_CYAN)

# Impact metrics
impact = [
    ("Cost Savings", "5-15%", "Optimized allocation vs. market baseline through intelligent bid evaluation", ACCENT_GREEN),
    ("Decision Speed", "10x Faster", "From days of manual Excel analysis to real-time AI-powered insights", ACCENT_BLUE),
    ("Accuracy", "5-Dimensional", "Data-driven scoring across cost, reliability, performance, experience, compliance", ACCENT_CYAN),
    ("Transparency", "100%", "Full explainability — every score is decomposable and auditable", ACCENT_PURPLE),
]

for i, (title, value, desc, color) in enumerate(impact):
    x = Inches(0.8 + (i % 2) * 6.2)
    y = Inches(2.0 + (i // 2) * 2.4)
    add_shape(slide, x, y, Inches(5.8), Inches(2.0), CARD_BG, color)
    add_accent_bar(slide, x + Pt(1), y + Pt(1), Inches(5.8) - Pt(2), color)
    add_text(slide, x + Pt(20), y + Pt(16), Inches(3), Inches(0.5), title, font_size=16, color=WHITE, bold=True)
    add_text(slide, x + Inches(3.5), y + Pt(8), Inches(2), Inches(0.6), value, font_size=28, color=color, bold=True, alignment=PP_ALIGN.RIGHT)
    add_text(slide, x + Pt(20), y + Pt(56), Inches(5.2), Inches(0.8), desc, font_size=13, color=LIGHT_GRAY)

# Before vs After
add_text(slide, Inches(0.8), Inches(6.6), Inches(12), Inches(0.4),
         "Before CarrierIQ: Manual Excel comparison  |  Tribal knowledge  |  Days per decision  |  No standardization",
         font_size=12, color=ACCENT_ROSE)
add_text(slide, Inches(0.8), Inches(6.95), Inches(12), Inches(0.4),
         "After CarrierIQ: AI-powered scoring  |  Data-driven insights  |  Real-time analysis  |  Full explainability",
         font_size=12, color=ACCENT_GREEN)

add_slide_number(slide, 11, TOTAL_SLIDES)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SLIDE 12 — Thank You / Contact                                        ║
# ╚══════════════════════════════════════════════════════════════════════════╝

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)

add_shape(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.06), ACCENT_BLUE)

add_text(slide, Inches(0.8), Inches(2.0), Inches(12), Inches(1),
         "Thank You", font_size=54, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_accent_bar(slide, Inches(5.5), Inches(3.1), Inches(2.3), ACCENT_BLUE)

add_text(slide, Inches(2), Inches(3.5), Inches(9), Inches(0.8),
         "CarrierIQ — AI-Powered Carrier Selection Agent", font_size=24, color=ACCENT_CYAN, alignment=PP_ALIGN.CENTER)

add_text(slide, Inches(2), Inches(4.5), Inches(9), Inches(0.5),
         "Built for LogisticsNow LoRRI's AI Hackathon 2025", font_size=16, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

# Summary cards at bottom
summary_items = [
    ("Scoring Engine", "5-dimensional\nweighted scoring"),
    ("Lane Rankings", "25 lanes with\nreal-time ranking"),
    ("Award Simulator", "Allocation optimization\nwith cost savings"),
    ("AI Agent", "Natural language\nprocurement Q&A"),
    ("Explainability", "Transparent, auditable\nAI decisions"),
]

for i, (title, desc) in enumerate(summary_items):
    x = Inches(0.7 + i * 2.45)
    add_shape(slide, x, Inches(5.5), Inches(2.2), Inches(1.2), CARD_BG, RGBColor(0x30, 0x3B, 0x50))
    add_text(slide, x, Inches(5.6), Inches(2.2), Inches(0.4), title, font_size=13, color=ACCENT_BLUE, bold=True, alignment=PP_ALIGN.CENTER)
    add_text(slide, x, Inches(5.95), Inches(2.2), Inches(0.6), desc, font_size=11, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

add_slide_number(slide, 12, TOTAL_SLIDES)


# ─── Save ────────────────────────────────────────────────────────────────────

output_path = os.path.join(os.path.dirname(__file__), "CarrierIQ_Presentation.pptx")
prs.save(output_path)
print(f"Presentation saved to: {output_path}")
print(f"Total slides: {TOTAL_SLIDES}")
