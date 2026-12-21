#!/usr/bin/env python3
"""Sync latest CSDN technical articles into README.md and README.zh-CN.md."""

from __future__ import annotations

import email.utils
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "data" / "config.json").read_text(encoding="utf-8"))

START_MARKER = "<!-- CSDN:START -->"
END_MARKER = "<!-- CSDN:END -->"


def fetch_csdn_posts(limit: int = 6) -> list[dict]:
    req = urllib.request.Request(
        CONFIG["csdn_rss"],
        headers={"User-Agent": "Mozilla/5.0 (compatible; why-2018-profile-sync/1.0)"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read()
    root = ET.fromstring(raw)
    posts: list[dict] = []
    for item in root.findall("./channel/item")[:limit]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_raw = (item.findtext("pubDate") or "").strip()
        date_str = pub_raw[:16]
        try:
            dt = email.utils.parsedate_to_datetime(pub_raw)
            date_str = dt.strftime("%Y-%m-%d")
        except Exception:
            pass
        if title and link:
            posts.append({"title": title, "link": link, "date": date_str})
    return posts


def replace_section(path: Path, body: str) -> None:
    if not path.exists():
        return
    content = path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{body}\n{END_MARKER}"
    if pattern.search(content):
        updated = pattern.sub(lambda _: replacement, content, count=1)
        path.write_text(updated, encoding="utf-8")


def main() -> None:
    posts = fetch_csdn_posts(limit=6)
    if not posts:
        print("No CSDN posts fetched; keeping existing section.")
        return

    en_lines = ["| Date | Latest Technical Deep-Dives (CSDN · Auto-Synced) |", "| :--- | :--- |"]
    zh_lines = ["| 发布日期 | 最新技术实战文章（CSDN 自动同步） |", "| :--- | :--- |"]
    for p in posts:
        safe_title = p["title"].replace("|", "\\|")
        en_lines.append(f"| `{p['date']}` | [{safe_title}]({p['link']}) |")
        zh_lines.append(f"| `{p['date']}` | [{safe_title}]({p['link']}) |")

    replace_section(ROOT / "README.md", "\n".join(en_lines))
    replace_section(ROOT / "README.zh-CN.md", "\n".join(zh_lines))
    print(f"Synced {len(posts)} CSDN posts into README.md and README.zh-CN.md")


if __name__ == "__main__":
    main()
