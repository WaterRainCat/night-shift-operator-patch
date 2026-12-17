# Night Shift Operator — Retro Mission Patch

[![make.fun bounty](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/WaterRainCat/night-shift-operator-patch/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/WaterRainCat/night-shift-operator-patch/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

An original retro-futuristic mission patch for an autonomous night-shift
AI operator, rendered entirely in code — no image assets, no third-party
libraries.

A cream robot operator with one big glowing cyan eye sits at the centre of
a circular embroidered-style patch: gold crescent moon, four-point stars, a
tilted orbit ring with a small ringed planet, and a gold banner reading
**NIGHT SHIFT OPERATOR**, with "AUTONOMOUS UNIT" above and "EST. 03:00"
below. Bold geometric shapes and a limited navy/gold/orange/teal palette in
mid-century screen-print style keep it readable at sleeve-patch size.

## How it works

`main.py` uses only the Python standard library:

- Draws into a 1024×1024 RGB pixel buffer with hand-written primitives
  (circles, annuli, crescents, polygons, rounded rectangles, sparkles).
- Lettering comes from a small hand-made 5×7 bitmap font, scaled up.
- Encodes the PNG by hand with `zlib` + `struct` (no PIL).
- Reads the output back and validates the gate: PNG, exactly 1024×1024,
  at most 1 MiB.

## Run

```sh
python3 main.py                       # writes /output/entry.png
OUTPUT_PATH=entry.png python3 main.py # or choose the path
```

## License

MIT — see [LICENSE](LICENSE).
