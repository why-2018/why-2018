#!/usr/bin/env python3
"""Community Tic-Tac-Toe game engine synchronized across README.md and README.zh-CN.md."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "data" / "ttt_state.json"
CONFIG = json.loads((ROOT / "data" / "config.json").read_text(encoding="utf-8"))

START_MARKER = "<!-- TTT:START -->"
END_MARKER = "<!-- TTT:END -->"
CELL_NAMES = ["A1", "B1", "C1", "A2", "B2", "C2", "A3", "B3", "C3"]
WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]


def load_state() -> dict:
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check_winner(board: list[str]) -> str | None:
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def render_board_markdown(state: dict, lang: str = "en") -> str:
    user = CONFIG["github_username"]
    board = state["board"]

    def cell(idx: int) -> str:
        val = board[idx]
        if val == "X":
            return "❌"
        if val == "O":
            return "⭕"
        coord = CELL_NAMES[idx]
        return f"[⬜](https://github.com/{user}/{user}/issues/new?title=ttt%3A%20move%20{coord})"

    rows = [
        "| | A | B | C |",
        "| :---: | :---: | :---: | :---: |",
        f"| **1** | {cell(0)} | {cell(1)} | {cell(2)} |",
        f"| **2** | {cell(3)} | {cell(4)} | {cell(5)} |",
        f"| **3** | {cell(6)} | {cell(7)} | {cell(8)} |",
    ]

    turn_icon = "❌ (X)" if state["turn"] == "X" else "⭕ (O)"
    wins = sorted(state.get("wins", {}).items(), key=lambda kv: kv[1], reverse=True)[:5]
    if wins:
        lb = " · ".join(f"`@{u}`: {n}" for u, n in wins)
    else:
        lb = "Be the first champion!" if lang == "en" else "虚位以待，快来赢下首局！"

    last_player = state.get("last_player", user)
    last_move = state.get("last_move", "B2")
    last_sym = state.get("last_symbol", "X")

    if lang == "zh":
        meta = (
            f"\n**当前轮次：** {turn_icon} 落子 · **第 #{state['game_number']} 局**\n"
            f"**上一步：** `@{last_player}` 下在 `{last_move}` ({last_sym})\n"
            f"**战绩榜：** {lb} · **平局：** {state.get('draws', 0)}"
        )
    else:
        meta = (
            f"\n**Turn:** {turn_icon} to move · **Game #{state['game_number']}**\n"
            f"**Last move:** `@{last_player}` took `{last_move}` as {last_sym}\n"
            f"**Hall of Fame:** {lb} · **Draws:** {state.get('draws', 0)}"
        )
    return "\n".join(rows) + "\n" + meta


def update_readmes(state: dict) -> None:
    pattern = re.compile(rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}", re.DOTALL)
    for fname, lang in [("README.md", "en"), ("README.zh-CN.md", "zh")]:
        p = ROOT / fname
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        block = f"{START_MARKER}\n\n{render_board_markdown(state, lang)}\n\n{END_MARKER}"
        if pattern.search(text):
            p.write_text(pattern.sub(lambda _: block, text, count=1), encoding="utf-8")


def apply_move(actor: str, title: str) -> str:
    state = load_state()
    m = re.search(r"move\s+([ABC][123])", title, re.I)
    if not m:
        return f"Invalid move syntax in `{title}`. Click an empty ⬜ square on the README to play!"

    coord = m.group(1).upper()
    idx = CELL_NAMES.index(coord)
    if state.get("last_player", "").lower() == actor.lower():
        return f"Hold on @{actor}! Wait for someone else to take the next turn so everyone gets to play. 🐾"
    if state["board"][idx]:
        return f"Square `{coord}` is already taken! Pick another empty ⬜ square on the board."

    sym = state["turn"]
    state["board"][idx] = sym
    state["last_player"] = actor
    state["last_move"] = coord
    state["last_symbol"] = sym

    winner = check_winner(state["board"])
    if winner:
        state.setdefault("wins", {})
        state["wins"][actor] = int(state["wins"].get(actor, 0)) + 1
        finished_game = state["game_number"]
        state["game_number"] = int(finished_game) + 1
        state["board"] = [""] * 9
        state["turn"] = "X"
        state["last_player"] = ""
        reply = f"🎉 **@{actor} wins Game #{finished_game} as {winner}!** You're on the Hall of Fame. A fresh board for Game #{state['game_number']} is ready!"
    elif all(state["board"]):
        state["draws"] = int(state.get("draws", 0)) + 1
        finished_game = state["game_number"]
        state["game_number"] = int(finished_game) + 1
        state["board"] = [""] * 9
        state["turn"] = "X"
        state["last_player"] = ""
        reply = f"🤝 **Game #{finished_game} ended in a draw!** Thanks @{actor}. A fresh board for Game #{state['game_number']} is ready!"
    else:
        state["turn"] = "O" if sym == "X" else "X"
        reply = f"✅ Move recorded! @{actor} placed **{sym}** at `{coord}`. Next up: **{state['turn']}**!"

    save_state(state)
    update_readmes(state)
    return reply


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-only", action="store_true")
    parser.add_argument("--actor", default=os.environ.get("ISSUE_AUTHOR", ""))
    parser.add_argument("--title", default=os.environ.get("ISSUE_TITLE", ""))
    parser.add_argument("--reply-file", default="")
    args = parser.parse_args()

    if args.render_only or not args.actor:
        update_readmes(load_state())
        print("Rendered Tic-Tac-Toe boards in README.md and README.zh-CN.md")
        return

    reply = apply_move(args.actor, args.title)
    if args.reply_file:
        Path(args.reply_file).write_text(reply, encoding="utf-8")
    print(reply)


if __name__ == "__main__":
    main()
