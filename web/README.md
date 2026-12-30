# web

A static page. Run it with a small server, because browsers block modules opened as files:

```bash
python -m http.server
```

| File | Job |
|---|---|
| `index.html`, `style.css` | The page |
| `app.mjs` | Cases, sliders, drawing |
| `her2.mjs` | The scorer, a twin of `src/her2score` |
| `vercel.json` | Security headers |
| [data](data) | Settings and cell measurements, written by `scripts/build_web.py` |
| [samples](samples) | Twelve fields and their thumbnails |

Images that a visitor opens are read in the browser and are not sent anywhere.
