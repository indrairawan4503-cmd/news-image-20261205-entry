# Saturday 5 December 2026: 35 sourced stories, 8 regions, one front page

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/indrairawan4503-cmd/news-image-20261205-entry/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/indrairawan4503-cmd/news-image-20261205-entry/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

<sub>Entered on [make.fun](https://make.fun/?ref=8dxq9bq0&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>

## What this is

A classic broadsheet front page that sums up the world news of **Saturday 5 December 2026** in a single image: masthead, date, three illustrated lead stories and 32 short story blocks across 8 regions — 35 stories in total, every one first reported on 5 December 2026.

Lead stories: the grenade attack that wounded three Lebanese soldiers amid Hezbollah protests; Bitcoin falling below $50,000 on encryption-security fears; ex-Trump adviser John Bolton sentenced to six months in prison.

## How it works

`main.py` (Python 3.13, standard library only) draws the whole front page with its own 5x7 bitmap font and writes a PNG with its own minimal encoder (zlib + struct). No network, no randomness, no timestamps — two runs write byte-identical files. It writes to `/output/entry.png` first, then copies to the repo root.
