<div align="center">

# Where to Look for Planet X

**Where can Planet Nine and Planet Y still hide, and how should we search for them?**<br>
A Bayesian sky map, a search plan with a proven guarantee, a search of real NASA SPHEREx images, a new exact fast-stacking algorithm — and a blind recovery of the dwarf planet Haumea.

[![Live demo](https://img.shields.io/badge/demo-live-f5a623?style=for-the-badge)](https://jey4.github.io/JarsK-planet-x-spherex/)
[![Report](https://img.shields.io/badge/report-read-4c8eda?style=for-the-badge)](REPORT.md)
[![Research note](https://img.shields.io/badge/research%20note-PDF-8a63d2?style=for-the-badge)](paper/note.pdf)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](requirements.txt)
[![Tests](https://github.com/jey4/JarsK-planet-x-spherex/actions/workflows/tests.yml/badge.svg)](https://github.com/jey4/JarsK-planet-x-spherex/actions/workflows/tests.yml)
[![Data: NASA SPHEREx](https://img.shields.io/badge/data-NASA%20SPHEREx-0b3d91?style=for-the-badge)](https://irsa.ipac.caltech.edu/Missions/spherex.html)

<a href="https://jey4.github.io/JarsK-planet-x-spherex/"><img src="assets/demo.gif" alt="Interactive demo: distant orbits, the shrinking Bayesian sky map, and secular dynamics" width="100%"></a>

<sub>Interactive demo: 111 distant trans-Neptunian objects from NASA/JPL, a configurable Planet X and its detectability by SPHEREx. <a href="https://jey4.github.io/JarsK-planet-x-spherex/">Open it →</a></sub>

</div>

---

## The problem

Distant icy bodies beyond Neptune have orbits that appear to cluster. One explanation is an unseen planet a few times Earth's mass, hundreds of AU from the Sun: **Planet Nine**. A more recent proposal, **Planet Y**, puts a smaller body closer in. Several sky surveys have looked and found nothing. NASA's **SPHEREx**, launched in 2025, now images the whole sky in 102 infrared colours.

This project asks four questions:
1. **Where can the planet still be**, given every search so far?
2. **How much does SPHEREx add?**
3. **How should telescope time be spent**, and can we prove the plan is close to optimal?
4. **What does a search of real SPHEREx images actually reach?**

## Results at a glance

| Question | Answer |
|---|---|
| Does the pipeline find a real distant body blindly? | **Yes: Haumea at 11.0σ**, 0.4 px from its predicted position |
| Chance that Planet Nine (Brown 2023 model) escaped ZTF, DES, Pan-STARRS and SPHEREx | **19 %**, about 5:1 against the model as simulated |
| Effect of SPHEREx on the chance that Planet Y is still hiding | **17 % → 8.6 %**, halved |
| Greedy search plan vs. a proven upper bound on any plan | within **0.003 %** |
| Is the orbit clustering real, allowing for where surveys looked? | 59 bodies beyond 150 AU: matched by **0.8 %** of random skies; 30 beyond 250 AU: **16 %** |
| Real SPHEREx search depth (pilot field, 50 % completeness) | **V = 18.3** |
| False candidates after pipeline upgrade | **41 → 5** |
| Pilot candidates surviving follow-up in other SPHEREx passes | **0** |
| Survey candidates followed up | **34**: 22 testable, **0** confirmed |
| New tree stacking vs. brute force | **3.5×** faster (2.6–4.4×), identical maps; up to **4.9×** with the compiled kernel |
| Cost of a complete two-pass search of the 90 % region | **~5,700 CPU-hours** with tree stacking (was ~19,000) |

No planet was found. The outcome is a tested search pipeline, measured limits, and a costed plan for a complete search.

## Gallery

<table>
<tr>
<td width="50%"><img src="assets/demo_plan.jpg" alt="Bayesian search plan"><br><sub><b>Bayesian search plan.</b> The sky region where Planet Nine can still be shrinks survey by survey. Telescope time is allocated optimally.</sub></td>
<td width="50%"><img src="assets/demo_sky.jpg" alt="Sky probability map"><br><sub><b>Sky probability map.</b> Simulated planets already ruled out, still hidden, or within SPHEREx's reach, with the highest-yield fields.</sub></td>
</tr>
<tr>
<td width="50%"><img src="assets/demo_dyn.jpg" alt="Secular dynamics"><br><sub><b>Secular dynamics.</b> How Planet Nine would shepherd distant orbits, with the observed bodies overlaid.</sub></td>
<td width="50%"><img src="results/figures/fig_spherex_survey.png" alt="SPHEREx pipeline upgrade and survey"><br><sub><b>Real SPHEREx search.</b> Depth and false candidates for four pipeline versions, and completeness across survey windows.</sub></td>
</tr>
</table>

## How it works

```mermaid
flowchart LR
    A[Brown 2023<br>100k simulated<br>Planet Nines] --> B[Bayesian update<br>ZTF · DES · Pan-STARRS<br>· SPHEREx nulls]
    B --> C[Posterior<br>sky map]
    C --> D[Optimal search plan<br>Koopman + greedy<br>+ LP upper bound]
    C --> E[Target fields]
    E --> F[SPHEREx QR3<br>images from IRSA]
    F --> G[Static-sky model<br>+ PSF matched filter]
    G --> H[Shift-and-stack<br>over 22k trial orbits]
    H --> I[Thresholds from<br>scrambled data<br>+ injected planets]
    I --> J[Follow-up along<br>orbits in other passes]
```

**1. Bayesian posterior.**
- The prior is Brown's (2023) official reference population of 100,000 simulated Planet Nines. Each survey's null result removes the planets it would have seen.
- Information gained per survey is measured in bits (Kullback–Leibler divergence).
- Calibration was checked on held-out simulated planets.

**2. Search plan with a guarantee.**
- Koopman's search theory allocates telescope time across fields.
- A linear-programming relaxation bounds every possible plan from above, and the greedy plan comes within 0.003 % of that bound.
- When camera fields overlap, the objective is submodular, which guarantees at least 1 − 1/e of the optimum.

**3. Orbit clustering test.** A Bayes factor compares clustered and uniform orbit orientations, with each body restricted to where surveys could have seen it. It is calibrated on synthetic skies.

**4. SPHEREx moving-object search** ([`src/planetx/pipeline.py`](src/planetx/pipeline.py)).
- Images are resampled to a common grid.
- A per-pixel static-sky model in log-wavelength is fitted jointly across passes.
- A matched filter combines the instrument's effective PSF with a reflected-sunlight spectrum.
- Frames are shift-and-stacked along trial orbits at 80–260 AU, with exact Earth parallax, using exact tree stacking.
- Thresholds come from time-scrambled data, and completeness from synthetic planets injected through the whole pipeline.
- Every candidate is followed along its allowed orbits into other passes and compared with control tracks.

**5. Secular dynamics.** Gauss ring–ring averaging is validated against the analytic precession rate and Laplace–Lagrange theory.

## Proof on a real object: Haumea, found blind

To show that the search works on a real distant body, we pointed it at the dwarf planet **(136108) Haumea**. We took the 78 SPHEREx frames of its densest 8-day window in August 2026. The field was chosen to contain Haumea; the search itself was **blind**: every bound orbit at 35–65 au (54,942 trial orbits) over the whole field, with no use of Haumea's position or motion.

<p align="center"><img src="results/figures/fig_haumea_blind.png" width="90%" alt="Blind recovery of Haumea"></p>

The strongest signal in the field is **11.0σ**, against a 5.0σ maximum in a time-scrambled search, and it lies **0.4 pixels (2.5″)** from Haumea's position predicted from its orbit (NIMA v14, Lucky Star project). The test also exposed a bug: the frame-edge mask cut a 3-pixel ring around every interior bad pixel, discarding 80 % of the data in this field. The fix raises usable pixels from 20 % to 61 %; without it Haumea is not found.

## New: exact tree stacking

Brute-force shift-and-stack adds every frame once for every trial orbit: *trials × frames* image additions. Over a few days, though, many different orbits move the image by exactly the same rounded amounts, so their partial sums are identical.

[`TreeStacker`](src/planetx/tree_stack.py) uses this:
1. sort frames in time and cut them into short blocks;
2. inside each block, build every partial sum **once per distinct offset pattern** with a binary tree of half-blocks;
3. for each orbit, add one stored block sum per block instead of one image per frame.

The offsets are exactly those of the brute-force search, so the result is identical (here to within 4 × 10⁻⁶, floating-point summation order). The scheme follows the same idea as fast dedispersion in radio astronomy — the Fast Dispersion Measure Transform (Zackay & Ofek 2017) and Efficient Summation of Arbitrary Masks (Gupta et al. 2025) — here adapted to moving-object tracks with exact, non-linear Earth parallax and half-pixel sampling.

<p align="center"><img src="results/figures/fig_tree_and_followup.png" width="90%" alt="Tree stacking speed and candidate follow-up"></p>

On four real survey windows the search runs **2.6–4.4× faster** (median 3.5×); an optional compiled, parallel kernel (`pip install -e ".[fast]"`, Numba) adds 6–22 %, up to 4.9× on the pilot field. Memory traffic, not arithmetic, is now the limit., which cuts the estimated cost of a complete SPHEREx search for Planet Y from about 19,000 to about **5,700 CPU-hours**. Panel b shows the follow-up of all 34 survey candidates in their fields' other frames. One reached p = 0.03, about what chance gives among 22 tests, and none passes the threshold corrected for 34 candidates.

## Beyond astronomy

The core task is finding a faint, moving signal in noisy multi-band imagery, and proving what could and could not have been seen. The same tools apply elsewhere:

| Here | Elsewhere |
|---|---|
| Matched filter on spectral images | Detecting methane plumes in hyperspectral satellite data |
| Injection-recovery | Measuring the real detection limit of leak, wildfire or deforestation monitoring |
| Search plan with a guarantee | Sensor placement; scheduling inspections of energy infrastructure |
| Bayesian fusion of several surveys | Combining data sources with honest uncertainty, e.g. renewable-generation forecasts |

## Quick start

```bash
git clone https://github.com/jey4/JarsK-planet-x-spherex.git
cd JarsK-planet-x-spherex
pip install -e .

# 1. one-minute check on a synthetic field: brute force vs. tree stacking, and the injected mover
planetx demo

# 2. real data: download SPHEREx cutouts of the pilot field (August 2026 pass, ~130 images, ~0.5 GB) and search them
planetx download --ra 253.125 --dec -34.229 --mjd-min 61260 --mjd-max 61280 --out data/cutouts/pilot
planetx search --frames data/cutouts/pilot --ra 253.125 --dec -34.229 --out results/pilot
```

Run the tests with `pip install -e ".[test]" && pytest`. For the full analysis, open the notebooks in order (`pip install -e ".[notebooks]"`). They show their recorded outputs. File paths inside them point to the original cache folder, so set them to your download folder before re-running.

## Repository layout

```
├── src/planetx/
│   ├── pipeline.py               SPHEREx frames, static sky, matched filter, geometry, brute-force stacking
│   ├── tree_stack.py             exact tree stacking
│   ├── synthetic.py              synthetic field for demos and tests
│   └── cli.py                    `planetx demo | download | search`
├── tests/                        pytest suite, run on every push by GitHub Actions
├── scripts/download_cutouts.py   fetch SPHEREx QR3 cutouts of a field from NASA/IPAC IRSA
├── notebooks/
│   ├── 01_bayesian_posterior_and_search_plan.ipynb
│   ├── 02_clustering_guarantee_and_spherex_pilot.ipynb
│   └── 03_pipeline_upgrade_followup_survey.ipynb
├── results/
│   ├── tables/                   all result tables (CSV)
│   └── figures/                  all figures (PNG)
├── data/                         Planet Y population, sky maps, distant-TNO elements
├── docs/index.html               interactive demo (served by GitHub Pages)
├── docs/onepager.pdf             one-page summary
├── paper/note.pdf                research-note draft (RNAAS format)
└── REPORT.md                     full report; every number footnoted to the run that produced it
```

## Limitations

- **Coverage.** The ten-field survey covers a tiny part of the sky: 0.0042 % of the remaining Planet Y probability.
- **Weak candidate follow-up.** The 34 survey candidates were followed along their orbits, but the 0.25° cutouts hold only part of each predicted track: 12 candidates could not be tested at all, and the tested ones are covered on a median 6.5 % of their possible orbits. A decisive check needs larger cutouts.
- **Survey thresholds.** They rest on two scrambled searches per window, so the faintest depths are lower limits.
- **Speed benchmark.** Measured on four windows on one 2-core machine; the cost estimate assumes stacking dominates run time, as it did here.
- **Clustering test.** It uses a coarse selection mask, not each survey's full pointing history.
- **Secular model.** It is planar.
- **Review.** None of this has been peer reviewed.

## Data and references

- SPHEREx Quick Release 3 spectral images — NASA/IPAC Infrared Science Archive (IRSA).
- Brown, M. E. (2023). Planet Nine reference population v3.0. CaltechDATA. [doi:10.22002/8fjad-x7y61](https://doi.org/10.22002/8fjad-x7y61)
- Siraj, A., Chyba, C. F. & Tremaine, S. Planet Y. *MNRAS Letters*. [doi:10.1093/mnrasl/slaf091](https://doi.org/10.1093/mnrasl/slaf091)
- SPHEREx in-flight performance. [arXiv:2511.02985](https://arxiv.org/abs/2511.02985)
- Distant TNO orbits — NASA/JPL Small-Body Database.
- Zackay, B. & Ofek, E. O. (2017). An accurate and efficient algorithm for detection of radio bursts with an unknown dispersion measure. *ApJ* 835, 11.
- Lucky Star project, (136108) Haumea orbit NIMA v14 — https://lesia.obspm.fr/lucky-star/obj.php?p=1522
- Gupta, V., Bannister, K. W., Flynn, C. & James, C. (2025). Efficient Summation of Arbitrary Masks – ESAM. *PASA*.

## Citing

Use the **"Cite this repository"** button on the right, or see [`CITATION.cff`](CITATION.cff).

## Author

**Ivan Chupryna** · JarsK · Ukraine

Started as an entry to the NASA Space Apps Challenge 2026 (*Planet X and SPHEREx*).

## License

Code: [MIT](LICENSE). Figures, tables and report: CC BY 4.0. SPHEREx data are provided by NASA/IPAC IRSA under their own terms.

## Acknowledgements

Built with help from Claude (Anthropic).
