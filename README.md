# Where to Look for Planet X

**A Bayesian map of where Planet Nine and Planet Y can still hide, an optimal search plan with a proven guarantee, and a first search of real NASA SPHEREx images.**

[**Live interactive demo →**](https://claude.ai/code/artifact/93e3022c-3bea-4d83-840b-17e6411539e3) · [Full report](REPORT.md) · [Notebooks](notebooks/)

![Pipeline upgrade and ten-field survey](results/figures/fig_spherex_survey.png)

## Key results

| | |
|---|---|
| Chance that Planet Nine (Brown 2023 model) escaped ZTF, DES, Pan-STARRS and SPHEREx | **0.193** — about 5:1 against the model as simulated |
| SPHEREx effect on the chance that Planet Y is still hiding | **0.170 → 0.086** (halved) |
| Greedy search plan vs. proven upper bound (LP relaxation) | within **0.003 %** |
| Real SPHEREx search, pilot field, 50 % completeness | **V = 18.28** (validated with the instrument's real PSF) |
| False candidates after pipeline upgrade | **41 → 5** |
| Pilot candidates surviving follow-up in other SPHEREx passes | **0** |
| Ten-field survey: share of the Planet Y posterior excluded | **0.0042 %** |
| Cost of a complete two-pass search of the 90 % region | **~1.9 × 10⁴ CPU-hours** (~2 CPU-years) |

The planet was not found, and the report says so plainly. The result is a working, tested pipeline, measured limits, and a costed plan for a complete search.

## What is in here

1. **Bayesian posterior.** Brown's (2023) 100,000 reference Planet Nines are the prior. Each survey's null result is the likelihood. Information gained per survey is measured in bits (KL divergence).
2. **Search plan with a guarantee.** Koopman search theory picks the fields. Greedy allocation is checked against a linear-programming upper bound, and submodularity gives a (1 − 1/e) worst-case bound when camera fields overlap.
3. **Is the orbit clustering real?** A Bayes factor for clustered vs. isotropic orbit orientations, corrected for where surveys actually looked.
4. **Real SPHEREx search** (`src/spherex_pipeline.py`):
   - common sky grid;
   - per-pixel static-sky model in log-wavelength, fitted jointly across passes;
   - matched filter with the instrument's effective PSF and a reflected-sunlight spectrum;
   - shift-and-stack over 22,000+ trial orbits at 80–260 AU with exact Earth parallax;
   - detection thresholds from time-scrambled data;
   - completeness from injected synthetic planets;
   - candidate follow-up along allowed orbits in other passes, compared against control tracks.
5. **Secular dynamics.** Gauss ring–ring averaging, validated against analytic precession and Laplace–Lagrange theory.

## Why it matters beyond astronomy

The core problem is finding a faint, moving signal in noisy multi-band imagery, and proving what you could and could not have seen. The same methods carry over to other fields:
- **Matched filter on spectral images.** The same class of method is used to detect methane plumes in hyperspectral satellite data.
- **Injection-recovery.** Measures the true detection limit of any monitoring system: leaks, wildfires, deforestation.
- **Search plans with guarantees.** Applies to sensor placement and to scheduling inspections of energy infrastructure.
- **Bayesian fusion of several surveys.** Applies to combining data sources with honest uncertainty, for example in renewable-generation forecasts.

## Repository layout

```
src/spherex_pipeline.py      reusable SPHEREx moving-object search module
scripts/download_cutouts.py  fetch SPHEREx QR3 cutouts for a field from NASA/IPAC IRSA
notebooks/
  01_bayesian_posterior_and_search_plan.ipynb
  02_clustering_guarantee_and_spherex_pilot.ipynb
  03_pipeline_upgrade_followup_survey.ipynb
results/tables/              all result tables (CSV)
results/figures/             all figures (PNG)
data/                        Planet Y population, sky maps, distant-TNO elements
app/index.html               the interactive demo as a single self-contained file
REPORT.md                    full report; every number footnoted to the run that produced it
```

## Reproducing

```bash
pip install -r requirements.txt
python scripts/download_cutouts.py --ra 253.125 --dec -34.229 --size 0.25 \
    --mjd-min 61260 --mjd-max 61280 --out data/cutouts/pilot
```

Then follow the notebooks in order. They were run in a cloud sandbox and show their recorded outputs. File paths inside them point to that sandbox's cache, so adjust them to your download folder. The SPHEREx images themselves (~16 GB for the survey) are not stored here. They are public and available from [IRSA](https://irsa.ipac.caltech.edu/Missions/spherex.html).

## Data and references

- SPHEREx Quick Release 3 spectral images, NASA/IPAC Infrared Science Archive (IRSA).
- Brown, M. E. (2023), Planet Nine reference population v3.0, CaltechDATA, [doi:10.22002/8fjad-x7y61](https://doi.org/10.22002/8fjad-x7y61).
- Siraj, Chyba & Tremaine, Planet Y, MNRAS Letters, [doi:10.1093/mnrasl/slaf091](https://doi.org/10.1093/mnrasl/slaf091).
- SPHEREx in-flight performance, [arXiv:2511.02985](https://arxiv.org/abs/2511.02985).
- Distant TNO orbits: NASA/JPL Small-Body Database.

## Limitations

- The ten-field survey's 34 single-window candidates were checked only at a fixed sky position. They were not followed along their orbits into other passes.
- Survey thresholds come from only two scrambled searches per window. The faintest depths are lower limits.
- The clustering test uses a coarse selection mask, not each survey's full pointing history.
- The secular model is planar.
- The work has not been peer reviewed.

## How this was made

I conceived and led the project: I defined the research questions, the scope of each stage and the overall research design, and reviewed the results. Data processing and much of the analysis code were done with the help of Claude. Every number in the report is footnoted to the recorded computation that produced it. The project started as an entry to the NASA Space Apps Challenge 2026 (Planet X and SPHEREx challenge).

## Author

**Ivan Chupryna** (JarsK) — Ukraine

## License

Code: MIT (see [LICENSE](LICENSE)). Figures, tables and report: CC BY 4.0. SPHEREx data are provided by NASA/IPAC IRSA under their own terms.

## Citing

See [CITATION.cff](CITATION.cff), or use the "Cite this repository" button on GitHub.
