#!/usr/bin/env python3
"""Fetch real-time Beijing weather via Open-Meteo and render weather.svg + studio-illustrated husky-outfit.svg."""

from __future__ import annotations

import base64
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
MASCOT_DIR = ASSETS / "mascot"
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


def img_data_uri(filename: str) -> str:
    raw = (MASCOT_DIR / filename).read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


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
        return {"temp": 0, "feels": -3, "humidity": 35, "wind": 10.0, "code": 0}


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
    if mood == "rain":
        return (
            "husky-rain.jpg",
            "Yellow Raincoat",
            "防雨小黄雨衣",
            "Rainy day. Staying dry & shipping AI.",
        )
    if mood == "snow":
        return (
            "husky-winter.jpg",
            "Snow Scarf + Earmuffs",
            "雪地红围巾 + 护耳罩",
            "Snow in Beijing! Huskie refuses to go in.",
        )
    if temp <= 8:
        return (
            "husky-winter.jpg",
            "Winter Scarf + Earmuffs",
            "暖冬红围巾 + 护耳罩",
            "Beijing winter! Husky native mode ON.",
        )
    return (
        "husky-happy.jpg",
        "Cyber Headphones Mode",
        "赛博监听耳机 + 满血写码",
        "Great coding weather. Huskie approves!",
    )


def build_husky_outfit_svg(w: dict) -> str:
    img_file, outfit_en, outfit_zh, quote = choose_outfit(w)
    mascot_uri = img_data_uri(img_file)
    mascot_en = escape(CONFIG["mascot_en"])
    mascot_zh = escape(CONFIG["mascot_zh"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="420" height="156" viewBox="0 0 420 156" role="img" aria-label="{mascot_en} Outfit of the Day">
  <defs>
    <linearGradient id="hBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#111827"/>
      <stop offset="100%" stop-color="#18122b"/>
    </linearGradient>
    <linearGradient id="hRing" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#a855f7"/>
    </linearGradient>
    <clipPath id="outfitAvatarClip">
      <rect x="0" y="0" width="112" height="112" rx="14"/>
    </clipPath>
  </defs>
  <rect x="1" y="1" width="418" height="154" rx="14" fill="url(#hBg)" stroke="#a855f7" stroke-opacity="0.4" stroke-width="1.3"/>

  <!-- Left: Studio Pixar-3D Dynamic Huskie Outfit -->
  <g transform="translate(16, 22)">
    <image x="0" y="0" width="112" height="112" preserveAspectRatio="xMidYMid slice" clip-path="url(#outfitAvatarClip)" href="{mascot_uri}" xlink:href="{mascot_uri}"/>
    <rect x="0" y="0" width="112" height="112" rx="14" fill="none" stroke="url(#hRing)" stroke-width="1.8"/>
  </g>

  <!-- Right: Outfit Info -->
  <text x="142" y="34" font-family="'Fira Code', Consolas, monospace" font-size="10.8" font-weight="700" fill="#c084fc" letter-spacing="0.7">{mascot_en.upper()} ({mascot_zh}) · OUTFIT OF THE DAY</text>
  <text x="142" y="64" font-family="'Segoe UI', sans-serif" font-size="16.5" font-weight="800" fill="#f8fafc">{escape(outfit_en)}</text>
  <text x="142" y="85" font-family="'PingFang SC', 'Microsoft YaHei', sans-serif" font-size="13" fill="#cbd5e1">{escape(outfit_zh)}</text>

  <rect x="142" y="100" width="260" height="36" rx="8" fill="#090d1a" stroke="#334155"/>
  <text x="152" y="122" font-family="'Fira Code', 'Segoe UI', monospace" font-size="9.6" fill="#94a3b8">"{escape(quote)}"</text>
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    cst = timezone(timedelta(hours=int(CONFIG["timezone_offset"])))
    now_str = datetime.now(cst).strftime("%Y-%m-%d %H:%M")
    weather = fetch_beijing_weather()
    (ASSETS / "weather.svg").write_text(build_weather_svg(weather, now_str), encoding="utf-8")
    (ASSETS / "husky-outfit.svg").write_text(build_husky_outfit_svg(weather), encoding="utf-8")
    print(f"Generated weather.svg & studio husky-outfit.svg for Beijing ({weather['temp']}C)")


if __name__ == "__main__":
    main()
