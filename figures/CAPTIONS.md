# Figures: captions and sources

Moki & Julio (AI-assisted) · version 1.0

## In plain words

One picture, drawn by `figures/make_figures.py` from files in this repository. This page says what it shows and where
every plotted or printed number comes from. No number is typed into the plot by hand.

## Figure: `window_widths.svg`

- **Point:** at every point where we compared, our certified window is narrower than the published proven range we
  compared with; the narrowest window is 8.1e-13 bits per use.
- **Caption (README):** For each of the fifteen points, the width of our certified window (blue circles: certified
  ceiling minus certified floor) and, at the ten points where we evaluated a published formula, the width of the
  published proven range we compared with (orange squares), on a log scale. The narrowest window, 8.1e-13 bits per
  use, is the no-two-ones erasure channel at ε = 0.1. The widths compare ranges; they say nothing about where the
  capacity lies inside them. At dicode ε = 0.1 the published floor is higher than ours (see the results table), and at
  dicode ε = 0.5 a tighter published ceiling, after two apparent misprints are corrected, narrows the published range
  from 0.0049 to 0.0025.
- **Alt text:** Dot plot on a log scale: for each of fifteen channel settings, the width of our certified window (blue
  circles, from 8.1e-13 to 1.2e-4 bits per use) and, at ten settings, the width of the published proven range (orange
  squares, from 3.7e-4 to 0.038).
- **Sources:**
  - Floors: the line `CERTIFIED LOWER ENDPOINT` of `transcripts/run_atlas2/lb_<channel>_<parameter>.log` (twelve
    points) and of `transcripts/run_atlas1/lb_dec.log` (dicode ε = 1/2), `lb_rllbsc05.log` (flip p = 1/20) and
    `lb_rllbsc11.log` (flip p = 11/100).
  - Ceilings: the line `CERTIFIED: C <=` of `transcripts/run_atlas6/ver_<channel>_<parameter>_k<order>.log` (dicode:
    order 10, except ε = 1/10, order 11; the no-two-ones channels: order 12).
  - Published ranges: `bars/BAR-ATLAS2.md`, item P2 (erasure ε = 1/10 and 9/10; flip p = 1/100, 1/5 and 3/10; dicode
    ε = 9/10); `bars/RESULT-ATLAS1.md`, item P1 (dicode ε = 1/2, erasure ε = 1/2, flip p = 1/20);
    `notes/PRIOR-ART-ATLAS.md`, line "Grid (computed) eps" (dicode ε = 0.1). Each width is the published ceiling
    minus the published floor.
  - Label 8.1e-13: the smallest of our widths, rounded up to two significant digits by the script.
  - Caption numbers: 8.1e-13, 1.2e-4, 3.7e-4 and 0.038 are the script's printed widths (rounded up to two significant
    digits); 0.0049 and 0.0025 are the two widths stated in `notes/PRIOR-ART-ATLAS.md` ("Published proven window
    p = 0.5").
