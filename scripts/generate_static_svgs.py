#!/usr/bin/env python3
"""Generate Howard Wang's Beijing Skyline Hero Banner and Studio-Illustrated Huskie Terminal Card."""

from __future__ import annotations

import base64
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
MASCOT_DIR = ASSETS / "mascot"
CONFIG = json.loads((ROOT / "data" / "config.json").read_text(encoding="utf-8"))


def img_data_uri(filename: str) -> str:
    raw = (MASCOT_DIR / filename).read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def build_banner_svg() -> str:
    en_name = escape(CONFIG["english_name"])
    zh_name = escape(CONFIG["chinese_name"])
    city = escape(CONFIG["city_en"].upper())
    wechat = escape(CONFIG["wechat_oa"])
    husky_uri = img_data_uri("husky-happy.jpg")

    # Perspective 3D grid lines (Three.js / WebGL signature)
    grid_lines = []
    for y, op in [(184, 0.16), (192, 0.20), (202, 0.25), (214, 0.30), (228, 0.36)]:
        grid_lines.append(
            f'<line x1="0" y1="{y}" x2="900" y2="{y}" stroke="#38bdf8" stroke-opacity="{op}" stroke-width="1"/>'
        )
    vx, vy = 450, 152
    for x_end in range(-180, 1140, 60):
        grid_lines.append(
            f'<line x1="{vx}" y1="{vy}" x2="{x_end}" y2="240" stroke="#38bdf8" stroke-opacity="0.15" stroke-width="1"/>'
        )
    grid_svg = "\n    ".join(grid_lines)

    stars = [
        (48, 28, 1.4, 0.8), (112, 52, 1.1, 0.5), (190, 22, 1.6, 0.9), (268, 44, 1.0, 0.6),
        (340, 18, 1.5, 0.7), (415, 38, 1.2, 0.5), (495, 24, 1.7, 0.9), (560, 48, 1.1, 0.6),
        (635, 20, 1.5, 0.8), (705, 34, 1.2, 0.7), (866, 36, 1.4, 0.8), (82, 86, 1.0, 0.4),
        (310, 74, 1.0, 0.4), (530, 68, 1.1, 0.5),
    ]
    stars_svg = "\n    ".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#e2e8f0" opacity="{op}" class="twinkle"/>'
        for x, y, r, op in stars
    )

    # Lit windows on China Zun & CCTV Tower
    windows = []
    for wx in [603, 609, 615]:
        for wy in range(74, 166, 10):
            if (wx + wy) % 3 != 0:
                windows.append(f'<rect x="{wx}" y="{wy}" width="3" height="4" rx="0.5" fill="#7dd3fc" opacity="0.58"/>')
    for wx in [672, 679, 686, 693]:
        for wy in [106, 114, 122, 138, 146, 154]:
            if (wx + wy) % 2 == 0:
                windows.append(f'<rect x="{wx}" y="{wy}" width="3.5" height="3.5" rx="0.5" fill="#c084fc" opacity="0.62"/>')
    windows_svg = "\n    ".join(windows)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="900" height="240" viewBox="0 0 900 240" role="img" aria-label="{en_name} ({zh_name}) - AI Full-Stack and 3D Visualization Expert, Beijing">
  <defs>
    <linearGradient id="sky" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050816"/>
      <stop offset="52%" stop-color="#0b132b"/>
      <stop offset="100%" stop-color="#171436"/>
    </linearGradient>
    <radialGradient id="glowCyan" cx="78%" cy="42%" r="40%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowViolet" cx="22%" cy="22%" r="48%">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#f472b6"/>
    </linearGradient>
    <linearGradient id="horizonFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0b132b" stop-opacity="0"/>
      <stop offset="100%" stop-color="#050816" stop-opacity="0.92"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="1" y="1" width="898" height="238" rx="16"/>
    </clipPath>
    <clipPath id="gridClip">
      <rect x="1" y="176" width="898" height="63"/>
    </clipPath>
    <clipPath id="huskyBadgeClip">
      <circle cx="802" cy="112" r="62"/>
    </clipPath>
  </defs>

  <style>
    .twinkle {{ animation: pulse 3.6s ease-in-out infinite alternate; }}
    .floatCube {{ animation: floatY 4.5s ease-in-out infinite; }}
    @keyframes pulse {{ from {{ opacity: 0.3; }} to {{ opacity: 0.95; }} }}
    @keyframes floatY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-5px); }} }}
  </style>

  <g clip-path="url(#cardClip)">
    <rect width="900" height="240" fill="url(#sky)"/>
    <rect width="900" height="240" fill="url(#glowCyan)"/>
    <rect width="900" height="240" fill="url(#glowViolet)"/>

    {stars_svg}

    <!-- Floating 3D Wireframe Cube (Three.js Signature) -->
    <g class="floatCube" transform="translate(520, 48)" opacity="0.92">
      <polygon points="22,0 44,13 44,39 22,52 0,39 0,13" fill="#38bdf8" fill-opacity="0.09" stroke="#38bdf8" stroke-width="1.4"/>
      <polyline points="0,13 22,26 44,13" fill="none" stroke="#7dd3fc" stroke-width="1.3"/>
      <line x1="22" y1="26" x2="22" y2="52" stroke="#7dd3fc" stroke-width="1.3"/>
      <polyline points="0,39 22,26 44,39" fill="none" stroke="#a855f7" stroke-opacity="0.55" stroke-dasharray="3,3" stroke-width="1"/>
      <circle cx="22" cy="0" r="2.2" fill="#38bdf8"/>
      <circle cx="44" cy="13" r="2.2" fill="#818cf8"/>
      <circle cx="0" cy="13" r="2.2" fill="#818cf8"/>
      <circle cx="22" cy="26" r="2.6" fill="#f472b6"/>
    </g>

    <!-- Beijing Night Skyline Silhouette -->
    <g fill="#0c152e" stroke="#1e3a5f" stroke-width="1">
      <rect x="462" y="144" width="22" height="36"/>
      <rect x="488" y="132" width="26" height="48"/>
      <!-- Traditional Beijing Watchtower Eaves -->
      <path d="M530,180 L530,150 L522,150 Q532,144 538,138 L562,138 Q568,144 578,150 L570,150 L570,180 Z"/>
      <path d="M536,138 L532,132 Q544,128 550,122 Q556,128 568,132 L564,138 Z"/>
      <!-- China Zun (CITIC Tower) -->
      <path d="M596,180 L600,126 Q602,102 598,62 L622,62 Q618,102 620,126 L624,180 Z" fill="#101d3d" stroke="#38bdf8" stroke-opacity="0.48"/>
      <rect x="632" y="124" width="22" height="56"/>
      <!-- CCTV Headquarters -->
      <path d="M664,180 L672,96 L708,96 L716,180 L700,180 L696,136 L682,136 L678,180 Z" fill="#101d3d" stroke="#818cf8" stroke-opacity="0.52"/>
      <rect x="682" y="108" width="16" height="16" fill="#0b132b" stroke="#818cf8" stroke-opacity="0.35"/>
    </g>
    {windows_svg}

    <!-- 3D Perspective Grid Floor -->
    <g clip-path="url(#gridClip)">
      <rect x="0" y="176" width="900" height="64" fill="url(#horizonFade)"/>
      {grid_svg}
    </g>
    <line x1="0" y1="176" x2="900" y2="176" stroke="url(#accentBar)" stroke-width="1.5" opacity="0.8"/>

    <!-- Studio-Illustrated Pixar-3D Huskie Hologram Emblem (Right) -->
    <g>
      <circle cx="802" cy="112" r="71" fill="#38bdf8" fill-opacity="0.08" stroke="#38bdf8" stroke-opacity="0.28" stroke-dasharray="5,5" stroke-width="1.2"/>
      <circle cx="802" cy="112" r="65" fill="#070c18" stroke="url(#accentBar)" stroke-width="2.6"/>
      <image x="738" y="48" width="128" height="128" preserveAspectRatio="xMidYMid slice" clip-path="url(#huskyBadgeClip)" href="{husky_uri}" xlink:href="{husky_uri}"/>
      <!-- Crisp Mascot Tag Pill -->
      <rect x="748" y="170" width="108" height="22" rx="11" fill="#0f172a" stroke="#38bdf8" stroke-opacity="0.6"/>
      <circle cx="761" cy="181" r="3.2" fill="#22c55e"/>
      <text x="770" y="185" font-family="'Fira Code', 'PingFang SC', monospace" font-size="10" font-weight="700" fill="#e2e8f0">Huskie · 哈总</text>
    </g>

    <!-- Left Content Block -->
    <g transform="translate(38, 34)">
      <rect x="0" y="0" width="298" height="24" rx="12" fill="#1e293b" fill-opacity="0.85" stroke="#38bdf8" stroke-opacity="0.45"/>
      <circle cx="14" cy="12" r="4" fill="#22c55e"/>
      <text x="26" y="16" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="11" font-weight="700" fill="#7dd3fc" letter-spacing="1.1">{city} · AI FULL-STACK × 3D VISUALIZATION</text>

      <text x="0" y="66" font-family="'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif" font-size="36" font-weight="800" fill="#f8fafc" letter-spacing="0.4">{en_name} <tspan fill="#38bdf8" font-weight="400">·</tspan> <tspan fill="#e2e8f0" font-size="32">{zh_name}</tspan></text>

      <rect x="0" y="80" width="148" height="3.5" rx="2" fill="url(#accentBar)"/>

      <text x="0" y="106" font-family="'Segoe UI', 'PingFang SC', sans-serif" font-size="14.5" font-weight="500" fill="#cbd5e1">Frontend &amp; Three.js 3D Expert  |  Building Production AI Agents</text>

      <text x="0" y="130" font-family="'Fira Code', Consolas, monospace" font-size="11.5" fill="#94a3b8">Three.js · WebGL · Vue / React / TS · LLM &amp; RAG · 161+ Skills · 公众号「{wechat}」</text>
    </g>

    <text x="868" y="226" text-anchor="end" font-family="'Fira Code', Consolas, monospace" font-size="10.2" fill="#64748b">github.com/why-2018 · Powered by Code &amp; Huskie</text>
  </g>

  <rect x="1" y="1" width="898" height="238" rx="16" fill="none" stroke="url(#accentBar)" stroke-opacity="0.48" stroke-width="1.5"/>
</svg>
'''


def build_portrait_svg() -> str:
    en_name = escape(CONFIG["english_name"])
    zh_name = escape(CONFIG["chinese_name"])
    mascot_en = escape(CONFIG["mascot_en"])
    mascot_zh = escape(CONFIG["mascot_zh"])
    wechat = escape(CONFIG["wechat_oa"])
    copilot_uri = img_data_uri("husky-copilot.jpg")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="860" height="278" viewBox="0 0 860 278" role="img" aria-label="Howard Wang and Huskie Studio Terminal Card">
  <defs>
    <linearGradient id="termBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1020"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="termStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0.55"/>
    </linearGradient>
    <clipPath id="copilotClip">
      <rect x="0" y="0" width="214" height="214" rx="12"/>
    </clipPath>
  </defs>

  <style>
    .blink {{ animation: blinkCursor 1.1s steps(2, start) infinite; }}
    @keyframes blinkCursor {{ to {{ opacity: 0; }} }}
  </style>

  <!-- Terminal Frame -->
  <rect x="1" y="1" width="858" height="276" rx="14" fill="url(#termBg)" stroke="url(#termStroke)" stroke-width="1.4"/>
  <!-- Top Title Bar -->
  <path d="M1,15 Q1,1 15,1 L845,1 Q859,1 859,15 L859,34 L1,34 Z" fill="#161f33"/>
  <line x1="1" y1="34" x2="859" y2="34" stroke="#1e293b" stroke-width="1"/>
  <circle cx="22" cy="18" r="5.5" fill="#ff5f56"/>
  <circle cx="40" cy="18" r="5.5" fill="#ffbd2e"/>
  <circle cx="58" cy="18" r="5.5" fill="#27c93f"/>
  <text x="430" y="22" text-anchor="middle" font-family="'Fira Code', Consolas, monospace" font-size="11.5" fill="#94a3b8">howard@beijing-lab ~ % whoami --with-husky</text>

  <!-- Left Panel: Studio Pixar-3D Huskie Coding Co-Pilot -->
  <g transform="translate(24, 48)">
    <image x="0" y="0" width="214" height="214" preserveAspectRatio="xMidYMid slice" clip-path="url(#copilotClip)" href="{copilot_uri}" xlink:href="{copilot_uri}"/>
    <rect x="0" y="0" width="214" height="214" rx="12" fill="none" stroke="url(#termStroke)" stroke-width="1.5"/>
    <!-- Subtle bottom glass caption -->
    <rect x="10" y="182" width="194" height="22" rx="6" fill="#050816" fill-opacity="0.78" stroke="#38bdf8" stroke-opacity="0.35"/>
    <text x="107" y="197" text-anchor="middle" font-family="'Fira Code', 'PingFang SC', monospace" font-size="10" font-weight="600" fill="#7dd3fc">3D Lab × {mascot_en} ({mascot_zh}) On Duty</text>
  </g>

  <!-- Right Panel: Structured Terminal Profile -->
  <g transform="translate(262, 60)" font-family="'Fira Code', Consolas, 'PingFang SC', monospace" font-size="12.6">
    <text x="0" y="14" fill="#38bdf8">$ <tspan fill="#e2e8f0" font-weight="700">howard --profile</tspan></text>

    <text x="0" y="44" fill="#818cf8">identity</text>
    <text x="102" y="44" fill="#f8fafc">{en_name} ({zh_name}) · Beijing, China</text>

    <text x="0" y="70" fill="#818cf8">superpower</text>
    <text x="102" y="70" fill="#38bdf8">3D Visualization (Three.js/WebGL) + Frontend Expert</text>

    <text x="0" y="96" fill="#818cf8">mission</text>
    <text x="102" y="96" fill="#f8fafc">AI Full-Stack · LLM Streaming · RAG · Agent Skills</text>

    <text x="0" y="122" fill="#818cf8">arsenal</text>
    <text x="102" y="122" fill="#cbd5e1">161+ Curated AI Skills (UI / Frontend / Red-Team)</text>

    <text x="0" y="148" fill="#818cf8">co-pilot</text>
    <text x="102" y="148" fill="#fbbf24">{mascot_en} ({mascot_zh}) — Chief Chaos &amp; Code Review Officer</text>

    <text x="0" y="174" fill="#818cf8">writing</text>
    <text x="102" y="174" fill="#cbd5e1">CSDN Tech Blog &amp; WeChat OA 「{wechat}」</text>

    <!-- Status Badge -->
    <rect x="0" y="188" width="572" height="26" rx="7" fill="#052e16" stroke="#22c55e" stroke-opacity="0.5"/>
    <circle cx="15" cy="201" r="4" fill="#22c55e"/>
    <text x="28" y="205" font-size="11.6" fill="#86efac">OPEN FOR: AI/3D Custom Dev · Advisory · Co-Founding · Remote</text>
    <rect x="556" y="195" width="7" height="12" fill="#22c55e" class="blink"/>
  </g>
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "banner.svg").write_text(build_banner_svg(), encoding="utf-8")
    (ASSETS / "portrait.svg").write_text(build_portrait_svg(), encoding="utf-8")
    print("Generated studio-illustrated assets/banner.svg and assets/portrait.svg")


if __name__ == "__main__":
    main()
