"""
Score storage module – handles reading and writing scores to a JSON file.
"""

import json
import os
from datetime import datetime


SCORES_FILE = "scores.json"


def load_scores() -> list:
    """Read all scores from the JSON file."""
    if not os.path.exists(SCORES_FILE):
        return []
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_score(player: str, score: int):
    """Append a new score entry and write back to JSON."""
    scores = load_scores()
    entry = {
        "player": player,
        "score": score,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    scores.append(entry)
    scores.sort(key=lambda e: e["score"], reverse=True)
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(scores, f, indent=2, ensure_ascii=False)


def get_high_score() -> int:
    """Return the top score from saved records."""
    scores = load_scores()
    if not scores:
        return 0
    return scores[0]["score"]


def print_leaderboard(top_n: int = 10):
    """Print top scores nicely formatted."""
    scores = load_scores()
    if not scores:
        print("  No scores recorded yet.")
        return
    print(f"\n  {'#':<4} {'Player':<20} {'Score':<8} {'Date'}")
    print("  " + "─" * 50)
    for i, entry in enumerate(scores[:top_n], 1):
        print(f"  {i:<4} {entry['player']:<20} {entry['score']:<8} {entry['date']}")
    print()
