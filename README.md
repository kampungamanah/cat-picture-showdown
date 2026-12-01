# Cutest Cat Picture Showdown

[![Competition](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)
[![Rank](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/kampungamanah/cat-picture-showdown/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)
[![Reward](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/kampungamanah/cat-picture-showdown/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)

Entry for the [Cutest Cat Picture Showdown](https://make.fun/bounty/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429) bounty on [make.fun](https://make.fun).

## The picture

An orange tabby kitten wedged into a cardboard box, caught mid-yawn:
eyes squeezed shut, mouth wide open, front paws with pink toe beans
draped over the box edge, tail curling out on the floor beside a ball
of red yarn. The box wears a taped seam and a small stamped heart.
Warm cream room, soft halo of light, flat shapes with gentle shading
— a small story in one frame.

## How it works

`main.py` draws the picture programmatically with the Python standard
library only. It builds a pixel buffer with filled ellipses, polygons,
rounded rectangles and thick lines, then writes a PNG with a hand-rolled
encoder (zlib + struct). No image files, no network, no randomness.

Run it:

```sh
python3 main.py
```

It writes a deterministic 1024×1024 PNG to `/output/entry.png` — two
runs produce a byte-identical file (18,376 bytes). The picture needs
no assets: every pixel is computed from the code in this repository.
