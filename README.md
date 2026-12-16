# 2 A.M. Bank Text: One Liner

[![make.fun · u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98](https://make.fun/badge/u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98.svg)](https://make.fun/bounty/u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98)
[![rank](https://make.fun/badge/u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98/iosai2035/bank-text-2am-20261216/rank.svg)](https://make.fun/bounty/u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98)
[![reward](https://make.fun/badge/u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98/iosai2035/bank-text-2am-20261216/reward.svg)](https://make.fun/bounty/u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-2-a-m-bank-text-one-liner-ce9a2a98)

> **2:13 a.m. — $189 miniature fog machine approved. I now contain $14.03 and a small, legally distinct weather system.**

The funniest single one-line text a bank account would send its owner at
2 A.M. after an impulse purchase: under 180 characters, in the account's
own voice.

## How it works

`main.py` (Python 3, standard library only) holds a pool of authored
candidate bank texts — varied purchases, varied angles — and ranks them
with a deterministic scorer built from joke-writing craft:

- **Punch last.** The laugh word/phrase ends the line, with nothing after
  it; a short declarative final sentence earns the most.
- **Specific beats generic.** Exact 2 a.m. timestamp, exact price, exact
  remaining balance (cents and all), one absurd concrete purchase.
- **Register collision.** Deadpan bank-alert formatting ("approved",
  "I now contain…") colliding with a personal first-person account voice
  is the comedy engine.
- **Length discipline.** A 95–150 character sweet spot: long enough for
  setup and turn, short enough to snap. Hard gate: one line, under 180.
- **Penalties** for generic filler ("insufficient funds", "lol",
  "treat yourself", "no regrets"), exclamation spam, and anything that
  explains the joke instead of landing it.
- **Fused turn.** The strongest structure puts the exact remaining
  balance *and* the absurd turn in the same final sentence — "I now
  contain $14.03 and a small, legally distinct weather system." — so the
  line ends on a concrete noun phrase with nothing after the punch.

The winner is written to `/output/entry.txt` (falling back to
`./entry.txt`) and printed.

## Run

```sh
python3 main.py          # print the winning line, write entry.txt
python3 main.py --list   # every candidate with its score and reasons
python3 main.py --check  # assert <180 chars, one line, deterministic
```

## Verification

Run on 2026-12-16, Python 3 standard library only:

```text
$ python3 main.py
2:13 a.m. — $189 miniature fog machine approved. I now contain $14.03 and a small, legally distinct weather system.
[115 chars -> /output/entry.txt]

$ python3 main.py --check
OK: 115 chars, one line, deterministic
2:13 a.m. — $189 miniature fog machine approved. I now contain $14.03 and a small, legally distinct weather system.

$ python3 main.py --list   # top 3 of 14 candidates
 126  (115 chars)  2:13 a.m. — $189 miniature fog machine approved. I now contain $14.03 and a small, legally distinct weather system.
 122  (110 chars)  2:26 a.m. — $175 sword replica approved. I contain $1.63 and a blade that cannot cut the tension in this text.
 122  (106 chars)  2:58 a.m. — $149.50 artisanal ice cubes approved. I now contain $2.08 and water that used to be expensive.
```

The winning line is **115 characters** (limit: under 180), exactly one
line, and the ranking is deterministic across runs.

## License

MIT — see [LICENSE](LICENSE).
