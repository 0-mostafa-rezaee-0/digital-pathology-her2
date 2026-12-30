# Lesson: how brown membranes become a HER2 score

This lesson stands alone. You need no biology, no code and no pictures. Every term is explained
when it first appears. Numbers in brackets, like [3], point to [sources.md](sources.md). Results
without a bracket come from this project.

## 1. The problem

A breast tumor is removed or sampled, and a thin slice goes on a glass slide. The doctor needs to
know one thing about the surface of its cells: how much HER2 do they carry?

**HER2** is a protein that sits in the **membrane**, the outer skin of a cell. It passes on growth
signals. Some tumors carry a great deal of it. Many carry a little. Some carry none that can be seen.

HER2 is invisible, so the laboratory makes it visible with **immunohistochemistry**, or **IHC**. An
antibody, a molecule that grips one target only, finds HER2. A chemical step then leaves a brown dye
wherever the antibody stuck. The brown dye is called **DAB**. A blue dye, **hematoxylin**, colors
the cell nuclei so that the cells can be seen at all. So a cell with much HER2 looks like a blue dot
inside a dark brown ring. Pathologists call the pattern of many such rings "chicken wire".

A **pathologist** is a doctor who reads such slides. The pathologist gives the slide a score: 0, 1+,
2+ or 3+. For more than twenty years the main question was "is it 3+?", because drugs that block HER2
work when there is a lot of it. Everything below that was called HER2-negative, and the difference
between 0 and 1+ changed nothing for the patient.

## 2. Why the faint end suddenly mattered

The drug **trastuzumab deruxtecan**, brand name Enhertu, changed that. It is an **antibody-drug
conjugate**: an antibody that carries chemotherapy to cells that have HER2 on them. It uses HER2 as
an address, so a little HER2 can be enough.

- **2022, DESTINY-Breast04.** This trial enrolled 557 patients whose tumors were 1+, or 2+ without
  extra copies of the HER2 gene. In hormone receptor-positive disease, the median time before the
  cancer grew was 10.1 months on the drug and 5.4 on chemotherapy [6]. The group got a name:
  **HER2-low**. About half of all breast cancers fall into it [5, 6].
- **January 2025, DESTINY-Breast06.** The US Food and Drug Administration (FDA) extended the approval
  to **HER2-ultralow**, which the drug's label defines as "IHC 0 with membrane staining" [3, 4]. In the
  small ultralow group, 153 patients, the medians were 15.1 and 8.3 months. That analysis was
  exploratory. The hazard ratio was 0.76, with an interval from 0.49 to 1.17, so by itself it does
  not prove a benefit [3]. A hazard ratio below 1 favors the drug, and an interval that includes 1
  leaves room for no difference.

So a tumor with no visible stain and a tumor with a trace of stain, which used to share the score 0,
now lead to different options. A pale brown smudge became a treatment question.

## 3. The rules

These are the criteria of the American Society of Clinical Oncology and the College of American
Pathologists (ASCO/CAP), as printed in the College's reporting template of September 2026 [1]. Only
tumor cells count, and only the invasive part of the tumor.

| Score | What is seen | Everyday name |
|---|---|---|
| 0 | No membrane stain | HER2-null |
| 0+ | Faint, incomplete stain in 10% of tumor cells or fewer | HER2-ultralow |
| 1+ | Faint, incomplete stain in more than 10% | HER2-low |
| 2+ | Weak to moderate but complete stain in more than 10%. Or intense, complete stain in 10% or fewer | Equivocal |
| 3+ | Intense, complete stain in more than 10% | HER2-positive |

Strong but incomplete stain also belongs in 2+ [1].

2+ means "ask another test". **ISH**, in situ hybridization, counts copies of the HER2 gene. Extra
copies make the tumor HER2-positive. Without them, a 2+ tumor is HER2-low.

Notice that the score rests on two separate things about each cell:

1. **Completeness.** What share of the outline is brown?
2. **Intensity.** How dark is the brown?

Then comes a third thing about the whole tumor: does the pattern cover more than 10% of the cells?

The guideline uses words such as "faint", "intense" and "complete". It gives no numbers for them. A
person can work with words. Software cannot, and that is where the interesting trouble begins.

## 4. People disagree, most of all at the faint end

In one study, 18 pathologists read 170 biopsies. For the choice between 0 and 1+, only 24 of 92 cases
(26%) reached 90% agreement. For the choice between 2+ and 3+, 26 of 45 did (58%) [7]. In the
DESTINY-Breast06 trial, more than 60% of the tumors that a local laboratory had read as 0 turned out
to be low or ultralow when a central laboratory tested them again [9].

Training helps. Three pathologists trained in HER2-low scoring agreed on the 0 against 1+ question in
91 to 94% of cases [8]. Computers are not immune: ten artificial intelligence models, run on 1,124
slides, agreed with each other 65% of the time overall and 88% of the time on 3+ [10].

If you have worked with perceptual rating scales in another field, this will feel familiar. Listeners
who rate how rough a voice sounds agree about the extremes and argue about "slightly". HER2 has the
same problem, with a drug on one side of "slightly".

## 5. The idea: walk outward from every nucleus

The program in this project imitates the two questions. It has five steps.

**Step 1. Separate the dyes.** Each pixel is a mix of brown and blue. The program first turns
brightness into **optical density**, or OD, which measures how much light the dye absorbs. OD is
logarithmic, like the decibel scale in sound. OD 0 is clear glass. OD 1 lets one tenth of the light
through. OD 2 lets one hundredth through. In OD the dyes simply add up, so the mix can be split into a
blue map and a brown map. The method is called color deconvolution and dates from 2001 [11].

**Step 2. Find the cells.** Nuclei are blue blobs about 7 micrometers wide. A filter tuned to that
size gives a peak at the middle of each one.

**Step 3. Read the membrane.** From the middle of a nucleus the program looks outward in 24
directions, like the spokes of a wheel, one every 15 degrees. Along each spoke it notes the brownest
point between the nucleus and the halfway line to the next cell. Each cell becomes 24 numbers.

**Step 4. Judge the cell.** A direction counts as stained from OD 0.118. Completeness is the share of
the 24 directions that are stained. Intensity is the average OD of the stained ones.

**Step 5. Judge the case.** Put every cell into one of four groups, turn the counts into percentages,
and read the table in section 3 from the bottom up.

Five numbers replace the guideline's words. They were chosen on 208 slides, by trying 1,600
combinations and taking the middle of the best 16:

| Question | Number |
|---|---|
| When is stain visible? | from OD 0.118 |
| When is it moderate and not weak? | from OD 0.338 |
| When is it intense? | from OD 0.713 |
| When is a membrane complete? | from 74.2% of the outline, so 18 of 24 directions |
| When does a cell count as stained at all? | from 15.4% of the outline, so 4 of 24 directions |

Two more numbers were not tuned. The 10% comes from the guideline. And stain in 1% of cells or fewer
is treated as noise. Keep that 1% in mind. It returns in section 9.

## 6. Two cells and one tumor, by hand

**A cell from a 1+ case.** Eight of its 24 directions are stained, at an average of OD 0.16.

- Completeness: 8 / 24 = 33%. That is below 74%, so the ring is incomplete.
- Intensity: 0.16. That is below 0.338, so the stain is weak.
- Verdict: weak and incomplete, the kind of cell that builds a 1+.

**A cell from a 3+ case.** All 24 directions are stained, at an average of OD 1.07.

- Completeness: 100%. Intensity: above 0.713.
- Verdict: intense and complete, the kind of cell that builds a 3+.

**A small invented tumor of 100 cells.**

| Kind of cell | Cells |
|---|---|
| No stain | 40 |
| Weak, incomplete | 30 |
| Moderate, complete | 20 |
| Intense, complete | 10 |

Start at the top score and work down.

- 3+ needs *more than* 10% intense and complete cells. There are exactly 10%. Not 3+.
- 2+ needs more than 10% of cells that are at least "moderate and complete". There are 20 + 10 = 30%.
  So the tumor is **2+**, and it goes to the gene test.

Now let one more cell turn intense and complete, taken from the unstained group. That makes 11%, and
the tumor is **3+**. One cell in a hundred moved it from "ask another test" to "HER2-positive". Every
rule with a cut-off behaves like this. The question is how often real cases sit that close.

**The H-score of the same tumor.** The **H-score** is another common summary, from 0 to 300. Give each
percent of cells 1 point for weak, 2 for moderate and 3 for intense stain:

1 x 30 + 2 x 20 + 3 x 10 = 100

The H-score uses the full range and has no cut-off to fall over. But look at what it leaves out: it
never asks whether the ring is complete.

Two real test slides show the cost. Their H-scores are 87.0 and 87.5. In the first, 12.5%
of the cells have intense, complete rings, so it is 3+. In the second, no cell has one, and it is 2+.
The laboratory gave them the same two scores, 3+ and 2+. The H-score calls them twins. The category
does not. This is why HER2 is reported as a category, and why this project shows both.

## 7. The data, and a trap inside one of them

Two open collections of real breast cancer slides were used.

- **ADEL**, from Kazakhstan: 418 slides, each with the laboratory's score [12]. This is the main test.
  It was split at random into 208 slides for choosing the five numbers and 210 for testing. From each
  slide the program read 20 small fields, chosen for having many nuclei and without looking at the
  score. That gave about 2.5 million cells.
- **HER2-IHC-40x**, from Malaysia: 9,940 small image patches [13].

The second collection has a trap. Its makers compared the colors of every patch with typical patches
of its class, and removed the ones that did not match [14]. That cleans the data, and it also takes
out the difficult patches. A program tested on what is left looks better than it is. It is like
testing a hearing aid only on the sentences that everyone had already understood.

The numbers fit that worry. Agreement was 0.95 on the filtered patches and 0.88 on the unfiltered
slides, on a scale explained in the next section. Other differences between the two collections may
play a part. If a paper reports a wonderful result, ask first how the test images were chosen.

## 8. How well does it work?

On the 210 test slides, with every setting frozen:

- The program gave the laboratory's score **79%** of the time.
- It was right or one step off **97%** of the time.
- **Weighted kappa** was **0.88**, with a 95% interval from 0.83 to 0.92. Kappa measures agreement
  beyond luck: 0 is what chance would give and 1 is perfect. "Weighted" means that calling a 3+ a 0
  costs far more than calling it a 2+.

Is the wheel of 24 spokes worth the trouble? A much simpler rival used one number per slide, the
average amount of brown, with three cut-offs. It reached a kappa of 0.85 and the same score 72% of the
time. The membrane program is better by 0.03, with an interval from 0.005 to 0.054. That is a real
but small gain, and most of it came at the line between 2+ and 3+, where completeness matters.
A standard machine learning method with 27 numbers per slide reached 0.84. An honest summary: plain
color carries most of the answer.

**What goes wrong.** Three slides tell most of the story.

- *Islands.* One slide that the laboratory called 3+ was called 0+ by the program. It shows two small
  islands of dark brown tumor cells in a sea of pale normal cells. A pathologist counts tumor cells
  only. The program counts everybody, so the islands never reach 10%. This is its largest weakness.
- *Stain in the wrong place.* In another 3+ slide the brown sits in granules inside the cells as well
  as on the edge. The program called it 2+.
- *Damaged tissue.* A slide that the laboratory called 0 was called 2+. Its torn edges had held on to
  dye.

## 9. Which boundary is the shakiest?

A score is useful only if it stays the same when nothing about the tumor has changed. So the program
was disturbed in ways that say nothing new about the patient, and the crossings were counted. There
are four boundaries: null to ultralow, ultralow to 1+, 1+ to 2+, and 2+ to 3+.

Crossings per 100 test cases:

| Disturbance | 0 / 0+ | 0+ / 1+ | 1+ / 2+ | 2+ / 3+ |
|---|---|---|---|---|
| Stain 10% lighter or darker | 2.6 | 1.9 | 1.0 | 1.0 |
| Stain 20% lighter or darker | 6.7 | 3.8 | 2.9 | 3.1 |
| Another equally good set of five numbers | 5.7 | 4.0 | 1.7 | 1.6 |
| Only 5 of the 20 fields | 3.8 | 2.9 | 2.8 | 1.8 |

The two boundaries around ultralow move the most, in every row. The line between null and ultralow is
the worst in these four. The numbers are modest and 210 slides are not many. In the last row the gap
between the faint end and the upper end could still be chance.

Then came the clearest finding of the project. Strictly, "ultralow" means any membrane stain at all,
even in one cell. No camera and no program is that clean. Dust, a fold, or a brown speck next to a
nucleus will always light up a few cells in thousands. So the program must ignore a small share of
stained cells as noise. How small? The guideline gives no number, and the answer decides everything:

| Ignore stain in up to | Null | Ultralow |
|---|---|---|
| 0% of cells | 1 | 66 |
| 0.5% | 32 | 43 |
| 1% | 42 | 33 |
| 2% | 56 | 19 |
| 5% | 71 | 6 |

These are the same slides and the same cells. Only the definition of silence changed. In sound terms,
this is the **noise floor**: you cannot say that a room is silent, only that it is quieter than your
microphone can hear.

Worse, nobody can look up the right row. Neither public collection says which of its zeros had a
trace of stain. The program's split between null and ultralow is therefore **unvalidated**, and this
project says so wherever it shows it.

## 10. Does a setting travel?

The five numbers were chosen on slides from Kazakhstan. When the same choice was made on Malaysian
images instead, two of the numbers changed a lot. "Moderate" moved from OD 0.34 to 0.52. "Visible"
moved from 0.12 to 0.16. Used on the Kazakh test slides, the Malaysian settings gave the right score
73% of the time, not 79%. Most of the damage was at the faint end: 23 of 51 slides scored 1+ fell to
0 or 0+, against 9 with local settings.

The likely reasons are ordinary ones. Laboratories differ in stain and in scanner. Software that reads
faint stain therefore needs checking in each laboratory before use. That check is called **analytical
validation**.

## 11. What this project does not show

- It is a research demo. It is not a diagnosis and must not guide treatment.
- The reference is one laboratory score per slide, which has its own errors. "79%" is agreement, not
  truth.
- It does not separate tumor cells from normal cells.
- It read 20 fields per slide, not the whole slide.
- It cannot say whether its null and ultralow calls are right.
- Nothing here links a score to how a patient did on a drug.

## 12. Check yourself

**1. A tumor has faint, incomplete stain in 8% of its cells and nothing else. What is its score, and
what is that group called?**
0+ on the current template, because 8% is not more than 10%. It is HER2-ultralow.

**2. A tumor has 9% intense, complete cells, and the rest are blank. Why is it not 3+?**
3+ needs more than 10%. Intense and complete stain in 10% or fewer is 2+, so the gene test decides.

**3. Two slides have the same H-score. Can they have different HER2 scores?**
Yes. The H-score ignores completeness. Many weak, broken rings can add up to the same H-score as a few
dark, closed ones.

**4. Program A reports a kappa of 0.95 and program B 0.88. Is A better?**
You cannot tell. Ask what images each was tested on, how they were chosen, and whether the same slides
were used for tuning and testing. Here the same method earned both numbers on two different data sets.

**5. Why is null against ultralow harder for software than 2+ against 3+?**
The stain is close to the background, and the definition says "any stain at all". Software has to
choose a noise floor, the guideline does not give one, and the choice moves many cases.

## 14. Words to keep

- **HER2:** a growth-signal protein in the cell membrane.
- **IHC (immunohistochemistry):** staining that makes one protein visible.
- **DAB:** the brown dye. **Hematoxylin:** the blue one.
- **Optical density (OD):** how much light a dye absorbs, on a logarithmic scale.
- **Completeness:** the share of the cell outline that is stained.
- **H-score:** 1 x % weak + 2 x % moderate + 3 x % intense, from 0 to 300.
- **ISH:** the gene test that settles a 2+.
- **HER2-low:** 1+, or 2+ with a negative ISH. **HER2-ultralow:** 0 with some membrane stain.
  **HER2-null:** 0 with none.
- **Weighted kappa:** agreement beyond chance, where big misses cost more.
- **Noise floor:** the level below which a signal cannot be told from nothing.
- **Analytical validation:** showing that a test measures the same thing every time.
