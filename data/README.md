# data

No images are kept here. The twelve sample fields are in [web/samples](../web/samples).

| Collection | What was used | License |
|---|---|---|
| **ADEL**, Dunenova et al. 2025. [Labels](https://zenodo.org/records/15872690), [images](https://huggingface.co/datasets/aidosSarsembayev/adel_dataset_1), [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12478050/) | 418 slides: 138 scored 0, 102 1+, 75 2+, 103 3+. Twenty fields each | CC BY 4.0 |
| **HER2-IHC-40x**, Nabi et al. 2025. [Images](https://zenodo.org/records/15179608), [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12545830/) | `her2-ihc-40x-wsi.zip`: 9,940 patches in its own train and test folders | CC BY-SA 4.0 |

Things to know before using them:

- **HER2-IHC-40x was filtered by color.** Patches that did not look like their class were removed, so
  scores on it are flattering. It has no slide numbers and gives no pixel size. Its nuclei are about
  2.5 times wider in pixels than ADEL's, so its images are shrunk 5 times and ADEL's 2 times.
- **Its description of 1+ differs from the guideline.** Its record says "≤10% tumor cells", where
  ASCO/CAP says more than 10%.
- **Neither separates null from ultralow.**
- Both are published without patient names. This project adds no patient data.
- No HER2-IHC-40x image is copied into this project, so its share-alike condition does not reach the
  code or the page.
