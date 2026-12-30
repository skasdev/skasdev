import os
import requests
from html import escape

# ── Customized for SKASDev ───────────────────────────────────────
USERNAME = os.environ.get("GH_USERNAME", "skasdev")
TOKEN = os.environ.get("GH_TOKEN", "")
DISPLAY_NAME = "Saitharan"
ROLE = "Web Developer · SKASDev"
LOCATION = "Selangor · MYT +08"
TAGLINE = "SHIPPING"
MISSION = "Building custom websites, booking systems & CRM tools for local Malaysian SMEs."
PROJECTS = [
    ("MedCare Clinic", "Laravel · PHP · MySQL", "LIVE", "Appointment booking with slot locking, PIN admin schedule & WhatsApp alerts."),
    ("NexusCRM", "Laravel · JS · Tailwind", "LIVE", "Kanban sales pipeline, auto round-robin assignment & public enquiry form."),
    ("HirePulse ATS", "Laravel · Apps Script", "INTERNAL", "Applicant tracking system with candidate pipeline, follow-up logs & /apply form."),
]
# ─────────────────────────────────────────────────────────────────

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, isFork: false) { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
          }
        }
      }
    }
  }
}
"""

def fetch_github_data():
    headers = {"Authorization": f"bearer {TOKEN}"}
    resp = requests.post(
        "https://api.github.com/graphql",
        json={"query": QUERY, "variables": {"login": USERNAME}},
        headers=headers,
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]

THEMES = {
    "dark": {
        "bg": "#090d16",
        "panel": "#0f1623",
        "card": "#111827",
        "border": "#1e293b",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "accent": "#38bdf8",       # SKASDev crisp blue
        "accent2": "#f59e0b",      # Warm amber highlight
        "badge_bg": "#1e293b",
        "sky_top": "#090d16",
        "sky_bottom": "#0f172a",
        "building": "#1e293b",
        "cells": ["#162032", "#1e3a5f", "#0284c7", "#38bdf8", "#f59e0b"],
        "beam": "#38bdf8",
    },
    "light": {
        "bg": "#f8fafc",
        "panel": "#ffffff",
        "card": "#ffffff",
        "border": "#cbd5e1",
        "text": "#0f172a",
        "muted": "#475569",
        "accent": "#0284c7",
        "accent2": "#d97706",
        "badge_bg": "#e2e8f0",
        "sky_top": "#e0f2fe",
        "sky_bottom": "#f1f5f9",
        "building": "#cbd5e1",
        "cells": ["#e2e8f0", "#bae6fd", "#38bdf8", "#0284c7", "#f59e0b"],
        "beam": "#0284c7",
    },
}

def cell_color(count, palette):
    if count == 0: return palette[0]
    if count <= 2: return palette[1]
    if count <= 5: return palette[2]
    if count <= 9: return palette[3]
    return palette[4]

def build_svg(user, theme_name):
    t = THEMES[theme_name]
    repos = user["repositories"]["totalCount"]
    prs = user["pullRequests"]["totalCount"]
    issues = user["issues"]["totalCount"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    total_contribs = cal["totalContributions"]
    weeks = cal["weeks"][-40:]

    # Build contribution grid
    grid_rects = []
    start_x, start_y = 30, 96
    size, gap = 12, 4
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week["contributionDays"]):
            x = start_x + w_idx * (size + gap)
            y = start_y + d_idx * (size + gap)
            fill = cell_color(day["contributionCount"], t["cells"])
            grid_rects.append(
                f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2" fill="{fill}"/>'
            )

    # KL Skyline Silhouette overlay (subtle towers behind/bottom of grid)
    # Shapes approximate Merdeka 118, Petronas Twin Towers, KL Tower, TRX
    skyline = f"""
    <g opacity="0.45">
      <!-- Left skyline blocks -->
      <rect x="28" y="168" width="28" height="44" fill="{t['building']}"/>
      <rect x="60" y="148" width="34" height="64" fill="{t['building']}"/>
      <rect x="98" y="176" width="24" height="36" fill="{t['building']}"/>
      <!-- Merdeka 118 inspired spire -->
      <polygon points="150,212 150,126 164,114 164,90 166,90 166,114 178,126 178,212" fill="{t['building']}"/>
      <!-- Mid blocks -->
      <rect x="210" y="158" width="30" height="54" fill="{t['building']}"/>
      <rect x="246" y="174" width="26" height="38" fill="{t['building']}"/>
      <!-- Petronas Twin Towers + Skybridge -->
      <polygon points="310,212 310,128 318,120 322,94 326,120 334,128 334,212" fill="{t['building']}"/>
      <polygon points="362,212 362,128 370,120 374,94 378,120 386,128 386,212" fill="{t['building']}"/>
      <rect x="334" y="158" width="28" height="7" fill="{t['building']}"/>
      <!-- KL Tower -->
      <rect x="444" y="150" width="8" height="62" fill="{t['building']}"/>
      <ellipse cx="448" cy="144" rx="14" ry="8" fill="{t['building']}"/>
      <rect x="447" y="114" width="2" height="24" fill="{t['building']}"/>
      <!-- TRX inspired tower -->
      <polygon points="520,212 520,124 550,124 550,212" fill="{t['building']}"/>
      <rect x="525" y="112" width="20" height="12" fill="{t['building']}"/>
      <!-- Right blocks -->
      <rect x="568" y="160" width="32" height="52" fill="{t['building']}"/>
      <rect x="606" y="144" width="38" height="68" fill="{t['building']}"/>
      <rect x="650" y="172" width="22" height="40" fill="{t['building']}"/>
    </g>
    """

    # Project Cards
    project_cards = []
    for i, (title, tech, badge, desc) in enumerate(PROJECTS):
        y = 294 + i * 70
        project_cards.append(f"""
        <rect x="28" y="{y}" width="644" height="60" rx="8" fill="{t['card']}" stroke="{t['border']}"/>
        <circle cx="46" cy="{y + 23}" r="4" fill="{t['accent2']}"/>
        <text x="58" y="{y + 27}" font-size="14" font-weight="700" fill="{t['text']}">{escape(title)}</text>
        <text x="572" y="{y + 27}" font-size="11.5" font-family="monospace" fill="{t['accent']}" text-anchor="end">{escape(tech)}</text>
        <rect x="584" y="{y + 13}" width="72" height="20" rx="4" fill="{t['badge_bg']}" stroke="{t['border']}"/>
        <text x="620" y="{y + 26}" font-size="9.5" font-weight="700" font-family="monospace" fill="{t['muted']}" text-anchor="middle">{escape(badge)}</text>
        <text x="58" y="{y + 47}" font-size="12" fill="{t['muted']}">{escape(desc)}</text>
        """)

    return f"""<svg width="700" height="522" viewBox="0 0 700 522" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['sky_top']}"/>
      <stop offset="100%" stop-color="{t['sky_bottom']}"/>
    </linearGradient>
    <linearGradient id="beamL" x1="0" y1="0" x2="0.6" y2="1">
      <stop offset="0%" stop-color="{t['beam']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t['beam']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beamR" x1="1" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="{t['accent2']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t['accent2']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
  </style>

  <!-- Outer Card -->
  <rect width="700" height="522" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header Bar -->
  <text x="28" y="40" font-size="19" font-weight="800" fill="{t['text']}">
    <tspan fill="{t['accent2']}">&gt;</tspan> {escape(DISPLAY_NAME)}
    <tspan font-size="13" font-weight="500" fill="{t['muted']}"> — {escape(ROLE)}</tspan>
  </text>
  <rect x="524" y="22" width="148" height="24" rx="12" fill="{t['badge_bg']}" stroke="{t['border']}"/>
  <text x="598" y="38" font-size="10.5" font-family="monospace" fill="{t['muted']}" text-anchor="middle">{escape(LOCATION)}</text>

  <!-- Sub-header -->
  <text x="28" y="68" font-size="10.5" font-family="monospace" font-weight="700" fill="{t['accent2']}">{USERNAME} · {TAGLINE}</text>
  <text x="672" y="68" font-size="10.5" font-family="monospace" fill="{t['muted']}" text-anchor="end">{total_contribs} contributions (40w)</text>

  <!-- Skyline Panel -->
  <rect x="28" y="78" width="644" height="134" rx="10" fill="url(#skyGrad)" stroke="{t['border']}"/>
  <!-- Ambient Spotlights -->
  <polygon points="80,78 240,78 360,212 160,212" fill="url(#beamL)"/>
  <polygon points="620,78 460,78 340,212 540,212" fill="url(#beamR)"/>

  <!-- KL Skyline Silhouette -->
  {skyline}

  <!-- Contribution Graph over Skyline -->
  {''.join(grid_rects)}

  <!-- Mission & Stats Row -->
  <text x="28" y="236" font-size="12" fill="{t['text']}">
    <tspan font-family="monospace" font-size="10" font-weight="700" fill="{t['muted']}">MISSION </tspan>
    {escape(MISSION)}
  </text>
  <text x="28" y="256" font-size="11.5" font-family="monospace" fill="{t['muted']}">
    <tspan font-weight="700" fill="{t['text']}">{repos}</tspan> repos ·
    <tspan font-weight="700" fill="{t['text']}">{prs}</tspan> PRs ·
    <tspan font-weight="700" fill="{t['text']}">{issues}</tspan> issues
  </text>
  <text x="672" y="256" font-size="10.5" font-family="monospace" fill="{t['accent']}" text-anchor="end">skasdev.github.io</text>

  <!-- Pinned Work Header -->
  <text x="28" y="283" font-size="10.5" font-family="monospace" font-weight="700" letter-spacing="1" fill="{t['accent2']}">■ PINNED WORK</text>
  <text x="672" y="283" font-size="10.5" font-family="monospace" fill="{t['muted']}" text-anchor="end">{len(PROJECTS)} items</text>

  <!-- Project Cards -->
  {''.join(project_cards)}
</svg>"""

if __name__ == "__main__":
    user_data = fetch_github_data()
    for mode in ("dark", "light"):
        svg = build_svg(user_data, mode)
        with open(f"{mode}.svg", "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Generated {mode}.svg")
