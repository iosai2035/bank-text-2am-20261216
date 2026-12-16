#!/usr/bin/env python3
"""2 A.M. Bank Text — a deterministic scored one-liner generator.

The brief: the funniest single one-line text a bank account would send its
owner at 2 A.M. after an impulse purchase, under 180 characters, in the
account's own voice. Judged pairwise: comedic punch first, then
specificity, then surprise.

Craft rules encoded in the scorer (from joke-writing research):
  * the punch/laugh word goes LAST, with nothing after it;
  * specific beats generic — exact time, exact price, exact remaining
    balance, one absurd concrete purchase;
  * setup creates an expectation (a routine bank alert), the turn breaks
    it but still makes sense;
  * cut every word that does not serve the twist;
  * the comedy engine is register collision: deadpan bank-alert formatting
    colliding with a personal, first-person account voice.
"""

from __future__ import annotations

import argparse
import os
import re
import sys

MAX_CHARS = 180

# ---------------------------------------------------------------------------
# Candidate pool: each is one line, under 180 chars, in the account's voice.
# Varied purchases and angles so the scorer has something real to rank.
# ---------------------------------------------------------------------------
CANDIDATES: list[str] = [
    "2:13 a.m. — $189 miniature fog machine approved. I now contain $14.03 and a small, legally distinct weather system.",
    "2:07 a.m. — $74.99 for a left-handed screwdriver set approved. Balance: $3.12. I contain multitudes, none of them money.",
    "2:41 a.m. — $212 inflatable kayak approved. I hold $6.40 and, technically, a boat. We live on the fourth floor.",
    "2:02 a.m. — $39.95 singing fish approved. Balance $18.77. It sings. I have started humming along. Send help, not money.",
    "2:58 a.m. — $149.50 artisanal ice cubes approved. I now contain $2.08 and water that used to be expensive.",
    "2:19 a.m. — $64 telescope approved. Balance: $11.26. You can now see Saturn clearly and your rent not at all.",
    "2:33 a.m. — $97.40 of imported gravel approved. I contain $5.61 and, per the invoice, 'decorative stones.'",
    "2:11 a.m. — $58.99 drone approved. Balance $9.34. It flies for nine minutes. So, briefly, did your savings.",
    "2:47 a.m. — $120 weighted blanket approved. I hold $4.15. It weighs 15 pounds. So does this decision.",
    "2:05 a.m. — $83.25 cheese subscription approved. Balance: $7.90. Month one of twelve. I have made my peace with cheddar.",
    "2:26 a.m. — $175 sword replica approved. I contain $1.63 and a blade that cannot cut the tension in this text.",
    "2:52 a.m. — $49.99 fog-scented candle approved. Balance $12.44. Your apartment will smell like a decision.",
    "2:16 a.m. — $229 massage gun approved. I now hold $0.87. It has four speeds. This is the fastest I have ever emptied.",
    "2:37 a.m. — $66.66 haunted doll approved. Balance: $13.13. She has already moved twice. I am scared and overdrawn-adjacent.",
]

# Words that mark a concrete, absurd, picture-able object.
ABSURD_OBJECTS = (
    "fog machine", "screwdriver", "kayak", "singing fish", "ice cubes",
    "telescope", "gravel", "drone", "weighted blanket", "cheese",
    "sword", "candle", "massage gun", "haunted doll",
)

# Generic filler that kills a joke: penalised wherever it appears.
GENERIC_PENALTIES = {
    "insufficient funds": 18,
    "lol": 25,
    "treat yourself": 20,
    "you deserve it": 18,
    "no regrets": 14,
    "yolo": 22,
    "just kidding": 16,
    "haha": 20,
}

TIME_RE = re.compile(r"\b2:\d{2}\s*a\.m\.")
MONEY_RE = re.compile(r"\$\d+(?:\.\d{2})?")
FIRST_PERSON_RE = re.compile(r"\b(I|my|me)\b")


def score(text: str) -> tuple[int, list[str]]:
    """Score one candidate; return (points, human-readable reasons)."""
    reasons: list[str] = []
    points = 0

    # Hard gates: one line, under the limit.
    if "\n" in text or len(text) >= MAX_CHARS:
        return -10_000, ["hard gate: must be one line under 180 chars"]

    # Length sweet spot: long enough for setup + turn, short enough to snap.
    n = len(text)
    if 95 <= n <= 150:
        points += 20
        reasons.append(f"length {n} in 95-150 sweet spot (+20)")
    elif 80 <= n < 95 or 150 < n <= 165:
        points += 10
        reasons.append(f"length {n} near sweet spot (+10)")
    else:
        reasons.append(f"length {n} outside sweet spot (+0)")

    # Specificity: exact time, exact price, exact remaining balance.
    if TIME_RE.search(text):
        points += 15
        reasons.append("exact 2 a.m. timestamp (+15)")
    amounts = MONEY_RE.findall(text)
    if len(amounts) >= 2:
        points += 20
        reasons.append(f"price + remaining balance {amounts} (+20)")
    elif len(amounts) == 1:
        points += 8
        reasons.append("one exact amount (+8)")
    if any("." in a for a in amounts):
        points += 5
        reasons.append("cents-level precision (+5)")

    # One absurd concrete purchase.
    if any(obj in text.lower() for obj in ABSURD_OBJECTS):
        points += 12
        reasons.append("concrete absurd purchase (+12)")

    # The account speaks in first person — register collision.
    if FIRST_PERSON_RE.search(text):
        points += 12
        reasons.append("account first-person voice (+12)")
    if re.search(r"\bI (now )?(contain|hold)\b", text):
        points += 8
        reasons.append("deadpan 'I contain/hold' alert register (+8)")

    # Punch in the final third, ending on a concrete noun phrase:
    # a final sentence that is short, declarative, and period-terminated.
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    if len(sentences) >= 2:
        last = sentences[-1]
        if len(last) <= 70 and last.endswith("."):
            points += 14
            reasons.append("short declarative punch sentence last (+14)")
        if "!" not in text:
            points += 4
            reasons.append("deadpan: no exclamation (+4)")
        # Strongest structure: the final sentence carries BOTH the exact
        # remaining balance and the absurd turn in one breath, so the
        # punch lands on a concrete noun phrase with nothing after it
        # ("I now contain $14.03 and a small, legally distinct weather
        # system."). A balance stranded in a middle sentence, or a final
        # sentence with no money in it, splits setup from turn.
        if MONEY_RE.search(last) and " and " in last:
            points += 12
            reasons.append("balance + turn fused in final sentence (+12)")
        # Rule-of-three rhythm in the punch ("small, legally distinct
        # weather system") reads as deliberate deadpan, not accident.
        if re.search(r"\b\w+, (?:\w+ ){2,3}\w+\.$", last):
            points += 4
            reasons.append("triadic adjective rhythm in punch (+4)")

    # Penalties: generic filler, exclamation spam, explaining the joke.
    lowered = text.lower()
    for phrase, penalty in GENERIC_PENALTIES.items():
        if phrase in lowered:
            points -= penalty
            reasons.append(f"generic phrase {phrase!r} (-{penalty})")
    if text.count("!") > 1:
        points -= 15
        reasons.append("exclamation spam (-15)")

    return points, reasons


def ranked() -> list[tuple[int, str, list[str]]]:
    """All candidates scored, best first; ties broken by text (deterministic)."""
    scored = [(score(c)[0], c, score(c)[1]) for c in CANDIDATES]
    return sorted(scored, key=lambda row: (-row[0], row[1]))


def winner() -> str:
    return ranked()[0][1]


def write_entry(text: str) -> str:
    """Write the winner to /output/entry.txt, falling back to ./entry.txt."""
    for path in ("/output/entry.txt", "entry.txt"):
        try:
            directory = os.path.dirname(path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt anywhere")


def check() -> int:
    """Assert the contract: <180 chars, one line, deterministic."""
    first, second = winner(), winner()
    assert first == second, "generator is not deterministic"
    assert "\n" not in first, "winner is not one line"
    assert len(first) < MAX_CHARS, f"winner is {len(first)} chars (>= 180)"
    assert TIME_RE.search(first), "winner lacks an exact 2 a.m. time"
    assert len(MONEY_RE.findall(first)) >= 2, "winner lacks price + balance"
    print(f"OK: {len(first)} chars, one line, deterministic")
    print(first)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true",
                        help="show every candidate with its score")
    parser.add_argument("--check", action="store_true",
                        help="assert winner is <180 chars, one line, deterministic")
    args = parser.parse_args(argv)

    if args.check:
        return check()

    if args.list:
        for points, text, reasons in ranked():
            print(f"{points:>4}  ({len(text):>3} chars)  {text}")
            for reason in reasons:
                print(f"        - {reason}")
        return 0

    text = winner()
    path = write_entry(text)
    print(text)
    print(f"[{len(text)} chars -> {path}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
