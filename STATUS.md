# Status

Last updated: 29 December 2026

## Done

- Scorer in Python and the same scorer in JavaScript. They agree on all 12 sample images.
- Settings chosen on 208 ADEL slides, tested on 210 others, compared with two rivals.
- Second collection (HER2-IHC-40x) scored, with its selection problem described.
- Stability of all four boundaries, and the effect of the noise floor.
- Web demo opened in a real Chromium engine at phone and desktop width, light and dark, with the same
  security policy that Vercel will apply. Sliders, cases and own images were tried.
- Lesson and sources.

## Not tested

- **Null against ultralow.** No public label separates them.
- **Tumor cells only.** The program counts every nucleus.
- **Whole slides.** Twenty fields of 1024 x 1024 pixels were read per slide.
- **Patients.** ADEL does not say whether two slides can come from one patient. If they can, the two
  halves are not fully separate.
- Agreement with several pathologists. There is one laboratory score per slide.
- Safari and Firefox. The deployed page was not tried in them.

## Tried and left out

On the calibration slides, dropping small or stretched nuclei, or keeping only the most stained
fields, changed cross-validated weighted kappa by 0.02 at most (0.80 to 0.83 for all versions). The
simplest version stayed.

## Good next steps

1. Separate tumor from normal cells with an open pretrained model. It is the largest source of error.
2. Find or make slides where several readers marked null and ultralow separately.
3. Read whole slides, not twenty fields.
