#!/usr/bin/env python3
"""Fetch real-time Beijing weather via Open-Meteo (no API key) and render weather.svg + husky-outfit.svg."""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CONFIG = json.loads((ROOT / "data" / "config.json").read_text(encoding="utf-8"))

WMO_MAP = {
    0: ("Clear Sky", "晴朗", "sunny"),
    1: ("Mainly Clear", "大部晴朗", "sunny"),
    2: ("Partly Cloudy", "多云", "cloudy"),
    3: ("Overcast", "阴天", "cloudy"),
    45: ("Foggy", "雾", "cloudy"),
    48: ("Rime Fog", "冻雾", "cold"),
    51: ("Light Drizzle", "小毛雨", "rain"),
    53: ("Drizzle", "毛毛雨", "rain"),
    55: ("Dense Drizzle", "细雨", "rain"),
    61: ("Light Rain", "小雨", "rain"),
    63: ("Moderate Rain", "中雨", "rain"),
    65: ("Heavy Rain", "大雨", "rain"),
    71: ("Light Snow", "小雪", "snow"),
    73: ("Moderate Snow", "中雪", "snow"),
    75: ("Heavy Snow", "大雪", "snow"),
    80: ("Rain Showers", "阵雨", "rain"),
    85: ("Snow Showers", "阵雪", "snow"),
    95: ("Thunderstorm", "雷阵雨", "rain"),
}


def fetch_beijing_weather() -> dict:
    lat = CONFIG["latitude"]
    lon = CONFIG["longitude"]
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m"
        "&timezone=Asia%2FShanghai"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "why-2018-profile-bot"})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cur = data.get("current", {})
        return {
            "temp": round(float(cur.get("temperature_2m", 2))),
            "feels": round(float(cur.get("apparent_temperature", 0))),
            "humidity": int(cur.get("relative_humidity_2m", 35)),
            "wind": round(float(cur.get("wind_speed_10m", 10)), 1),
            "code": int(cur.get("weather_code", 0)),
        }
    except Exception as exc:
        print(f"Weather fetch fallback triggered: {exc}")
        return {"temp": 2, "feels": -1, "humidity": 35, "wind": 10.0, "code": 0}


def weather_icon_svg(mood: str) -> str:
    if mood == "sunny":
        return """
        <g transform="translate(332, 34)">
          <circle cx="28" cy="28" r="14" fill="#fbbf24"/>
          <g stroke="#fbbf24" stroke-width="2.5" stroke-linecap="round">
            <line x1="28" y1="4" x2="28" y2="10"/><line x1="28" y1="46" x2="28" y2="52"/>
            <line x1="4" y1="28" x2="10" y2="28"/><line x1="46" y1="28" x2="52" y2="28"/>
            <line x1="11" y1="11" x2="15" y2="15"/><line x1="41" y1="41" x2="45" y2="45"/>
            <line x1="45" y1="11" x2="41" y2="15"/><line x1="15" y1="41" x2="11" y2="45"/>
          </g>
        </g>"""
    if mood == "rain":
        return """
        <g transform="translate(328, 32)">
          <path d="M16,38 H48 A11,11 0 0 0 46,16 A15,15 0 0 0 18,14 A12,12 0 0 0 16,38 Z" fill="#94a3b8"/>
          <g stroke="#38bdf8" stroke-width="2.4" stroke-linecap="round">
            <line x1="22" y1="44" x2="19" y2="53"/><line x1="33" y1="44" x2="30" y2="53"/><line x1="44" y1="44" x2="41" y2="53"/>
          </g>
        </g>"""
    if mood == "snow":
        return """
        <g transform="translate(328, 32)">
          <path d="M16,36 H48 A11,11 0 0 0 46,14 A15,15 0 0 0 18,12 A12,12 0 0 0 16,36 Z" fill="#cbd5e1"/>
          <circle cx="22" cy="46" r="2.8" fill="#e0f2fe"/><circle cx="34" cy="50" r="2.8" fill="#e0f2fe"/><circle cx="45" cy="45" r="2.8" fill="#e0f2fe"/>
        </g>"""
    return """
    <g transform="translate(328, 34)">
      <circle cx="42" cy="18" r="10" fill="#fbbf24" opacity="0.85"/>
      <path d="M14,42 H48 A10,10 0 0 0 46,22 A14,14 0 0 0 19,20 A11,11 0 0 0 14,42 Z" fill="#cbd5e1"/>
    </g>"""


def build_weather_svg(w: dict, now_str: str) -> str:
    label_en, label_zh, mood = WMO_MAP.get(w["code"], ("Clear Sky", "晴朗", "sunny"))
    icon = weather_icon_svg(mood)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="156" viewBox="0 0 420 156" role="img" aria-label="Live Beijing Weather">
  <defs>
    <linearGradient id="wBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b132b"/>
      <stop offset="100%" stop-color="#111c3a"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="418" height="154" rx="14" fill="url(#wBg)" stroke="#38bdf8" stroke-opacity="0.35" stroke-width="1.3"/>
  <text x="22" y="28" font-family="'Fira Code', Consolas, monospace" font-size="11" font-weight="700" fill="#38bdf8" letter-spacing="1">BEIJING LIVE · 北京实时天气</text>
  <text x="22" y="82" font-family="'Segoe UI', sans-serif" font-size="44" font-weight="800" fill="#f8fafc">{w["temp"]}°C</text>
  <text x="136" y="64" font-family="'Segoe UI', 'PingFang SC', sans-serif" font-size="15" font-weight="700" fill="#e2e8f0">{escape(label_en)}</text>
  <text x="136" y="83" font-family="'PingFang SC', 'Microsoft YaHei', sans-serif" font-size="13" fill="#94a3b8">{escape(label_zh)} · 体感 {w["feels"]}°C</text>
  {icon}
  <line x1="22" y1="106" x2="398" y2="106" stroke="#1e293b" stroke-width="1"/>
  <text x="22" y="128" font-family="'Fira Code', Consolas, monospace" font-size="11" fill="#94a3b8">Humidity {w["humidity"]}%  ·  Wind {w["wind"]} km/h</text>
  <text x="398" y="144" text-anchor="end" font-family="'Fira Code', Consolas, monospace" font-size="9.5" fill="#64748b">Synced {escape(now_str)} CST</text>
</svg>
'''


def choose_outfit(w: dict) -> tuple[str, str, str, str]:
    _, _, mood = WMO_MAP.get(w["code"], ("Clear Sky", "晴朗", "sunny"))
    temp = w["temp"]
    wind = w["wind"]
    if mood == "snow":
        return (
            "snow",
            "Snow Beanie + Scarf",
            "雪地毛线帽 + 红围巾",
            "Snow in Beijing! Huskie refuses to come inside.",
        )
    if mood == "rain":
        return (
            "rain",
            "Yellow Raincoat + Umbrella",
            "小黄雨衣 + 防风伞",
            "Rainy day. Staying dry & shipping AI workflows.",
        )
    if temp <= 6:
        return (
            "cold",
            "Winter Scarf + Earmuffs",
            "暖冬红围巾 + 护耳罩",
            "Beijing winter mode! Husky native habitat activated.",
        )
    if wind >= 24:
        return (
            "windy",
            "Cyber Aviator Goggles",
            "防风护目镜 + 酷炫围巾",
            "Classic Beijing wind! Goggles locked, 3D shaders on.",
        )
    if temp >= 25 and mood == "sunny":
        return (
            "sunny",
            "Neon Cyber Shades",
            "赛博墨镜 + 冰美式",
            "Bright sun! Shades on, AC blasting, shipping code.",
        )
    return (
        "hoodie",
        "Dev Hoodie + Iced Coffee",
        "极客卫衣 + 提神咖啡",
        "Perfect coding weather. Huskie approves this PR.",
    )


def outfit_accessories_svg(style: str) -> str:
    if style == "cold":
        return """
        <!-- Warm Winter Scarf -->
        <path d="M22,74 Q50,86 78,74 L80,86 Q50,96 20,86 Z" fill="#ef4444"/>
        <rect x="58" y="80" width="13" height="24" rx="4" fill="#dc2626"/>
        <line x1="28" y1="81" x2="72" y2="81" stroke="#fca5a5" stroke-width="2" stroke-dasharray="6,4"/>
        <!-- Fluffy Earmuffs -->
        <path d="M17,44 Q50,10 83,44" fill="none" stroke="#38bdf8" stroke-width="3.5"/>
        <ellipse cx="16" cy="48" rx="6" ry="9" fill="#f8fafc" stroke="#38bdf8" stroke-width="1.5"/>
        <ellipse cx="84" cy="48" rx="6" ry="9" fill="#f8fafc" stroke="#38bdf8" stroke-width="1.5"/>
        """
    if style == "snow":
        return """
        <!-- Winter Beanie -->
        <path d="M24,30 Q50,6 76,30 Z" fill="#3b82f6"/>
        <rect x="22" y="26" width="56" height="8" rx="4" fill="#e2e8f0"/>
        <circle cx="50" cy="11" r="6" fill="#f8fafc"/>
        <!-- Scarf -->
        <path d="M24,74 Q50,85 76,74 L78,85 Q50,94 22,85 Z" fill="#ef4444"/>
        <!-- Snowflakes -->
        <circle cx="10" cy="24" r="2.2" fill="#e0f2fe"/><circle cx="92" cy="30" r="2.5" fill="#e0f2fe"/>
        """
    if style == "rain":
        return """
        <!-- Yellow Raincoat -->
        <path d="M20,76 Q50,88 80,76 L86,104 L14,104 Z" fill="#facc15"/>
        <line x1="50" y1="82" x2="50" y2="104" stroke="#ca8a04" stroke-width="2"/>
        <!-- Mini Umbrella -->
        <path d="M74,40 Q88,20 102,40 Z" fill="#38bdf8"/>
        <line x1="88" y1="40" x2="88" y2="74" stroke="#cbd5e1" stroke-width="2"/>
        """
    if style in ("sunny", "windy"):
        return """
        <!-- Neon Cyber Sunglasses / Goggles -->
        <rect x="26" y="42" width="20" height="12" rx="4" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/>
        <rect x="54" y="42" width="20" height="12" rx="4" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/>
        <line x1="46" y1="47" x2="54" y2="47" stroke="#38bdf8" stroke-width="2"/>
        <line x1="30" y1="46" x2="36" y2="46" stroke="#7dd3fc" stroke-width="1.5" stroke-linecap="round"/>
        <line x1="58" y1="46" x2="64" y2="46" stroke="#7dd3fc" stroke-width="1.5" stroke-linecap="round"/>
        <path d="M24,76 Q50,86 76,76" fill="none" stroke="#818cf8" stroke-width="4" stroke-linecap="round"/>
        """
    return """
    <!-- Dev Hoodie -->
    <path d="M20,76 Q50,88 80,76 L86,104 L14,104 Z" fill="#312e81"/>
    <line x1="44" y1="82" x2="44" y2="96" stroke="#e2e8f0" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="56" y1="82" x2="56" y2="96" stroke="#e2e8f0" stroke-width="1.6" stroke-linecap="round"/>
    """


def build_husky_outfit_svg(w: dict) -> str:
    style, outfit_en, outfit_zh, quote = choose_outfit(w)
    acc = outfit_accessories_svg(style)
    mascot_en = escape(CONFIG["mascot_en"])
    mascot_zh = escape(CONFIG["mascot_zh"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="156" viewBox="0 0 420 156" role="img" aria-label="{mascot_en} Outfit of the Day">
  <defs>
    <linearGradient id="hBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#111827"/>
      <stop offset="100%" stop-color="#18122b"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="418" height="154" rx="14" fill="url(#hBg)" stroke="#a855f7" stroke-opacity="0.38" stroke-width="1.3"/>

  <!-- Left: Dynamic Huskie Character -->
  <g transform="translate(18, 24)">
    <rect x="0" y="0" width="104" height="108" rx="12" fill="#090d1a" stroke="#1e293b"/>
    <!-- Husky base -->
    <polygon points="20,34 26,8 40,26" fill="#1e293b"/>
    <polygon points="24,30 28,15 36,26" fill="#cbd5e1"/>
    <polygon points="60,26 74,8 80,34" fill="#1e293b"/>
    <polygon points="64,26 72,15 76,30" fill="#cbd5e1"/>
    <ellipse cx="50" cy="49" rx="31" ry="26" fill="#1e293b"/>
    <path d="M24,52 Q26,35 39,40 Q47,43 50,35 Q53,43 61,40 Q74,35 76,52 Q74,73 50,74 Q26,73 24,52 Z" fill="#f8fafc"/>
    <circle cx="38" cy="48" r="4" fill="#38bdf8"/><circle cx="38" cy="48" r="1.7" fill="#0f172a"/><circle cx="39.2" cy="46.8" r="1" fill="#ffffff"/>
    <circle cx="62" cy="48" r="4" fill="#38bdf8"/><circle cx="62" cy="48" r="1.7" fill="#0f172a"/><circle cx="63.2" cy="46.8" r="1" fill="#ffffff"/>
    <ellipse cx="50" cy="57" rx="5" ry="3.6" fill="#0f172a"/>
    <path d="M44,63 Q50,68 56,63" fill="none" stroke="#0f172a" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M47,65 Q50,72 53,65 Z" fill="#fb7185"/>
    <path d="M22,74 Q50,84 78,74 L82,104 L18,104 Z" fill="#e2e8f0"/>
    {acc}
  </g>

  <!-- Right: Outfit Info -->
  <text x="140" y="34" font-family="'Fira Code', Consolas, monospace" font-size="11" font-weight="700" fill="#c084fc" letter-spacing="0.8">{mascot_en.upper()} ({mascot_zh}) · OUTFIT OF THE DAY</text>
  <text x="140" y="64" font-family="'Segoe UI', sans-serif" font-size="17" font-weight="800" fill="#f8fafc">{escape(outfit_en)}</text>
  <text x="140" y="85" font-family="'PingFang SC', 'Microsoft YaHei', sans-serif" font-size="13" fill="#cbd5e1">{escape(outfit_zh)}</text>

  <rect x="140" y="100" width="260" height="36" rx="8" fill="#090d1a" stroke="#334155"/>
  <text x="150" y="122" font-family="'Segoe UI', sans-serif" font-size="10.8" fill="#94a3b8">"{escape(quote)}"</text>
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    cst = timezone(timedelta(hours=int(CONFIG["timezone_offset"])))
    now_str = datetime.now(cst).strftime("%Y-%m-%d %H:%M")
    weather = fetch_beijing_weather()
    (ASSETS / "weather.svg").write_text(build_weather_svg(weather, now_str), encoding="utf-8")
    (ASSETS / "husky-outfit.svg").write_text(build_husky_outfit_svg(weather), encoding="utf-8")
    print(f"Generated weather.svg & husky-outfit.svg for Beijing ({weather['temp']}C)")


if __name__ == "__main__":
    main()
