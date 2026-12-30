# Deploy the web demo on Vercel

The page is static: no build, no server code, no database, no keys. Deployed at https://digital-pathology-her2.vercel.app.

2. On Vercel choose **Add New > Project** and import the repository.
3. Set these before pressing Deploy:

   | Setting | Value |
   |---|---|
   | Framework Preset | Other |
   | Root Directory | `web` |
   | Build Command | leave empty |
   | Output Directory | leave empty |
   | Environment Variables | none |

4. Press **Deploy**.

## Check it

- [ ] Case 5 opens first and reads 1+, with an H-score of 23.
- [ ] Case 8 reads 3+.
- [ ] On case 10, moving "Share of cells needed" to 2% changes the call from 0+ to 2+.
- [ ] Pointing at a cell draws its 24 directions.
- [ ] Opening `samples/HER2_050.jpg` as your own image reads 3+, with 285 cells.
- [ ] The browser console shows no errors.

`web/vercel.json` allows only the site's own files. An outside font or analytics script stays blocked
until you change it.

## After changing the Python code or the settings

```bash
python scripts/build_web.py cells_adel.npz FOLDER_WITH_FIELDS
pytest
```

The tests fail if the page and the Python code stop agreeing.
