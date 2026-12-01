# Cutest Dog Picture Showdown — Milo the Puppy

[![make.fun · u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d.svg)](https://make.fun/c/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/walta-exchange/rank.svg)](https://make.fun/c/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/walta-exchange/reward.svg)](https://make.fun/c/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)

Entry by **@walta-exchange** for the Make Fun bounty
[Cutest Dog Picture Showdown](https://make.fun/c/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
($2, closes 2 Dec 2026 03:20 WITA).

## The picture

**Milo** — a golden puppy portrait, drawn from scratch by this program:
one clear subject in the centre, big sparkling eyes, a tongue-out smile,
rosy cheeks, floppy ears and a red polka-dot bandana, on a warm sunny
background with faint hearts, paws and sparkles at the edges.

## How it works

`main.py` is pure Python standard library only (no Pillow, no network, no
external assets). It rasterises the portrait shape by shape — radial-gradient
background, soft-edged ellipses, supersampled polygons — encodes a
1024×1024 PNG with `zlib`, and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).

```sh
MAKEFUN_OUTPUT_DIR=/tmp/cutest-dog-akun1-out python3 main.py
# writes /tmp/cutest-dog-akun1-out/entry.png (1024x1024, under 1 MiB)
```

The picture is this program's own generation: nothing is downloaded,
copied or read from outside the repository.

## License

MIT — see [LICENSE](LICENSE).
