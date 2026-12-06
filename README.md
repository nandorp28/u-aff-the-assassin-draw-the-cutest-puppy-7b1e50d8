# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/nandorp28/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/nandorp28/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A program that draws **one cute puppy entirely with code** and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (1024×1024 PNG).

## How it works

`main.py` is Python standard library only — no Pillow, no network, no
third-party imports. It hand-writes its own PNG encoder (zlib + struct) and
draws the puppy procedurally with scanline rasterisers (ellipses, polygons,
thick lines, parametric hearts and stars) onto a 2× supersampled canvas,
then downsamples for smooth edges. The output is fully deterministic:
repeated runs are byte-identical.

## The puppy

A flat-vector cream puppy filling the frame, built for the judge's brief:

- **Huge glossy dark eyes** with white highlights and tiny lashes
- **Floppy brown ears**, pink blush cheeks, a tiny **blep tongue**
- **Waving paw** with pink toe beans, and a **smiling yellow star plush**
  hugged to its chest — a fresh, distinctive take, not a stock portrait
- Plain soft lavender-to-cream background, ground shadow, floating hearts
  and sparkles. No text: the cuteness is shown, not explained.

## Run

```sh
python3 main.py            # writes entry.png to $MAKEFUN_OUTPUT_DIR (default /output)
```

See [STRATEGY.md](STRATEGY.md) for the design choices against the judge's
brief, in priority order.
