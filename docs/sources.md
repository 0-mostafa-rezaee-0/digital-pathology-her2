# Sources

Opened on 29 and 30 December 2026 unless a line says otherwise. One line on what each supports.

**Rules and approvals**

1. [CAP breast biomarker template v1.6.2.0, September 2026](https://www.cap.org/wp-content/uploads/2026/09/Breast.Bmk_1.6.2.0.REL_CAPCP.pdf?download=true).
   The criteria for 0, 0+, 1+, 2+ and 3+, the "less common" 2+ pattern, and null, ultralow and low.
   It cites the ASCO/CAP guideline of Wolff et al., Arch Pathol Lab Med 2023;147(9):993-1000.
2. [CAP teaching slides on the 2023 guideline update](https://documents.cap.org/documents/her2_breast-update_teaching_presentation_2023.pdf).
   Why the panel kept the old wording, and its advice for 0 against 1+: look at 40x, get a second
   reader near the line, use controls that include 1+.
3. [FDA, approval of 27 January 2025](https://www.fda.gov/drugs/resources-information-approved-drugs/fda-approves-fam-trastuzumab-deruxtecan-nxki-unresectable-or-metastatic-hr-positive-her2-low-or-her2).
   Definitions of low and ultralow, the DESTINY-Breast06 numbers, and the approved test (PATHWAY 4B5).
4. [Enhertu label, revised May 2026](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/761139s041s043lbl.pdf).
   "HER2-low (IHC 1+ or IHC 2+/ISH-) or HER2-ultralow (IHC 0 with membrane staining)".

**Why it is hard**

5. [Ivanova et al., Virchows Archiv 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10791807).
   Score definitions in one place. About half of breast cancers are HER2-low.
6. [The ASCO Post on DESTINY-Breast04, 2022](https://ascopost.com/articles/2022/06-june/destiny-breast04-trial-t-dxd-significantly-improves-survival-in-patients-with-her2-low-metastatic-breast-cancer/).
   557 patients. Median 10.1 against 5.4 months in hormone receptor-positive disease.
7. [The ASCO Post on Fernandez et al., JAMA Oncology 2022](https://ascopost.com/articles/2022/02-february/concordance-for-low-her2-protein-expression-in-breast-cancer-tissue-using-standard-immunohistochemistry-assays/).
   18 pathologists, 170 biopsies: 26% of cases reached 90% agreement for 0 against 1+, 58% for 2+
   against 3+. This is a report on the paper, not the paper.
8. [Wróbel et al., Diagnostic Pathology 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11969812/).
   Three trained pathologists: 91 to 94% agreement for 0 against the rest.
9. [CAP TODAY, May 2025](https://www.captodayonline.com/taking-on-low-ultralow-her2-breast-cancer/).
   In DESTINY-Breast06, over 60% of locally read zeros were low or ultralow on central testing.
10. [Friends of Cancer Research on ten AI models](https://friendsofcancerresearch.org/news/precision-medicine-online-ai-tools-stumped-by-her2-low-breast-cancer-just-like-pathologists-study-finds/).
    1,124 slides, 65% agreement overall, 88% for 3+. A news summary. The paper itself did not open.

**Method**

11. [Ruifrok and Johnston 2001](https://www.scilit.net/publications/590928017f9d8c025daf8582e095d5db).
    Color deconvolution. Only the record was read, not the full text.
12. [ADEL dataset, Zenodo](https://zenodo.org/records/15872690), CC BY 4.0, and its
    [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12478050/). 418 slides, scores from pathology
    reports checked by a pathologist, 4B5 antibody, KFB scanner.
13. [HER2-IHC-40x dataset, Zenodo](https://zenodo.org/records/15179608), CC BY-SA 4.0. 9,940 patches
    in the slide-based split.
14. [HER2-IHC-40x paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12545830/). Describes the color
    filter that dropped patches unlike their class.
15. [Membrane connectivity study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7032021/). A commercial
    program that scores how connected the membranes are: 87.3% agreement on 612 cases. Background, not
    used in the lesson.
