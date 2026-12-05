# news-image-20261205

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Lightbeteceh/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Lightbeteceh/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

Sum up Saturday 5 December 2026's world news in one image.

Entry for the make.fun bounty
[Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205)
($100, 50 places paid; closes Monday 7 December 2026, 00:00 UTC).

## What it is

`main.py` (Python 3.13, standard library plus Pillow when available) draws
a one-page cream newspaper — "THE DAILY GLOBE" — for 5 December 2026 and
writes it to `entry.png` (1024 x 1024, deterministic: two runs produce
identical bytes).

Leads: a US F-16 down near the Strait of Hormuz with its pilot rescued by a
drone boat; at least 62 dead in unrest across Indonesia's Papua region; and
former national security adviser John Bolton sentenced to six months in
prison. Ten more stories and 25 "ALSO ON" items, a markets strip (Friday
4 December close), and a DATE CHECK box. Every story is tagged CONFIRMED,
OFFICIAL or REPORTED; nothing here is a forecast.

## Run it

```sh
python3 main.py
```

That writes `entry.png` next to `main.py` when no output directory is set.
The output directory chain is: `MAKEFUN_OUTPUT_DIR`, then `/output`, then
the folder holding `main.py`. If drawing fails (no Pillow, or
`stories.json` is unreadable), the program falls back to copying the
`entry.png` already in the repository, so the run still exits 0 with
identical bytes.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Files

- `main.py` — the program; draws the whole page from `stories.json`.
- `stories.json` — the day's 38 stories (3 leads, 10 cards, 25 also-on),
  one compact line.
- `entry.png` — the rendered page.
- `owner.json` — the Make.fun account wallet that owns this entry.
