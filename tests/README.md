# tests

```bash
pytest
```

- `test_rules.py`: each category against the wording of the CAP template, and the lesson's worked example.
- `test_web_parity.py`: the page and the Python code find the same cells and give the same score on all
  12 sample images. Needs Node.js. `run_web.mjs` is its helper.
- `test_research.py`: the fast scorer equals the plain one, and the stored results match each other.
