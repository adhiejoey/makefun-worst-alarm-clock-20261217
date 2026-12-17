# Snooze Wins

[![make.fun bounty](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/c/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/adhiejoey/makefun-worst-alarm-clock-20261217/rank.svg)](https://make.fun/c/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/adhiejoey/makefun-worst-alarm-clock-20261217/reward.svg)](https://make.fun/c/u-kiencx-world-s-worst-alarm-clock-20261217)

The world's most useless alarm clock throws everything it has at one
impossibly sleepy orange cat, all at the same time: ringing bells, a
megaphone at the ear, a feather at the cheek, a steaming mug of coffee,
a bucket of water tipping overhead, and a lamp blasted straight at the
pillow. None of it lands. The cat sleeps through the whole assault in a
sleep mask and earmuffs, dreaming of a fish, one paw parked firmly on
the giant snooze button — while the alarm clock itself, eyes shut and
mouth wide in a huge yawn, is clearly about to fall asleep on the job.
Snooze wins. No text or captions anywhere in the picture.

## Run

Pure Python 3 standard library, no dependencies. The program draws the
scene with a hand-rolled rasterizer at 2x supersampling, encodes the PNG
by hand, and writes a deterministic 1024x1024 `entry.png`:

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

`MAKEFUN_OUTPUT_DIR` defaults to `/output` when unset. Two runs produce
byte-identical output.
