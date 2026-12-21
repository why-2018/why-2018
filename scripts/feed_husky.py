#!/usr/bin/env python3
"""Interactive Feed Huskie & Visitor Guestbook handler + Studio-Illustrated SVG card renderer."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
MASCOT_DIR = ASSETS / "mascot"
STATE_PATH = ROOT / "data" / "husky_state.json"
CONFIG = json.loads((ROOT / "data" / "config.json").read_text(encoding="utf-8"))


def img_data_uri(filename: str) -> str:
    raw = (MASCOT_DIR / filename).read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def load_state() -> dict:
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def truncate(text: str, max_len: int) -> str:
    clean = " ".join(text.split())
    return clean if len(clean) <= max_len else clean[: max_len - 1] + "…"


def render_svg(state: dict) -> str:
    bones = int(state.get("bones", 0))
    coffees = int(state.get("coffees", 0))
    happiness = min(100, int(state.get("happiness", 85)))
    bar_w = int(196 * happiness / 100)
    husky_uri = img_data_uri("husky-happy.jpg")

    feeders = sorted(state.get("feeders", []), key=lambda x: x.get("count", 0), reverse=True)[:4]
    feeder_rows = []
    medals = ["🥇", "🥈", "🥉", "🐾"]
    for idx, f in enumerate(feeders):
        y = 58 + idx * 24
        user = escape(f"@{f['user']}")
        cnt = int(f.get("count", 1))
        feeder_rows.append(
            f'<text x="338" y="{y}" font-family="\'Fira Code\', Consolas, monospace" font-size="11.5" fill="#e2e8f0">{medals[idx]} {user}</text>'
            f'<text x="580" y="{y}" text-anchor="end" font-family="\'Fira Code\', Consolas, monospace" font-size="11" fill="#fbbf24">×{cnt} treats</text>'
        )

    guestbook = state.get("guestbook", [])[-2:]
    guestbook.reverse()
    gb_rows = []
    for idx, g in enumerate(guestbook):
        y = 60 + idx * 48
        author = escape(f"@{g.get('user', 'guest')}")
        date = escape(g.get("date", ""))
        msg = escape(truncate(g.get("message", "Woof!"), 34))
        gb_rows.append(f'''
      <rect x="606" y="{y - 16}" width="230" height="40" rx="8" fill="#0d1528" stroke="#334155"/>
      <text x="616" y="{y}" font-family="'Fira Code', Consolas, monospace" font-size="10.2" fill="#38bdf8">{author} <tspan fill="#64748b">· {date}</tspan></text>
      <text x="616" y="{y + 16}" font-family="'Segoe UI', 'PingFang SC', sans-serif" font-size="10.8" fill="#cbd5e1">"{msg}"</text>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="860" height="176" viewBox="0 0 860 176" role="img" aria-label="Feed Huskie and Visitor Guestbook">
  <defs>
    <linearGradient id="treatBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1020"/>
      <stop offset="100%" stop-color="#171229"/>
    </linearGradient>
    <linearGradient id="happyBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
    <clipPath id="treatAvatarClip">
      <rect x="0" y="0" width="76" height="76" rx="14"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="858" height="174" rx="14" fill="url(#treatBg)" stroke="#fbbf24" stroke-opacity="0.38" stroke-width="1.3"/>

  <!-- Left: Studio Pixar-3D Huskie Happiness & Counters -->
  <g transform="translate(22, 20)">
    <text x="0" y="14" font-family="'Fira Code', Consolas, 'PingFang SC', monospace" font-size="12" font-weight="700" fill="#fbbf24">🦴 FEED HUSKIE (投喂哈总)</text>
    <g transform="translate(0, 26)">
      <image x="0" y="0" width="76" height="76" preserveAspectRatio="xMidYMid slice" clip-path="url(#treatAvatarClip)" href="{husky_uri}" xlink:href="{husky_uri}"/>
      <rect x="0" y="0" width="76" height="76" rx="14" fill="none" stroke="#fbbf24" stroke-opacity="0.7" stroke-width="1.6"/>
    </g>
    <text x="90" y="46" font-family="'Segoe UI', sans-serif" font-size="14" font-weight="800" fill="#f8fafc">🦴 {bones} Bones   ☕ {coffees} Coffees</text>
    <text x="90" y="68" font-family="'Fira Code', Consolas, monospace" font-size="10.5" fill="#94a3b8">Huskie Mood: {happiness}% HAPPY</text>
    <rect x="90" y="78" width="196" height="10" rx="5" fill="#1e293b"/>
    <rect x="90" y="78" width="{bar_w}" height="10" rx="5" fill="url(#happyBar)"/>
    <text x="0" y="130" font-family="'Segoe UI', 'PingFang SC', sans-serif" font-size="11" fill="#94a3b8">Open an Issue to drop a bone, coffee, or say hi!</text>
  </g>

  <line x1="320" y1="22" x2="320" y2="154" stroke="#1e293b" stroke-width="1"/>

  <!-- Middle: Feeder Leaderboard -->
  <text x="338" y="34" font-family="'Fira Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#7dd3fc">🏆 TOP FEEDERS</text>
  {"".join(feeder_rows)}

  <line x1="594" y1="22" x2="594" y2="154" stroke="#1e293b" stroke-width="1"/>

  <!-- Right: Visitor Guestbook -->
  <text x="606" y="34" font-family="'Fira Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#c084fc">💬 GUESTBOOK WALL</text>
  {"".join(gb_rows)}
</svg>
'''


def process_issue(actor: str, title: str, body: str) -> str:
    state = load_state()
    lower = title.lower()
    kind = "coffee" if ("coffee" in lower or "☕" in title) else "bone"

    if kind == "coffee":
        state["coffees"] = int(state.get("coffees", 0)) + 1
    else:
        state["bones"] = int(state.get("bones", 0)) + 1
    state["happiness"] = min(100, int(state.get("happiness", 85)) + 3)

    msg = re.sub(r"^(treat|feed|coffee|guestbook)\s*:\s*[🦴☕💬]?\s*", "", title, flags=re.I).strip()
    if not msg and body:
        msg = body.strip().splitlines()[0][:80]
    if not msg:
        msg = "Dropped a coffee for Howard!" if kind == "coffee" else "Fed Huskie a crunchy bone!"

    found = False
    for entry in state.setdefault("feeders", []):
        if entry["user"].lower() == actor.lower():
            entry["count"] = int(entry.get("count", 0)) + 1
            entry["type"] = kind
            entry["message"] = msg
            found = True
            break
    if not found:
        state["feeders"].append({"user": actor, "count": 1, "type": kind, "message": msg})

    cst = timezone(timedelta(hours=int(CONFIG["timezone_offset"])))
    today = datetime.now(cst).strftime("%Y-%m-%d")
    state.setdefault("guestbook", []).append({"user": actor, "type": kind, "message": msg, "date": today})
    state["guestbook"] = state["guestbook"][-20:]

    save_state(state)
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "husky-treats.svg").write_text(render_svg(state), encoding="utf-8")

    if kind == "coffee":
        return f"☕ Woof! Thanks @{actor} for buying Howard a coffee! Your name & note are now live on the profile board. (Total: {state['bones']} bones, {state['coffees']} coffees)"
    return f"🦴 Awooo! Thanks @{actor} for feeding Huskie (哈总)! You're officially on the Feeder Leaderboard! (Total: {state['bones']} bones, {state['coffees']} coffees)"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-only", action="store_true")
    parser.add_argument("--actor", default=os.environ.get("ISSUE_AUTHOR", ""))
    parser.add_argument("--title", default=os.environ.get("ISSUE_TITLE", ""))
    parser.add_argument("--body", default=os.environ.get("ISSUE_BODY", ""))
    parser.add_argument("--reply-file", default="")
    args = parser.parse_args()

    if args.render_only or not args.actor:
        state = load_state()
        ASSETS.mkdir(parents=True, exist_ok=True)
        (ASSETS / "husky-treats.svg").write_text(render_svg(state), encoding="utf-8")
        print("Rendered studio assets/husky-treats.svg")
        return

    reply = process_issue(args.actor, args.title, args.body)
    if args.reply_file:
        Path(args.reply_file).write_text(reply, encoding="utf-8")
    print(reply)


if __name__ == "__main__":
    main()
