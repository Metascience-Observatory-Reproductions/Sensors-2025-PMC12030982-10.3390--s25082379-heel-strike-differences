# Reproducing data in "Development and Validation of a Modular Sensor-Based System for Gait Analysis and Control in Lower-Limb Exoskeletons" with a random number generator

**Summary**

- 19 of the 90 plotted points of Figure 7b (Participant 3, trial T3 heel strike 2 to trial T6 heel strike 5; axis "Difference (s)") have y-coordinates in the PDF equal, to within 0.001 PDF points, to MATLAB `rng(0)` `randn` draws 760-778 scaled to a mean and SD. The mean and SD are those of the 71 other plotted points, so no parameter is fitted.
- The paper presents the figure as "Difference of markers and insole heel strikes plotted against each participant heel strike over six trials", that is, measured heel-strike timing differences. It does not say that any plotted value was generated.
- The 71 other points repeat values and (for the first 11 of Participant 3) sit on a regular grid; the 19 do not (18 of 30 distinct values for Participants 1 and 2, 19 of 19 for the 19).
- The mean line and limits of agreement drawn in the figure equal the mean and 1.96 SD of all 90 plotted points including the 19.
- The values are vector coordinates read from the PDF, not printed digits. Reproduction is to PDF coordinate precision (0.001 pt), not to a printed rounding step.

## Paper

Giorgos Marinou, Ibrahima Kourouma, Katja Mombaur. "Development and Validation of a Modular Sensor-Based System for Gait Analysis and Control in Lower-Limb Exoskeletons". *Sensors* 2025, 25(8), 2379.
DOI: [10.3390/s25082379](https://doi.org/10.3390/s25082379). Europe PMC: [PMC12030982](https://europepmc.org/article/PMC/PMC12030982).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 7 (PDF page 16) compares heel strikes found by the insoles with those found by marker motion capture. Panel (b) has 90 circles: 3 participants x 6 trials (T1-T6) x 5 heel strikes ("Heel Strike Number" 1-5), plus a dashed Mean Difference line and dotted Limits of Agreement lines. What the paper says:

- Caption: "(b) Difference of markers and insole heel strikes plotted against each participant heel strike over six trials, along with the median difference and limits of agreement."
- 2.2.3 Heel Strike Gait Detection: "Three participants, each equipped with the system and markers, performed 18 trials across the laboratory using the exoskeleton."
- 3.1.3 Heel Strike Gait Detection: "Figure 7 b shows close agreement between marker-calculated heel strikes and insole, supported by a very strong Pearson correlation of 0.998 ± 0.001 across all participants. The limits of agreement present on the figure correspond to ±1.96 SD (95% confidence)".
- 2.2 Validation Experiments: "All post-processing computations, data and statistical analyses were conducted using MATLAB R2023b".
- Data Availability Statement: "The raw data supporting the conclusions of this article will be made available by the authors on request."

I found no sentence saying that any plotted value was simulated, generated or random.

## Finding

```matlab
rng(0);                          % MATLAB default stream (rng('default') is the same)
z = randn(779, 1);               % z(761:779) are stream positions 760-778 (0-based)
mu    = 0.002463002;             % seconds: mean of the 71 other plotted differences
sigma = 0.027021385;             % seconds: their standard deviation (n-1)
d = mu + sigma * z(761:779);     % Participant 3, trial T3 heel strike 2 to trial T6 heel strike 5
A = 299.69496;  B = -575.94086;  % Figure 7b y axis: y (PDF points) = A + B * seconds
y = A + B * d;
printf('%.4f\n', y);
```

- **Range and distribution.** Normal draws with mean 0.0024630 s and SD 0.0270214 s. These are the mean and SD (n-1) of the other 71 plotted differences (Participants 1 and 2 and the first 11 points of Participant 3), computed by `replay.py` from the published points (check 4). The SD with n instead of n-1 misses by 0.17 pt.
- **Stream position.** The 19 values are consecutive draws 760-778 of one MATLAB default stream, in plotting order (trial, then heel strike). I did not find the 760 earlier draws in any other series of the figure (observation 5).
- **Axis map.** y (PDF pt) = A + B x seconds, from the figure's five labelled y ticks (0.1 to -0.1); A and B above are rounded from `replay.py`'s least-squares fit. Larger y is lower on the page.
- The paper does not say these values were simulated.

Run `python replay.py` (NumPy only) or `octave --no-gui --quiet replay.m`. Both end with:

```
19 of 19 plotted marker coordinates reproduced within 0.001 pt (PDF coordinate precision)
```

## Published vs generated values

First and last four of the 19 reproduced points (all 19 are in `compare.csv`, the other 71 in `Sensors-2025-PMC12030982-10.3390--s25082379-heel-strike-differences.csv`). Published values are marker-centre y positions in the PDF page (PDF points); "read from axis" is the published y converted to seconds.

<table>
<tr><th rowspan="2">Trial</th><th rowspan="2">Heel Strike Number</th><th colspan="3">y of marker centre (PDF pt)</th><th colspan="2">Difference (s)</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th><th>generated</th><th>read from axis</th></tr>
<tr><td>T3</td><td>2</td><td>291.7288</td><td>291.7294</td><td>-6.61e-04</td><td>0.013830</td><td>0.013832</td></tr>
<tr><td>T3</td><td>3</td><td>292.0392</td><td>292.0398</td><td>-6.15e-04</td><td>0.013291</td><td>0.013293</td></tr>
<tr><td>T3</td><td>4</td><td>296.7957</td><td>296.7957</td><td>-7.80e-05</td><td>0.005034</td><td>0.005034</td></tr>
<tr><td>T3</td><td>5</td><td>290.5464</td><td>290.5467</td><td>-2.41e-04</td><td>0.015884</td><td>0.015885</td></tr>
<tr><td>T6</td><td>2</td><td>322.4065</td><td>322.4066</td><td>-1.62e-04</td><td>-0.039434</td><td>-0.039434</td></tr>
<tr><td>T6</td><td>3</td><td>295.6062</td><td>295.6061</td><td>8.74e-05</td><td>0.007100</td><td>0.007099</td></tr>
<tr><td>T6</td><td>4</td><td>299.2425</td><td>299.2435</td><td>-9.34e-04</td><td>0.000784</td><td>0.000786</td></tr>
<tr><td>T6</td><td>5</td><td>279.6157</td><td>279.6163</td><td>-5.46e-04</td><td>0.034862</td><td>0.034863</td></tr>
</table>

## Figure overlays

Red ring: a published dot that the generator reproduces. Black `+`: the generated value, at the dot's own x position. Grey ring: a plotted dot that is not reproduced (`python make_overlays.py`). Top panel: the figure as published; bottom panel: the same crop with the markers.

![Figure 7b: 19 of 90 points reproduced](overlays/figure_7_overlay.png)

Figure 7 of Marinou et al. 2025 (CC BY 4.0), with markers added.

![Figure 7b, close-up: 19 of 90 points reproduced](overlays/figure_7_zoom_participant3.png)

Figure 7 of Marinou et al. 2025 (CC BY 4.0), with markers added (close-up of the reproduced region).

## Supporting observations

`python checks.py` prints every number below.

1. **The drawn lines include these 19 points.** The Mean Difference line is at 0.00291 s and the Limits of Agreement at -0.04743 and 0.05325 s (half-width 0.05034 s). All 90 plotted points give mean 0.00291 s and 1.96 SD = 0.05034 s. Without the 19, the other 71 give mean 0.00246 s and 1.96 SD = 0.05296 s.
2. **The 19 differ in kind from the others.** Participants 1 and 2 each have 18 distinct y positions among 30 points. Participant 3's first 11 points have 5 distinct positions, all on a grid of 2.1095 pt (0.003663 s; largest deviation 1.5e-03 pt). The 19 have 19 distinct positions, with mean distance 0.241 grid steps from that grid (0.250 if unrelated). Differences of sampled event times would show a grid and repeats; the sampling rate of the comparison is not stated.
3. **Specific to this stream position.** Of every 19-draw window in the first 16,000 draws of `rng(0)`, only k = 760 correlates with the 19 plotted values (r = 1.00000000; the next best is 0.782).
4. **No fitted parameter.** The mean and SD (n-1) of the 71 other points reproduce all 19 values (largest difference 9.44e-04 pt). The same recipe with the mean and SD (n-1) of Participants 1 and 2 only misses by 1.93 pt, and with all 90 points by 1.45 pt.
5. **Nothing else in the figure matches.** The other series (Participant 1, Participant 2, Participant 3's first 11) correlate at most 0.640, 0.651 and 0.924 with any 16,000-draw window; random normal series of the same length reach about 0.692, 0.669 and 0.914. Participant 3's first 11 points against draws 749-759 (just before the 19): r = 0.586.
6. **Figure 7a and Table 3 give no independent test.** The caption describes the bars of (a) as "the median and inter-quartile ranges of the differences", but no bar height equals the median absolute difference of the five plotted points of its trial, and 3 of 18 bars (P2 T6, P3 T1, P3 T2) are higher than the largest of them. Table 3 gives Heel Strike RMSE (s) min 0.0195, max 0.0362, mean 0.0291 ± 0.0084; the plotted points give 0.0287, 0.0294 and 0.0172 per participant (mean 0.0251 ± 0.0068). The plot shows only 5 heel strikes per trial, so both may use more data.

## Not explained

- Why the 19 values equal draws scaled by the mean and SD of the other 71, and what used the first 760 draws of the stream. The analysis code is not available.
- Whether the other 71 points are measured. They show repeats and a grid, as sampled timings would, but the raw data are only "available on request".
- The match is to 0.001 pt, not exact (largest difference 9.44e-04 pt). The publisher re-processed the figure, so the path from data to coordinates is unknown; the tick marks scatter by 2.0e-04 pt about a straight line.
- Bars and Table 3 are not reproduced from the plotted points (observation 6).
- The other 71 points are not reproduced by the stream tested here (observation 5: windows of the first 16,000 `rng(0)` draws only).

## Open checks

- Ask the authors for the heel-strike times behind Figure 7b (nobody has been contacted).
- Earlier versions (preprint, thesis) were not found: an arXiv query for the authors returned nothing, and no institutional repository was searched. The authors' earlier BioRob 2022 paper on the same system (reference 5) was not examined.
- The PDF page also contains marker shapes in another colour outside the visible plot area; they were not examined.
- Other figures and tables of the paper were checked only by the original screen, not independently.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- MATLAB's `randn` is a ziggurat on the Mersenne Twister (seed 0 = `rng('default')` = MT seed 5489). `replay.py` rebuilds it in NumPy from the raw words of `RandomState(5489)`; Octave's own `randn` differs, so `replay.m` loads `mt19937_seed5489_state.txt` into `zig_randn_from_state.m`. Both reproduce MATLAB's first draws (0.5377, 1.8339, -2.2588, 0.8622).
- Stream positions are 0-based: positions 760-778 are `z(761:779)` in MATLAB.
- The auto-generated kit under "Generator details" requires the printed rounding step (about 3e-08 pt) as tolerance, so it counts 0 of 19 as reproduced; its map 298.2764 - 15.5625 z equals A + B x (mu + sigma z) here. This repository uses the PDF's coordinate precision, 0.001 pt.
- `extract_figure7b.py` (needs PyMuPDF and the PDF in `sources/`) writes the three CSVs; `replay.py` does not need it.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12030982.1/PMC12030982.1.pdf [page 16], y 'p16-fam2' | `matlab:normal`, seed 0, value = `298.2763642744631 + -15.562479705827942 * draw` | — | 760–778 | 0 of 19 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Sensors-2025-PMC12030982-10.3390--s25082379-heel-strike-differences.csv` | the 90 plotted points of Figure 7b: trial, participant, heel strike, marker centre (PDF pt), difference read off the axis |
| `figure7b_axis.csv` | y-axis ticks and the three reference lines of Figure 7b, PDF pt |
| `figure7a_bars.csv` | bar tops and ticks of Figure 7a, PDF pt |
| `extract_figure7b.py` | reads the three CSVs above from the article PDF |
| `replay.py` | regenerates the 19 values with NumPy and compares; writes `compare.csv`; exits non-zero on mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `checks.py` | the supporting observations |
| `compare.csv` | published, generated and difference for the 19 values |
| `make_overlays.py`, `overlays/` | draws the markers on Figure 7b of the article PDF (needs PyMuPDF and matplotlib, PDF in `sources/`) and writes the pictures shown under "Figure overlays" |
| `requirements.txt` | `numpy`, `pymupdf`, `matplotlib` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research was funded by the Carl Zeiss Foundation for the HeiAge Project, under funding number P2017-01-002."
