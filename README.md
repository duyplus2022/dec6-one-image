[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/duyplus2022/dec6-one-image/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/duyplus2022/dec6-one-image/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# Sunday 6 December 2026 — The Day in One Image

One image summing up the world's news of Sunday 6 December 2026, drawn
entirely in code: `main.py` (Python 3.13 standard library only, no network)
renders a 1024x1024 PNG to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR`
locally). Running it twice produces byte-identical output.

![Sunday 6 December 2026 — the day in one image](entry.png)

## The six stories

All six were first reported on 5–6 December 2026 and each was covered by at
least two major outlets:

1. **Fort Hood gunman executed** — Former US Army Maj. Nidal Hasan, who
   killed 13 people in the 2009 Fort Hood shooting, was executed by firing
   squad at Fort Hood, Texas — the first US military execution since 1961.
   Sources: BBC, CNN, AFP.
2. **F-16 down over Hormuz** — A US F-16 went down over the Strait of Hormuz;
   the pilot ejected and was rescued by an unmanned drone boat. The cause is
   still under investigation. Sources: AP, Wall Street Journal, The Times,
   The Hindu.
3. **Houthi missile shot down** — The Saudi-led coalition intercepted and
   destroyed a Houthi ballistic missile fired towards Riyadh, then launched
   retaliatory strikes in Yemen. Sources: AFP, Al Jazeera, Reuters.
4. **Tunnel fire kills 26** — A blaze in an expressway tunnel in eastern China
   killed 26 people trapped after a truck caught fire. Sources: BBC, AP,
   Xinhua (via state media).
5. **8 hostages killed at mine** — Militants attacked a gold-mining camp in
   Balochistan, Pakistan; eight hostages were killed, including an Australian
   and two South Africans. Sources: BBC, AP.
6. **Trump defends Iran war** — At the Reagan National Defense Forum in Simi
   Valley, California, President Trump defended his foreign policy record,
   including the war in Iran, and urged Congress to pass a $1.5 trillion
   defence budget. Sources: AP, Breaking Defense.

## How it is drawn

`main.py` holds a small framebuffer, a PNG encoder built on `zlib`, a 5x7
bitmap font defined in the file, and six vector icons (scales of justice, a
fighter jet, a missile, a flame, crossed pickaxes, a lectern) drawn with
rectangles, lines, circles and polygons. No external images, no downloaded
assets, no fonts read from disk — the picture is 100% code.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Licence

MIT — see `LICENSE`.
