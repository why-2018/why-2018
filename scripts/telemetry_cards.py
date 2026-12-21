#!/usr/bin/env python3
"""Generate dynamic SVG telemetry cards: assets/projects-board.svg and assets/scoreboard.svg."""

from __future__ import annotations

import json
import os
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CONFIG = json.loads((ROOT / "data" / "config.json").read_text(encoding="utf-8"))
HUSKY_STATE = json.loads((ROOT / "data" / "husky_state.json").read_text(encoding="utf-8"))


def gh_get(url: str) -> dict | list | None:
    headers = {"User-Agent": "why-2018-profile-bot", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"GitHub API fallback ({url}): {exc}")
        return None


def fetch_metrics() -> dict:
    user = CONFIG["github_username"]
    u_data = gh_get(f"https://api.github.com/users/{user}") or {}
    repos = gh_get(f"https://api.github.com/users/{user}/repos?per_page=100") or []
    skills_tree = gh_get(f"https://api.github.com/repos/{CONFIG['skills_repo']}/git/trees/main?recursive=1") or {}

    skill_files = [t["path"] for t in skills_tree.get("tree", []) if t.get("path", "").endswith("SKILL.md")]
    skills_total = len(skill_files) if skill_files else 161
    ui_cnt = sum(1 for p in skill_files if p.startswith("UI_skill/")) or 2
    fe_cnt = sum(1 for p in skill_files if p.startswith("前端_skill/")) or 57
    rt_cnt = sum(1 for p in skill_files if p.startswith("红队_skill/")) or 102

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if isinstance(r, dict))
    total_forks = sum(int(r.get("forks_count", 0)) for r in repos if isinstance(r, dict))
    skills_forks = next((int(r.get("forks_count", 0)) for r in repos if isinstance(r, dict) and r.get("name") == "skills"), 2)

    csdn_count = 20
    try:
        req = urllib.request.Request(CONFIG["csdn_rss"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            root = ET.fromstring(resp.read())
        csdn_count = len(root.findall("./channel/item"))
    except Exception:
        pass

    return {
        "public_repos": int(u_data.get("public_repos", len(repos) or 8)),
        "followers": int(u_data.get("followers", 0)),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "skills_total": skills_total,
        "ui_cnt": ui_cnt,
        "fe_cnt": fe_cnt,
        "rt_cnt": rt_cnt,
        "skills_forks": skills_forks,
        "csdn_recent": csdn_count,
        "treats": int(HUSKY_STATE.get("bones", 0)) + int(HUSKY_STATE.get("coffees", 0)),
    }


def build_projects_board_svg(m: dict) -> str:
    lab = CONFIG["upcoming_lab"]
    cards = [
        {
            "title": "why-2018/skills",
            "badge": "LIVE · OPEN SOURCE",
            "badge_bg": "#052e16",
            "badge_fg": "#4ade80",
            "accent": "#38bdf8",
            "meta": f"{m['skills_total']} AI Agent Skills · {m['skills_forks']} Forks",
            "line1": f"Frontend ({m['fe_cnt']}) · Red-Team ({m['rt_cnt']}) · UI ({m['ui_cnt']})",
            "line2": "Battle-tested Agent Skills for real engineering.",
        }
    ]
    accent_cycle = ["#818cf8", "#f472b6", "#fbbf24"]
    for idx, item in enumerate(lab[:3]):
        cards.append(
            {
                "title": item["name"],
                "badge": item["status"],
                "badge_bg": "#1e1b4b",
                "badge_fg": accent_cycle[idx % len(accent_cycle)],
                "accent": accent_cycle[idx % len(accent_cycle)],
                "meta": item["tag"],
                "line1": item["desc_en"],
                "line2": item["desc_zh"],
            }
        )

    card_svgs = []
    positions = [(22, 54), (442, 54), (22, 162), (442, 162)]
    for card, (x, y) in zip(cards, positions):
        card_svgs.append(f'''
    <g transform="translate({x}, {y})">
      <rect x="0" y="0" width="396" height="94" rx="11" fill="#0d1426" stroke="{card['accent']}" stroke-opacity="0.38" stroke-width="1.2"/>
      <rect x="0" y="14" width="3.5" height="66" rx="2" fill="{card['accent']}"/>
      <text x="16" y="26" font-family="'Fira Code', Consolas, monospace" font-size="13.5" font-weight="700" fill="#f8fafc">{escape(card['title'])}</text>
      <rect x="256" y="10" width="126" height="20" rx="10" fill="{card['badge_bg']}" stroke="{card['badge_fg']}" stroke-opacity="0.45"/>
      <text x="319" y="24" text-anchor="middle" font-family="'Fira Code', Consolas, monospace" font-size="9.5" font-weight="700" fill="{card['badge_fg']}">{escape(card['badge'])}</text>
      <text x="16" y="47" font-family="'Fira Code', Consolas, monospace" font-size="10.8" fill="{card['accent']}">{escape(card['meta'])}</text>
      <text x="16" y="66" font-family="'Segoe UI', sans-serif" font-size="11.2" fill="#cbd5e1">{escape(card['line1'])}</text>
      <text x="16" y="83" font-family="'PingFang SC', 'Microsoft YaHei', sans-serif" font-size="10.8" fill="#94a3b8">{escape(card['line2'])}</text>
    </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="278" viewBox="0 0 860 278" role="img" aria-label="Howard Wang 3D and AI Lab Control Deck">
  <defs>
    <linearGradient id="deckBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070b16"/>
      <stop offset="100%" stop-color="#10182b"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="858" height="276" rx="14" fill="url(#deckBg)" stroke="#38bdf8" stroke-opacity="0.3" stroke-width="1.3"/>
  <text x="24" y="32" font-family="'Fira Code', Consolas, 'PingFang SC', monospace" font-size="12.5" font-weight="700" fill="#7dd3fc" letter-spacing="0.8">🚀 HOWARD'S 3D × AI LAB DECK  ·  开源代表作与孵化雷达</text>
  <text x="836" y="32" text-anchor="end" font-family="'Fira Code', Consolas, monospace" font-size="10.5" fill="#64748b">LIVE SYNC · GITHUB ACTIONS</text>
  <line x1="22" y1="42" x2="838" y2="42" stroke="#1e293b" stroke-width="1"/>
  {"".join(card_svgs)}
</svg>
'''


def build_scoreboard_svg(m: dict, now_str: str) -> str:
    stats = [
        ("AI AGENT SKILLS", f"{m['skills_total']}+", "#38bdf8", "UI · FE · RedTeam"),
        ("PUBLIC REPOS", str(m["public_repos"]), "#818cf8", f"Stars {m['total_stars']} · Forks {m['total_forks']}"),
        ("TECH BLOG", f"{m['csdn_recent']}+", "#f472b6", "CSDN · 浩的技术进化论"),
        ("HUSKIE TREATS", str(m["treats"]), "#fbbf24", "Bones & Coffees Fed"),
    ]
    blocks = []
    for idx, (label, val, color, sub) in enumerate(stats):
        x = 22 + idx * 206
        blocks.append(f'''
    <g transform="translate({x}, 48)">
      <rect x="0" y="0" width="194" height="82" rx="10" fill="#0b1222" stroke="{color}" stroke-opacity="0.35"/>
      <text x="14" y="21" font-family="'Fira Code', Consolas, monospace" font-size="9.5" font-weight="700" fill="#94a3b8" letter-spacing="0.7">{escape(label)}</text>
      <text x="14" y="54" font-family="'Segoe UI', sans-serif" font-size="28" font-weight="800" fill="{color}">{escape(val)}</text>
      <text x="14" y="72" font-family="'Fira Code', 'PingFang SC', monospace" font-size="9.8" fill="#64748b">{escape(sub)}</text>
    </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="148" viewBox="0 0 860 148" role="img" aria-label="Howard Wang Engineering High Score">
  <rect x="1" y="1" width="858" height="146" rx="14" fill="#070c18" stroke="#818cf8" stroke-opacity="0.32" stroke-width="1.3"/>
  <text x="24" y="30" font-family="'Fira Code', Consolas, monospace" font-size="12" font-weight="700" fill="#c084fc" letter-spacing="1">🕹️ HIGH SCORE · REAL-TIME TELEMETRY</text>
  <text x="836" y="30" text-anchor="end" font-family="'Fira Code', Consolas, monospace" font-size="10" fill="#64748b">UPDATED {escape(now_str)} CST</text>
  {"".join(blocks)}
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    cst = timezone(timedelta(hours=int(CONFIG["timezone_offset"])))
    now_str = datetime.now(cst).strftime("%Y-%m-%d %H:%M")
    metrics = fetch_metrics()
    (ASSETS / "projects-board.svg").write_text(build_projects_board_svg(metrics), encoding="utf-8")
    (ASSETS / "scoreboard.svg").write_text(build_scoreboard_svg(metrics, now_str), encoding="utf-8")
    print(f"Generated projects-board.svg and scoreboard.svg (skills={metrics['skills_total']})")


if __name__ == "__main__":
    main()
