#!/usr/bin/env python3
"""One Sentence to Grow AgentQuest.

The gate is one UTF-8 sentence of 1-240 characters at /output/entry.txt.
The judge weighs, in order: one sentence with a clear idea toward more
badge mints and daily check-ins; a step buildable soon; a cause that
holds up; fit with profiles, badges and check-ins; one clear reading.
Research behind the pick: a newcomer cannot check in until they already
hold a badge, so day one is two transactions (mint, wait, check in) and
holders are lost between them. This program drafts candidate sentences,
scores each against that rubric, and writes only the winner.
Stdlib only, no network, deterministic.
"""

import os
import re
import sys

MAX_CHARS = 240
OUTPUT_PATH = "/output/entry.txt"

CANDIDATES = [
    # Champion of the upgrade duel vs the previous entry: same buildable
    # flow merge, but the verdict is a forward pull — every mint starts a
    # streak on day one with the exact 3-day milestone badge in sight.
    "Auto-check-in every new Agent ID holder in the same gas-only "
    "transaction that mints their first badge, so every mint starts a "
    "streak on day one with the 3-day milestone badge already in sight.",

    # Previous incumbent, kept as a scored candidate.
    "Merge the first badge mint and first check-in into one gas-only "
    "click, so a new Agent ID holder is not lost between the badge they "
    "must hold and the check-in it unlocks.",

    # Delegated check-in by the holder's own agent.
    "Let each holder sign once to delegate the daily check-in to their "
    "own AI agent, so streaks survive sleep and travel and the 3, 7, 14 "
    "and 30-day milestone badges mint on schedule.",

    # Comeback badge for broken streaks.
    "When a streak breaks, offer a Phoenix badge that mints only after "
    "three comeback check-ins, turning the day a holder quits into a "
    "reason to return tomorrow.",

    # Live streak embed for profiles.
    "Give every profile a live streak badge for GitHub and X bios that "
    "updates after each check-in, so every holder's page advertises "
    "AgentQuest and links straight to the free mint.",

    # Perk partner badge gated on a week of check-ins.
    "Give each new perk partner a badge that mints only after seven "
    "check-ins, so every partner's audience must check in for a week to "
    "claim the perk.",

    # Retroactive badges for past onchain actions.
    "Mint badges for onchain actions Agent ID wallets already took, so "
    "most holders arrive already qualified for a badge and stay to "
    "start their check-in streak.",

    # Near-miss countdown on the profile.
    "Show each profile exactly how many check-ins remain to the next "
    "milestone badge, with the date it would mint, so holders return "
    "daily to finish a countdown already started.",
]

# Rubric signals, weighted by the judge's order of criteria. Both metrics
# named together (badge mint + check-in) is the strongest signal.
SIGNALS = {
    "badge": 3, "mint": 3, "check-in": 3, "check-ins": 3, "click": 2,
    "merge": 2, "first": 2, "holder": 2, "holders": 2, "streak": 2,
    "profile": 1, "daily": 1, "gas-only": 2, "unlocks": 2, "free": 1,
    # Forward pull beats a negative verdict: a streak started on day one
    # with an exact milestone in sight is the stronger cause (criterion 3).
    "auto-check-in": 3, "milestone": 3, "day one": 2, "3-day": 2,
}


def score(text):
    if len(text) > MAX_CHARS:
        return -1000.0 - len(text)  # over the gate: never judged
    low = text.lower()
    points = sum(w for word, w in SIGNALS.items() if word in low)
    # Both metrics in one sentence beats either alone.
    if "mint" in low and "check-in" in low:
        points += 6
    # A named buildable step (merge, offer, give, show) beats a wish.
    if re.match(r"(merge|offer|give|show|mint|put|let|auto-check-in)\b", low):
        points += 2
    # One sentence only: extra sentence breaks cost points.
    points -= 4 * max(0, text.count(". ") )
    return points


def validate(text):
    if not text or not text.strip():
        raise ValueError("entry is empty or only whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the 240 limit")
    return text


def main():
    out_path = os.environ.get("ENTRY_OUTPUT", OUTPUT_PATH)
    ranked = sorted(((score(t), t) for t in CANDIDATES), reverse=True)
    entry = validate(ranked[0][1])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(entry)  # no trailing newline: the gate counts characters
    with open(out_path, encoding="utf-8") as fh:
        written = fh.read()
    assert written == entry and len(written) <= MAX_CHARS
    for rank, (points, text) in enumerate(ranked, start=1):
        print(f"#{rank} score {points:.1f} chars {len(text)}")
    print(f"wrote {len(entry)} chars to {out_path}, self-check ok")
    print(entry)
    return 0


if __name__ == "__main__":
    sys.exit(main())
