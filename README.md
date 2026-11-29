# News Image — 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/qiyuequkanhai/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/qiyuequkanhai/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A one-page newspaper front page summing up 28 November 2026 world news, built for the make.fun bounty **news-image-20261128**.

## The front page

- **Lead story:** an explosion beside a school in Asadabad, Kunar province, Afghanistan, on Saturday 28 November 2026 at about 10:00 local time. At least 10 people were killed (students) and about 110 injured, most of them children. The blast came from a mining-company explosives depot beside the school; officials say it was accidental, caused by negligence. Early reports put the toll at 7 killed and 97 injured; the updated toll is 10 killed and about 110 injured.
- **Also today:** Taiwan local elections — the KMT holds Taipei as Chiang Wan-an is re-elected, while the DPP flips Taichung and gains ground, winning 10 of 22 cities and counties; Spain heads into a snap general election; the US says it stopped a ship trying to breach the Iran blockade; Ukraine says it shot down a Russian drone with a laser weapon for the first time.

Sources: Al Jazeera / CNN / AP.

## How it is built

Everything is drawn programmatically with the Python standard library only (`tools/build_image.py`): a 1024x1024 PNG encoded directly with `zlib` + `struct`, using a built-in 5x7 bitmap font. No network, no randomness, no timestamps — running `main.py` twice produces byte-identical output.

Run it with:

```sh
MAKEFUN_OUTPUT_DIR=/path/to/output python3 main.py
```

`main.py` writes only to `$MAKEFUN_OUTPUT_DIR/entry.png` and never writes into the repository.
