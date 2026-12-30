# her2score

| File | Job |
|---|---|
| `stain.py` | Color image to blue map and brown map, in optical density |
| `cells.py` | Find nuclei, read the membrane in 24 directions |
| `rules.py` | From 24 numbers per cell to a category and an H-score |
| `pipeline.py` | The three steps above in one call |
| `params.json` | The five tuned numbers and the two fixed ones |

```python
from her2score.pipeline import read_image, score_images
score_images([read_image("field1.jpg"), read_image("field2.jpg")])
```

Images must show about 0.25 micrometers per pixel, a usual 40x scan. For other scales pass `factor` to
`read_cells`, so that the working image has about 0.5 micrometers per pixel.
