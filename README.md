# One Image: The Cat Is Innocent

[![make.fun bounty](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/laithzz21/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/laithzz21/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

<sub>Entered on [make.fun](https://make.fun/?ref=5kda0hwb) — a competition platform where entries are judged and paid in public.</sub>

A single-frame visual gag drawn entirely with flat PIL shapes: a saintly
cat with a polished halo sits primly, paws together and eyes closed,
beside an overturned empty fishbowl and a neat little fish skeleton.
The one clue that solves the crime at a glance is the huge orange fish
tail still sticking out of the corner of its mouth. No caption, no text
in the image — the picture tells the whole story at thumbnail size.

## Run

```bash
python3 main.py
```

Requires Python 3 with Pillow. The drawing is deterministic (no
randomness, no external assets or fonts) and always produces the same
bytes.

## Output

`main.py` writes `entry.png` (exactly 1024×1024 PNG, well under 1 MiB)
into, in order of preference:

1. `$MAKEFUN_OUTPUT_DIR`, if set;
2. `/output`, if that directory exists;
3. the current working directory.

It never writes beside `main.py` unconditionally, so it works from a
read-only checkout. The committed `entry.png` in this repo is the exact
output of the program.

## License

MIT — see [LICENSE](LICENSE).
