#!/usr/bin/env python3
"""Generate Howard Wang's custom Beijing Skyline Hero Banner and Developer + Huskie Terminal Portrait SVGs."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CONFIG = json.loads((ROOT / "data" / "config.json").read_text(encoding="utf-8"))


def build_banner_svg() -> str:
    en_name = escape(CONFIG["english_name"])
    zh_name = escape(CONFIG["chinese_name"])
    city = escape(CONFIG["city_en"].upper())
    wechat = escape(CONFIG["wechat_oa"])

    # Perspective 3D grid lines (Three.js / WebGL signature)
    grid_lines = []
    # Horizontal perspective lines
    for y, op in [(184, 0.16), (192, 0.20), (202, 0.25), (214, 0.30), (228, 0.36)]:
        grid_lines.append(
            f'<line x1="0" y1="{y}" x2="900" y2="{y}" stroke="#38bdf8" stroke-opacity="{op}" stroke-width="1"/>'
        )
    # Vanishing-point radiating lines
    vx, vy = 450, 152
    for x_end in range(-180, 1140, 60):
        grid_lines.append(
            f'<line x1="{vx}" y1="{vy}" x2="{x_end}" y2="240" stroke="#38bdf8" stroke-opacity="0.16" stroke-width="1"/>'
        )
    grid_svg = "\n    ".join(grid_lines)

    # Stars
    stars = [
        (48, 28, 1.4, 0.8), (112, 52, 1.1, 0.5), (190, 22, 1.6, 0.9), (268, 44, 1.0, 0.6),
        (340, 18, 1.5, 0.7), (415, 38, 1.2, 0.5), (495, 24, 1.7, 0.9), (560, 48, 1.1, 0.6),
        (635, 20, 1.5, 0.8), (705, 36, 1.2, 0.7), (788, 24, 1.6, 0.9), (855, 42, 1.3, 0.6),
        (82, 86, 1.0, 0.4), (310, 74, 1.0, 0.4), (530, 68, 1.1, 0.5), (824, 72, 1.0, 0.5),
    ]
    stars_svg = "\n    ".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#e2e8f0" opacity="{op}" class="twinkle"/>'
        for x, y, r, op in stars
    )

    # Lit windows on China Zun & skyline towers
    windows = []
    for wx in [655, 661, 667]:
        for wy in range(74, 166, 10):
            if (wx + wy) % 3 != 0:
                windows.append(f'<rect x="{wx}" y="{wy}" width="3" height="4" rx="0.5" fill="#7dd3fc" opacity="0.55"/>')
    for wx in [724, 731, 738, 745]:
        for wy in [106, 114, 122, 138, 146, 154]:
            if (wx + wy) % 2 == 0:
                windows.append(f'<rect x="{wx}" y="{wy}" width="3.5" height="3.5" rx="0.5" fill="#c084fc" opacity="0.6"/>')
    windows_svg = "\n    ".join(windows)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="240" viewBox="0 0 900 240" role="img" aria-label="{en_name} ({zh_name}) - AI Full-Stack and 3D Visualization Expert, Beijing">
  <defs>
    <linearGradient id="sky" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050816"/>
      <stop offset="52%" stop-color="#0b132b"/>
      <stop offset="100%" stop-color="#171436"/>
    </linearGradient>
    <radialGradient id="glowCyan" cx="76%" cy="32%" r="42%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.28"/>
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
  </defs>

  <style>
    .twinkle {{ animation: pulse 3.6s ease-in-out infinite alternate; }}
    .floatCube {{ animation: floatY 4.5s ease-in-out infinite; }}
    @keyframes pulse {{ from {{ opacity: 0.3; }} to {{ opacity: 0.95; }} }}
    @keyframes floatY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-5px); }} }}
  </style>

  <g clip-path="url(#cardClip)">
    <!-- Sky background -->
    <rect width="900" height="240" fill="url(#sky)"/>
    <rect width="900" height="240" fill="url(#glowCyan)"/>
    <rect width="900" height="240" fill="url(#glowViolet)"/>

    <!-- Stars -->
    {stars_svg}

    <!-- Crescent Moon -->
    <g transform="translate(826, 42)">
      <circle cx="0" cy="0" r="14" fill="#fde68a" opacity="0.9"/>
      <circle cx="6" cy="-4" r="12" fill="#131533"/>
    </g>

    <!-- Floating 3D Wireframe Cube (Three.js Signature) -->
    <g class="floatCube" transform="translate(555, 62)" opacity="0.92">
      <polygon points="24,0 48,14 48,42 24,56 0,42 0,14" fill="#38bdf8" fill-opacity="0.08" stroke="#38bdf8" stroke-width="1.4"/>
      <polyline points="0,14 24,28 48,14" fill="none" stroke="#7dd3fc" stroke-width="1.3"/>
      <line x1="24" y1="28" x2="24" y2="56" stroke="#7dd3fc" stroke-width="1.3"/>
      <polyline points="0,42 24,28 48,42" fill="none" stroke="#a855f7" stroke-opacity="0.55" stroke-dasharray="3,3" stroke-width="1"/>
      <circle cx="24" cy="0" r="2.2" fill="#38bdf8"/>
      <circle cx="48" cy="14" r="2.2" fill="#818cf8"/>
      <circle cx="0" cy="14" r="2.2" fill="#818cf8"/>
      <circle cx="24" cy="28" r="2.6" fill="#f472b6"/>
    </g>

    <!-- Beijing Night Skyline (Right side) -->
    <g fill="#0c152e" stroke="#1e3a5f" stroke-width="1">
      <!-- Distant city blocks -->
      <rect x="492" y="142" width="24" height="38"/>
      <rect x="520" y="130" width="28" height="50"/>
      <rect x="554" y="148" width="20" height="32"/>
      <!-- Traditional Beijing Watchtower / Pagoda Eaves -->
      <path d="M582,180 L582,150 L574,150 Q584,144 590,138 L614,138 Q620,144 630,150 L622,150 L622,180 Z"/>
      <path d="M588,138 L584,132 Q596,128 602,122 Q608,128 620,132 L616,138 Z"/>
      <!-- China Zun (CITIC Tower) iconic tapered silhouette -->
      <path d="M648,180 L652,126 Q654,102 650,62 L674,62 Q670,102 672,126 L676,180 Z" fill="#101d3d" stroke="#38bdf8" stroke-opacity="0.45"/>
      <!-- Mid towers -->
      <rect x="684" y="122" width="22" height="58"/>
      <!-- CCTV Headquarters iconic loop silhouette -->
      <path d="M716,180 L724,96 L760,96 L768,180 L752,180 L748,136 L734,136 L730,180 Z" fill="#101d3d" stroke="#818cf8" stroke-opacity="0.5"/>
      <rect x="734" y="108" width="16" height="16" fill="#0b132b" stroke="#818cf8" stroke-opacity="0.35"/>
      <!-- Right CBD towers -->
      <rect x="776" y="132" width="26" height="48"/>
      <rect x="808" y="144" width="20" height="36"/>
    </g>
    {windows_svg}

    <!-- Cute Cyber Husky Silhouette perched on right skyline ridge -->
    <g transform="translate(822, 114)">
      <!-- Fluffy curled tail -->
      <path d="M46,56 Q62,48 58,34 Q54,28 46,38" fill="#cbd5e1" stroke="#38bdf8" stroke-width="1"/>
      <!-- Body -->
      <path d="M18,64 Q16,44 26,38 L42,38 Q50,44 48,64 Z" fill="#1e293b"/>
      <path d="M24,64 Q24,48 33,44 Q42,48 42,64 Z" fill="#f1f5f9"/>
      <!-- Head -->
      <ellipse cx="33" cy="26" rx="15" ry="13" fill="#1e293b"/>
      <!-- Perked Husky ears -->
      <polygon points="20,18 24,4 30,15" fill="#1e293b"/>
      <polygon points="22,16 24.5,8 28,15" fill="#94a3b8"/>
      <polygon points="36,15 42,4 46,18" fill="#1e293b"/>
      <polygon points="38,15 41.5,8 44,16" fill="#94a3b8"/>
      <!-- White facial mask -->
      <path d="M21,28 Q23,19 29,22 Q33,24 37,22 Q43,19 45,28 Q43,38 33,38 Q23,38 21,28 Z" fill="#f8fafc"/>
      <!-- Glowing icy-blue Husky eyes -->
      <circle cx="27.5" cy="25.5" r="2.2" fill="#38bdf8"/>
      <circle cx="38.5" cy="25.5" r="2.2" fill="#38bdf8"/>
      <circle cx="28" cy="25" r="0.8" fill="#ffffff"/>
      <circle cx="39" cy="25" r="0.8" fill="#ffffff"/>
      <!-- Nose & happy smile -->
      <ellipse cx="33" cy="30.5" rx="2.5" ry="1.8" fill="#0f172a"/>
      <path d="M30,33.5 Q33,36 36,33.5" fill="none" stroke="#0f172a" stroke-width="1.2" stroke-linecap="round"/>
      <!-- Cute red collar -->
      <path d="M23,38 Q33,42 43,38" fill="none" stroke="#f43f5e" stroke-width="2.6" stroke-linecap="round"/>
      <circle cx="33" cy="41.5" r="2.2" fill="#fbbf24"/>
    </g>

    <!-- 3D Perspective Grid Floor -->
    <g clip-path="url(#gridClip)">
      <rect x="0" y="176" width="900" height="64" fill="url(#horizonFade)"/>
      {grid_svg}
    </g>
    <line x1="0" y1="176" x2="900" y2="176" stroke="url(#accentBar)" stroke-width="1.5" opacity="0.8"/>

    <!-- Left Content Block -->
    <g transform="translate(40, 34)">
      <!-- Eyebrow pill -->
      <rect x="0" y="0" width="298" height="24" rx="12" fill="#1e293b" fill-opacity="0.85" stroke="#38bdf8" stroke-opacity="0.45"/>
      <circle cx="14" cy="12" r="4" fill="#22c55e"/>
      <text x="26" y="16" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="11" font-weight="700" fill="#7dd3fc" letter-spacing="1.1">{city} · AI FULL-STACK × 3D VISUALIZATION</text>

      <!-- Main Name -->
      <text x="0" y="66" font-family="'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif" font-size="36" font-weight="800" fill="#f8fafc" letter-spacing="0.4">{en_name} <tspan fill="#38bdf8" font-weight="400">·</tspan> <tspan fill="#e2e8f0" font-size="32">{zh_name}</tspan></text>

      <!-- Accent bar -->
      <rect x="0" y="80" width="148" height="3.5" rx="2" fill="url(#accentBar)"/>

      <!-- Tagline -->
      <text x="0" y="106" font-family="'Segoe UI', 'PingFang SC', sans-serif" font-size="14.5" font-weight="500" fill="#cbd5e1">Frontend &amp; Three.js 3D Expert  |  Building Production AI Agents &amp; Products</text>

      <!-- Footer tags -->
      <text x="0" y="130" font-family="'Fira Code', Consolas, monospace" font-size="11.5" fill="#94a3b8">Three.js · WebGL · Vue / React / TS · LLM &amp; RAG · 161+ Skills · 公众号「{wechat}」</text>
    </g>

    <!-- Bottom right subtle signature -->
    <text x="868" y="226" text-anchor="end" font-family="'Fira Code', Consolas, monospace" font-size="10.5" fill="#64748b">github.com/why-2018 · Powered by Code &amp; Huskie</text>
  </g>

  <!-- Crisp outer border -->
  <rect x="1" y="1" width="898" height="238" rx="16" fill="none" stroke="url(#accentBar)" stroke-opacity="0.45" stroke-width="1.5"/>
</svg>
'''


def build_portrait_svg() -> str:
    en_name = escape(CONFIG["english_name"])
    zh_name = escape(CONFIG["chinese_name"])
    mascot_en = escape(CONFIG["mascot_en"])
    mascot_zh = escape(CONFIG["mascot_zh"])
    wechat = escape(CONFIG["wechat_oa"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="260" viewBox="0 0 860 260" role="img" aria-label="Howard Wang and Huskie Terminal Card">
  <defs>
    <linearGradient id="termBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1020"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="termStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0.5"/>
    </linearGradient>
  </defs>

  <style>
    .blink {{ animation: blinkCursor 1.1s steps(2, start) infinite; }}
    @keyframes blinkCursor {{ to {{ opacity: 0; }} }}
  </style>

  <!-- Terminal Frame -->
  <rect x="1" y="1" width="858" height="258" rx="14" fill="url(#termBg)" stroke="url(#termStroke)" stroke-width="1.4"/>
  <!-- Top Title Bar -->
  <path d="M1,15 Q1,1 15,1 L845,1 Q859,1 859,15 L859,34 L1,34 Z" fill="#161f33"/>
  <line x1="1" y1="34" x2="859" y2="34" stroke="#1e293b" stroke-width="1"/>
  <circle cx="22" cy="18" r="5.5" fill="#ff5f56"/>
  <circle cx="40" cy="18" r="5.5" fill="#ffbd2e"/>
  <circle cx="58" cy="18" r="5.5" fill="#27c93f"/>
  <text x="430" y="22" text-anchor="middle" font-family="'Fira Code', Consolas, monospace" font-size="11.5" fill="#94a3b8">howard@beijing-lab ~ % whoami --with-husky</text>

  <!-- Left Panel: Illustrated Developer + Huskie Co-Pilot -->
  <g transform="translate(26, 48)">
    <rect x="0" y="0" width="276" height="192" rx="12" fill="#070c18" stroke="#1e293b" stroke-width="1.2"/>
    <!-- Subtle cyber glow behind desk -->
    <ellipse cx="138" cy="128" rx="108" ry="52" fill="#38bdf8" opacity="0.06"/>

    <!-- Desk -->
    <rect x="16" y="152" width="244" height="8" rx="4" fill="#1e293b"/>

    <!-- 3D Monitor on left -->
    <rect x="26" y="74" width="96" height="62" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1.4"/>
    <rect x="66" y="136" width="16" height="16" fill="#334155"/>
    <rect x="52" y="148" width="44" height="5" rx="2" fill="#475569"/>
    <!-- Wireframe 3D sphere on monitor -->
    <circle cx="74" cy="105" r="19" fill="none" stroke="#38bdf8" stroke-width="1.2"/>
    <ellipse cx="74" cy="105" rx="19" ry="7" fill="none" stroke="#818cf8" stroke-width="1"/>
    <ellipse cx="74" cy="105" rx="8" ry="19" fill="none" stroke="#38bdf8" stroke-opacity="0.7" stroke-width="1"/>
    <circle cx="38" cy="86" r="2.2" fill="#22c55e"/>
    <line x1="45" y1="86" x2="62" y2="86" stroke="#475569" stroke-width="2" stroke-linecap="round"/>

    <!-- Coffee mug -->
    <rect x="128" y="133" width="16" height="19" rx="3" fill="#f8fafc"/>
    <path d="M144,137 Q150,137 150,142 Q150,147 144,147" fill="none" stroke="#f8fafc" stroke-width="2"/>
    <path d="M133,129 Q131,124 134,121 M139,129 Q137,124 140,121" fill="none" stroke="#94a3b8" stroke-width="1.2" stroke-linecap="round"/>

    <!-- Huskie (哈总) sitting proudly on the right side of the desk -->
    <g transform="translate(154, 48)">
      <!-- Fluffy ears -->
      <polygon points="18,32 25,4 42,24" fill="#1e293b"/>
      <polygon points="23,28 27,11 37,24" fill="#cbd5e1"/>
      <polygon points="62,24 79,4 86,32" fill="#1e293b"/>
      <polygon points="67,24 77,11 81,28" fill="#cbd5e1"/>
      <!-- Head outer dark coat -->
      <ellipse cx="52" cy="48" rx="36" ry="30" fill="#1e293b"/>
      <!-- Classic Husky white trefoil mask -->
      <path d="M22,52 Q24,32 39,38 Q48,42 52,32 Q56,42 65,38 Q80,32 82,52 Q80,75 52,77 Q24,75 22,52 Z" fill="#f8fafc"/>
      <!-- Husky forehead blaze -->
      <path d="M49,26 Q52,20 55,26 L53,36 L51,36 Z" fill="#f8fafc"/>
      <!-- Expressive icy-blue eyes -->
      <ellipse cx="38" cy="48" rx="5.2" ry="5.5" fill="#0f172a"/>
      <ellipse cx="38" cy="48" rx="3.8" ry="4.1" fill="#38bdf8"/>
      <circle cx="38" cy="48" r="1.8" fill="#0f172a"/>
      <circle cx="39.5" cy="46.5" r="1.2" fill="#ffffff"/>

      <ellipse cx="66" cy="48" rx="5.2" ry="5.5" fill="#0f172a"/>
      <ellipse cx="66" cy="48" rx="3.8" ry="4.1" fill="#38bdf8"/>
      <circle cx="66" cy="48" r="1.8" fill="#0f172a"/>
      <circle cx="67.5" cy="46.5" r="1.2" fill="#ffffff"/>
      <!-- Eyebrow dots (classic Husky expression) -->
      <circle cx="39" cy="37" r="2.2" fill="#f8fafc"/>
      <circle cx="65" cy="37" r="2.2" fill="#f8fafc"/>
      <!-- Nose & happy goofy tongue -->
      <ellipse cx="52" cy="58" rx="6" ry="4.2" fill="#0f172a"/>
      <path d="M44,64 Q52,70 60,64" fill="none" stroke="#0f172a" stroke-width="2" stroke-linecap="round"/>
      <path d="M48,67 Q52,76 56,67 Z" fill="#fb7185"/>
      <!-- Chest & Collar -->
      <path d="M24,76 Q52,86 80,76 L84,104 L20,104 Z" fill="#f1f5f9"/>
      <path d="M28,77 Q52,86 76,77" fill="none" stroke="#f43f5e" stroke-width="4.5" stroke-linecap="round"/>
      <circle cx="52" cy="85" r="4.5" fill="#fbbf24" stroke="#b45309" stroke-width="1"/>
      <!-- Cute paws on desk -->
      <ellipse cx="34" cy="103" rx="9" ry="5.5" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
      <ellipse cx="70" cy="103" rx="9" ry="5.5" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
    </g>

    <!-- Caption pill inside portrait -->
    <text x="138" y="179" text-anchor="middle" font-family="'Fira Code', 'PingFang SC', monospace" font-size="10.5" fill="#7dd3fc">3D Monitor × {mascot_en} ({mascot_zh}) On Duty</text>
  </g>

  <!-- Right Panel: Structured Terminal Profile -->
  <g transform="translate(324, 58)" font-family="'Fira Code', Consolas, 'PingFang SC', monospace" font-size="12.5">
    <text x="0" y="14" fill="#38bdf8">$ <tspan fill="#e2e8f0" font-weight="700">howard --profile</tspan></text>

    <text x="0" y="42" fill="#818cf8">identity</text>
    <text x="98" y="42" fill="#f8fafc">{en_name} ({zh_name}) · Beijing, China</text>

    <text x="0" y="66" fill="#818cf8">superpower</text>
    <text x="98" y="66" fill="#38bdf8">3D Visualization (Three.js/WebGL) + Frontend Expert</text>

    <text x="0" y="90" fill="#818cf8">mission</text>
    <text x="98" y="90" fill="#f8fafc">AI Full-Stack · LLM Streaming · RAG · Agent Skills</text>

    <text x="0" y="114" fill="#818cf8">arsenal</text>
    <text x="98" y="114" fill="#cbd5e1">161+ Curated AI Skills (UI / Frontend / Red-Team)</text>

    <text x="0" y="138" fill="#818cf8">co-pilot</text>
    <text x="98" y="138" fill="#fbbf24">{mascot_en} ({mascot_zh}) — Chief Chaos &amp; Code Review Officer</text>

    <text x="0" y="162" fill="#818cf8">writing</text>
    <text x="98" y="162" fill="#cbd5e1">CSDN Tech Blog &amp; WeChat OA 「{wechat}」</text>

    <!-- Status Badge -->
    <rect x="0" y="174" width="504" height="24" rx="6" fill="#052e16" stroke="#22c55e" stroke-opacity="0.5"/>
    <circle cx="14" cy="186" r="4" fill="#22c55e"/>
    <text x="26" y="190" font-size="11.5" fill="#86efac">OPEN FOR: AI/3D Custom Dev · Advisory · Co-Founding · Remote</text>
    <rect x="490" y="180" width="7" height="12" fill="#22c55e" class="blink"/>
  </g>
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "banner.svg").write_text(build_banner_svg(), encoding="utf-8")
    (ASSETS / "portrait.svg").write_text(build_portrait_svg(), encoding="utf-8")
    print("Generated assets/banner.svg and assets/portrait.svg")


if __name__ == "__main__":
    main()
