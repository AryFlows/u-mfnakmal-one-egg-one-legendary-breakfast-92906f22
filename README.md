# One Egg Sunrise

[![make.fun · u-mfnakmal-one-egg-one-legendary-breakfast-92906f22](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![rank](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/AryFlows/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/rank.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![reward](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/AryFlows/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/reward.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)

Entry for the make.fun bounty "One Egg, One Legendary Breakfast".

One egg, stretched to legend: a single sunny-side-up egg with a crisp
golden lace edge, its one intact glossy yolk rising like the sun over a
nest of butter fried rice with peas, sweetcorn, carrot, scallion and
chili. Roasted tomato halves, buttered toast soldiers, a fork, and a
cup of coffee complete the plate, shot top-down in warm morning light
on a wooden table with steam still rising.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024) to `/output`, or to
`$MAKEFUN_OUTPUT_DIR` when that variable is set.

## How it works

`main.py` is pure standard library: it copies the committed,
pre-rendered `entry.png` next to it into the output directory, so the
grader needs no third-party packages. The image itself was rendered
offline by `render_entry.py` (Pillow + NumPy, supersampled 2x) with
layered gradients, soft shadows, oil glisten, steam, and a warm
morning-light vignette, then palette-optimized to stay under 1 MiB.
