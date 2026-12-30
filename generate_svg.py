import os
import requests
from html import escape

# ── Customized for SKASDev ───────────────────────────────────────
USERNAME = os.environ.get("GH_USERNAME", "skasdev")
TOKEN = os.environ.get("GH_TOKEN", "")
DISPLAY_NAME = "Saitharan"
ROLE = "Web Developer · SKASDev"
LOCATION = "Selangor, MYT +08"
BIO = "Building custom websites, booking systems & CRM tools for local businesses."
PROJECTS = [
    ("MedCare Clinic", "Laravel · PHP · MySQL", "Appointment booking with slot locking, PIN admin schedule & WhatsApp alerts."),
    ("NexusCRM", "Laravel · JS · Tailwind", "Kanban sales pipeline, auto round-robin assignment & public enquiry form."),
    ("HirePulse ATS", "Laravel · Apps Script", "Applicant tracking system with candidate pipeline, follow-up logs & /apply form."),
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
            color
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
        "bg": "#0d1117",
        "card": "#161b22",
        "border": "#30363d",
        "text": "#f0f6fc",
        "muted": "#8b949e",
        "accent": "#f59e0b",
        "badge_bg": "#21262d",
        "cells": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
    },
    "light": {
        "bg": "#ffffff",
        "card": "#f6f8fa",
        "border": "#d0d7de",
        "text": "#1f2328",
        "muted": "#656d76",
        "accent": "#d97706",
        "badge_bg": "#eaeef2",
        "cells": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
    },
}

def cell_color(count, palette):
    if count == 0:
        return palette[0]
    if count <= 2:
        return palette[1]
    if count <= 5:
        return palette[2]
    if count <= 9:
        return palette[3]
    return palette[4]

def build_svg(user, theme_name):
    t = THEMES[theme_name]
    repos = user["repositories"]["totalCount"]
    prs = user["pullRequests"]["totalCount"]
    issues = user["issues"]["totalCount"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    total_contribs = cal["totalContributions"]
    weeks = cal["weeks"][-40:]  # last 40 weeks fits cleanly

    # Contribution grid
    grid_rects = []
    start_x, start_y = 28, 102
    size, gap = 12, 4
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week["contributionDays"]):
            x = start_x + w_idx * (size + gap)
            y = start_y + d_idx * (size + gap)
            fill = cell_color(day["contributionCount"], t["cells"])
            grid_rects.append(
                f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2.5" fill="{fill}"/>'
            )

    # Pinned project cards
    project_cards = []
    for i, (title, tech, desc) in enumerate(PROJECTS):
        y = 266 + i * 68
        project_cards.append(f"""
        <rect x="28" y="{y}" width="644" height="58" rx="8" fill="{t['card']}" stroke="{t['border']}"/>
        <circle cx="46" cy="{y + 22}" r="4" fill="{t['accent']}"/>
        <text x="58" y="{y + 26}" font-size="14" font-weight="600" fill="{t['text']}">{escape(title)}</text>
        <text x="654" y="{y + 26}" font-size="11.5" fill="{t['accent']}" text-anchor="end">{escape(tech)}</text>
        <text x="58" y="{y + 45}" font-size="12" fill="{t['muted']}">{escape(desc)}</text>
        """)

    return f"""<svg width="700" height="492" viewBox="0 0 700 492" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
  </style>
  <rect width="700" height="492" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="42" font-size="20" font-weight="700" fill="{t['text']}">
    <tspan fill="{t['accent']}">&gt;</tspan> {escape(DISPLAY_NAME)}
    <tspan font-size="13" font-weight="500" fill="{t['muted']}"> — {escape(ROLE)}</tspan>
  </text>
  <rect x="520" y="24" width="152" height="24" rx="12" fill="{t['badge_bg']}" stroke="{t['border']}"/>
  <text x="596" y="40" font-size="11" fill="{t['muted']}" text-anchor="middle">{escape(LOCATION)}</text>

  <!-- Bio -->
  <text x="28" y="68" font-size="12.5" fill="{t['muted']}">{escape(BIO)}</text>
  <text x="28" y="90" font-size="11" font-weight="600" fill="{t['accent']}">{total_contribs} CONTRIBUTIONS (PAST 40 WEEKS)</text>

  <!-- Contribution Graph -->
  {''.join(grid_rects)}

  <!-- Stats Bar -->
  <text x="28" y="232" font-size="12" fill="{t['muted']}">
    <tspan font-weight="700" fill="{t['text']}">{repos}</tspan> repos ·
    <tspan font-weight="700" fill="{t['text']}">{prs}</tspan> PRs ·
    <tspan font-weight="700" fill="{t['text']}">{issues}</tspan> issues
  </text>
  <text x="28" y="256" font-size="11" font-weight="700" letter-spacing="1" fill="{t['muted']}">■ PINNED WORK</text>

  <!-- Projects -->
  {''.join(project_cards)}
</svg>"""

if __name__ == "__main__":
    user_data = fetch_github_data()
    for mode in ("dark", "light"):
        svg = build_svg(user_data, mode)
        with open(f"{mode}.svg", "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Generated {mode}.svg")
