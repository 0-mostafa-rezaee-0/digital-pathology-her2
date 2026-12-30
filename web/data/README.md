# web/data

Written by `scripts/build_web.py`. Do not edit by hand.

- `params.json`: the settings and the "how far to trust it" lines.
- `cases.json`: the twelve cases, with the laboratory score and the program's call.
- `HER2_*.json`: per case, 2,000 random cells and the cells of the shown field. Each cell is 24 bytes, one
  per direction, in hundredths of optical density, base64-encoded.
