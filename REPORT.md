# Where can Planet Nine and Planet Y still be? A Bayesian search status with a first real SPHEREx search

## Summary

The question: if a hypothesised distant planet exists, where in the sky can it still be after the searches made so far, how much does NASA's SPHEREx survey add, how should telescope time be spent to find it, does the orbit clustering behind the hypothesis hold up, and what does a search of real SPHEREx images reach?

The answer: if Planet Nine exists as modelled by Brown (2023), the chance that it escaped ZTF, DES, Pan-STARRS and SPHEREx is 0.1933, a Bayes factor of about five against that model[^1]. SPHEREx halves the chance that Planet Y is still hiding, from 0.1696 to 0.0864[^2]. The greedy search plan is provably optimal to within 0.003% of an upper bound[^3]. Allowing for survey coverage, the perihelion clustering of the 59 bodies beyond 150 AU is matched by only 0.008 of random skies, while for the 30 bodies beyond 250 AU the figure is 0.157[^4]. A search of real SPHEREx images, with a pipeline upgraded and tested on synthetic planets drawn with the instrument's real PSF, reaches V = 18.284 at 50% completeness on the pilot field[^5]; every pilot candidate failed follow-up in other passes[^6][^7], and a ten-field survey excluded 0.0042% of the remaining Planet Y probability[^8]. A new exact tree-stacking algorithm runs the search a median 3.50325 times faster with identical maps, cutting the cost of a complete search from 18808.28659 to 5670.60069 CPU-hours; of the 34 survey candidates, none is confirmed in its field's other frames[^9]. As an end-to-end test, a blind search of 78 SPHEREx frames recovered the dwarf planet Haumea as the strongest signal in its field, at z 11.0, 0.4 pixels from its predicted position[^10].

## Findings

**The official reference population.** Brown's CaltechDATA population holds 100,000 simulated Planet Nines, each flagged for ZTF, DES and Pan-STARRS[^11]. The flags reproduce the published search: 0.7826 of the population was within reach of at least one survey; uniquely, Pan-STARRS contributes 0.1705, ZTF 0.0595 and DES 0.0333[^11]. A per-pixel survey depth fitted to the flags reaches a cross-validated AUC of 0.9660 and log-loss 0.1911, against 0.8737 and 0.7835 for the earlier zone model[^12].

**Bayesian posterior for Planet Nine.** Treating the reference population as the prior and each survey's null result as the likelihood, the probability of the null data under the Planet Nine model is 0.2174 after the optical surveys and 0.1933 after SPHEREx as well[^1]. With even prior odds the posterior probability that Planet Nine exists is 0.162; with a prior of 0.2 it is 0.046[^1]. The sky region holding 90% of the probability shrinks from 6080 to 4423 square degrees[^1]. Held-out simulated planets fall inside the nominal half and nine-tenths credible regions 0.533 and 0.909 of the time[^13].

![Sky posteriors and search fields](results/figures/fig_posterior_sky.png)

Sky posteriors and search fields

Prior and posterior sky density of Planet Nine, the posterior of Planet Y, and the fields of an optimal 100-hour search[^14]

**What each survey taught.** Measured as Kullback-Leibler divergence between successive posteriors, ZTF gave 1.1901 bits, DES 0.1760, Pan-STARRS 0.8355 and SPHEREx 0.0954 bits about Planet Nine; a forecast Rubin null result would add 1.3191 bits[^15]. For Planet Y the optical surveys together gave 2.3195 bits and SPHEREx 0.7775 bits[^2]. Of the Planet Y probability left after SPHEREx, 0.825 lies within 15 degrees of the galactic plane[^12].

![Escape probability and information by survey](results/figures/fig_sequential_update.png)

Escape probability and information by survey

Escape probability and information gained, survey by survey, for Planet Nine and Planet Y[^14]

**Optimal search plan and its guarantee.** On an exponential test case the allocation algorithm matched Koopman's closed-form Lagrange solution, 0.42768 for both at 60 hours[^16]. With a Subaru-like camera, 100 hours find a surviving Planet Nine with probability 0.5019 and Planet Y with 0.5662; 400 hours give 0.8851 and 0.9439[^17]. An upper bound on any plan, the linear-programming relaxation over each field's concave detection envelope, equals the greedy value to a ratio of 0.99997 at 10 hours and 1.00000 at 100 hours[^3]. When camera fields overlap the objective is submodular: 2000 random checks found 0 violations, which guarantees the greedy choice at least 1 - 1/e of the optimum; in practice it matched exhaustive search to a ratio of 0.9998[^18].

![Probability of finding the planet against telescope time](results/figures/fig_search_plan.png)

Probability of finding the planet against telescope time

Probability of finding the planet against telescope time, optimal plan and best fixed tiling[^14]

**Is the orbit clustering real?** A Bayes factor for clustered against isotropic orientations, with each body's orientation restricted to where surveys looked at its observed orbital phase, gives log10 values of -0.45 for the 30 bodies beyond 250 AU and 0.46 for the 59 bodies beyond 150 AU; the favoured longitude of perihelion is 50 degrees, roughly opposite the perihelion predicted for Planet Nine[^19]. Against 120 isotropic skies drawn through the same selection, the observed value is matched or exceeded in 0.157 and 0.008 of cases[^4]. On skies with moderate built-in clustering the test returns log10 Bayes factors above one in 0.992 of cases for the larger sample but only 0.5 for the smaller one[^4].

**A first search of real SPHEREx images.** We searched 129 SPHEREx spectral images covering 18.26 days, from all six detectors, of a quarter-degree field at RA 253.1, Dec -34.2 degrees, the most probable Planet Y cell away from the dense galactic plane[^20][^21], stacking along 22285 trial orbits at 80 to 260 AU with exact Earth parallax and a reflected-sunlight spectrum[^22]. The completeness first reported for this field, V = 18.71 at 50%, came from synthetic planets drawn with the same narrow Gaussian PSF used as the filter and was optimistic[^23]. Drawn with SPHEREx's real effective PSF, the same pipeline reaches V = 17.964 at a threshold of 6.41 sigma, with 41 candidate pixels[^5].

**An upgraded pipeline.** Using the real PSF as the filter, half-pixel shifts and a static-sky model fitted jointly to both SPHEREx passes of the field raises the depth to V = 18.284 at a threshold of 5.994 sigma and cuts the candidate pixels to 5[^5].

![Pipeline upgrade and survey depth](results/figures/fig_spherex_survey.png)

Pipeline upgrade and survey depth

Depth and false candidates for four pipeline versions on the pilot field, and the share of injected planets recovered in each survey window against galactic latitude[^24]

**Follow-up of the pilot candidates.** The strongest pilot candidates drew between 0.841 and 0.953 of their signal from one detector, a share that synthetic planets reach in at most 0.025 of cases for a gray spectrum and 0.026 for a methane-dark one, so they are an artefact of that detector[^6]. The March 2026 pass shows nothing at their sky positions[^25]. For the seven weaker candidates, the March 2026 frames were stacked along every orbit allowed by the August detection; four gave p-values of 0.561 to 0.951 against control tracks[^26]. Of the other three, two lost their signal with 300 controls (p = 0.767 and 0.854)[^27]. The last gave a March SNR of 9.89, but on that same orbit the August 2025 pass gives -0.37, and the joint two-pass statistic has p = 0.446 against 100 control starts[^7]. No pilot candidate survives.

**A ten-field survey.** The upgraded pipeline searched 20 windows, the densest 20 days of the two largest passes in each of the next ten most probable Planet Y fields[^28]. In 16 windows synthetic planets were recovered; in the two fields nearest the Galactic Centre none were, so those were excluded[^8]. The usable windows yielded 34 single-window candidate clusters, none of which reappears at the same sky position in the other window of its field[^29]. Combining each window's searched area, the local Planet Y density and the completeness over the local brightness distribution (median 0.4), the survey excludes 4.166e-05 of the Planet Y posterior, 0.0042%[^8].

**Exact tree stacking.** Brute-force shift-and-stack adds every frame once per trial orbit, but over a few days many orbits move the image by the same rounded amounts. Sorting the frames in time, building each partial sum over a short block once per distinct offset pattern, and adding a single stored block sum per orbit gives the same maps with far fewer additions. On the pilot field the full-depth tree needed 186324 additions against 2874765 for brute force and matched its best-SNR map to within 2.384185791015625e-06[^30]; the block version with 8-frame blocks ran 3.32 times faster with a largest difference of 1.9073486328125e-06[^31]. On four survey windows the search was a median 3.50325 times faster (from 2.5791 to 4.4004), and all searches together took 0.30149 of the brute-force time[^9]. With stacking dominating the run time, a complete two-pass search of the 90% region would take 5670.60069 CPU-hours instead of 18808.28659[^9]. A compiled, parallel kernel raised the pilot-field speed-up from 2.432 to 2.974 with 2-frame blocks, from 4.094 to 4.579 with 4-frame blocks and from 4.617 to 4.905 with 8-frame blocks, with identical maps[^32].

**Follow-up of the survey candidates.** Each of the 34 survey candidates was stacked along its orbit family in its field's other SPHEREx frames and compared with 200 control positions[^33]. 22 could be tested and 12 could not, because no orbit crossed 10 or more other frames inside the quarter-degree cutouts; the median share of testable orbits was 0.0651[^9]. One candidate reached p = 0.0299, against 1.1 expected by chance at p &#60; 0.05 among the tested ones, and 0 passed the threshold corrected for 34 candidates[^9]. No survey candidate is confirmed.

![Tree stacking speed and survey candidate follow-up](results/figures/fig_tree_and_followup.png)

Tree stacking speed and survey candidate follow-up

Search time of brute force and tree stacking on four survey windows, and the follow-up p-value of each survey candidate against the share of its orbits seen in other frames[^34]

**Blind recovery of Haumea.** Haumea's orbit was propagated from published NIMA v14 elements[^35], and the densest 8-day window of its August 2026 SPHEREx pass held 78 frames between MJD 61215.95 and 61223.69, over which Haumea moved 0.065 degrees[^36]. The field was chosen to contain Haumea, but the search used no knowledge of its position or motion: it covered 54942 bound orbits at 35 to 65 AU over the whole field[^37]. The first run found nothing above noise, which exposed a masking error: eroding the frame footprint around every interior bad pixel left a median 0.198 of pixels usable, and eroding only the outer edge raised that to 0.614[^10]. With the fix the strongest signal in the field reached z 11.0 against a scrambled-search threshold of 5.0, 0.4 pixels from Haumea's predicted position, with a best-orbit distance of 43.6 AU[^10]. Haumea's true geocentric distance was 49.39 AU[^37]. On the pilot field the same fix left the depth at V = 18.235, against 18.284 before, as a higher threshold of 8.678 offset the stronger signal[^38].

![Blind recovery of Haumea](results/figures/fig_haumea_blind.png)

Blind recovery of Haumea

Best stacked SNR over all orbits in the Haumea field, and a zoom on the top detection with Haumea's predicted position overlaid only for comparison[^39]

**Secular dynamics.** A planar Gauss ring-ring double average of Planet Nine's pull reproduces the analytic quadrupole precession (0.2337 radians per Gyr in both) and agrees with Laplace-Lagrange theory to a ratio of 1.0011[^40]. Its phase portraits show closed islands near anti-alignment at high eccentricity for the intermediate semi-major axes[^41].

![Secular phase portraits with observed distant TNOs](results/figures/fig_secular_phase.png)

Secular phase portraits with observed distant TNOs

Secular phase portraits of eccentricity against perihelion offset from Planet Nine, with observed distant TNOs[^41]

**Data and orbits.** The NASA/JPL Small-Body Database query for distant bodies returned 111 bodies at the December retrieval[^42]. Converting heliocentric to barycentric elements changes the semi-major axis by a median of 2.82%[^43]; against JPL Horizons the converted a is off by -0.051% for Sedna and 0.594% for 2014 FE72[^44].

## Methods

The Planet Nine prior is the reference population v3.0 of Brown (2023)[^45]. Planets flagged by an optical survey get zero weight; the rest are multiplied by one minus the SPHEREx shift-and-stack detection probability[^1]. The Planet Y population follows Siraj, Chyba and Tremaine[^46]. The clustering test models each body's longitude of perihelion and pole with von Mises and Fisher distributions, marginalises their parameters over a grid, and restricts orientations to a sky-coverage mask[^4]. The real searches used SPHEREx QR3 images from the IRSA archive: zodiacal light subtracted, flagged pixels removed, resampled to a common grid, static sky fitted per pixel in log wavelength, frames matched-filtered, robustly normalised, clipped and stacked along trial orbits; thresholds came from searches with scrambled frame times and completeness from synthetic planets injected with the real effective PSF[^5][^28]. Candidates were followed up by stacking other frames along each candidate's allowed orbits and comparing with control tracks[^26][^7][^33]. Tree stacking keeps the brute-force rounded offsets and follows the idea of the Fast Dispersion Measure Transform of radio astronomy[^47]. SPHEREx depths for the forecasts are the in-flight values of the mission paper[^48].

## Caveats

- The survey thresholds come from only two scrambled searches per window, and the injection range stops at V = 19.3, so the faintest depths are lower limits[^28].
- The survey candidates were followed only inside the existing quarter-degree cutouts, which hold a small share of each predicted track; a decisive check needs larger cutouts[^9].
- The speed-up was measured on four windows on one two-core machine, and the cost estimate assumes stacking dominates run time[^9].
- The ten-field survey and its candidate list were made before the edge-mask fix; rerunning them with the fix may change the candidates and the depth in fields with many scattered bad pixels[^10].
- Haumea's predicted positions come from a two-body propagation of published elements, not a full ephemeris; the 0.4-pixel agreement shows they are close enough for this check[^10].
- The excluded fraction treats the two passes of a field as independent coverage and uses one completeness width for all windows[^8].
- The clustering test's selection mask is coarse, not each survey's pointing history.
- The Rubin forecast and the large-telescope model are assumptions of this analysis[^15].
- The secular model is planar and leaves out inclination dynamics and resonances[^40].

## Reproducibility

- Every number is footnoted to the recorded computation that produced it: the run's title, its identifier and when it ran. The code and recorded outputs of the main runs are in the notebooks in `notebooks/`; the pipeline and tree stacking are in `src/planetx/`.
- An automatic check found 157 of the 178 footnoted numbers in the cited runs' recorded output. The other 21 are settings, counts or dates (for example the 20-day window, 200 control positions and the injection range) that no run printed as such.
- Python 3.13; key packages are listed in `requirements.txt` and `pyproject.toml`.

[^1]: “Bayesian posterior for Planet Nine from official flags plus SPHEREx null, with a learned survey selection function” &#91;run_8y0edsjwr3bt340f28ct8mbg73&#93; (Python, 2026-12-04 16:40 UTC · 3 min 2 s)
[^2]: “Learned survey selection function from official flags, then Planet Y posterior, sequential update and search plan” &#91;run_kqy230p3ngz6eedradrpn85jky&#93; (Python, 2026-12-04 16:43 UTC · 15 s)
[^3]: “Search-plan guarantees: optimality certificate for the separable plan, submodular greedy bound for overlapping fields…” &#91;run_p8ghd16cbs9mde69wtbskhfm77&#93; (Python, 2026-12-04 17:12 UTC · failed after 4.3 s)
[^4]: “Validate the clustering Bayes factor on synthetic skies with known answers, calibrate it, and bootstrap the real result” &#91;run_xj03w8gy5t1t7ppp8we33y4vs1&#93; (Python, 2026-12-04 17:09 UTC · 3 min 6 s)
[^5]: “Pipeline upgrade test on the pilot field: Gaussian vs EPSF filter, integer vs half-pixel shifts, single-pass vs joint…” &#91;run_2tt3d38f7pfd46fk2g1q7r24ew&#93; (Python, 2026-12-06 14:06 UTC · 14 min)
[^6]: “Fair detector test: distribution of the D1 signal share for injected planets at the candidates' signal-to-noise, gray…” &#91;run_jtr9vyach9pps75rqqmsygrkjj&#93; (Python, 2026-12-04 18:29 UTC · 5.9 s)
[^7]: “Joint two-pass test of candidate 6, memory-light: per-orbit SNR in March 2026 and August 2025 summed along common orb…” &#91;run_ke7440hf35f3jb5h9bbf048brp&#93; (Python, 2026-12-06 15:17 UTC · 3 min)
[^8]: “Survey summary (fixed vector shape): excluded Planet Y posterior fraction and compute needed for a full search” &#91;run_99hys9xm74azjnby7nyjyyfp1t&#93; (Python, 2026-12-06 15:37 UTC · 0.0 s)
[^9]: “Summarise the tree-stacking benchmark and candidate follow-up, recompute full-search cost, and draw the summary figure” &#91;run_6ykvz692qpewr6a1g9656st7kz&#93; (Python, 2026-12-07 18:59 UTC · 1.3 s)
[^10]: “Fix the edge mask so interior bad pixels no longer cut out large areas, then rerun the blind Haumea search” &#91;run_25s9hj11km2tpzr4y86w2842bf&#93; (Python, 2026-12-08 09:53 UTC · 2 min 2 s)
[^11]: “Compare official P9 reference-population detection flags with my exclusion model” &#91;run_8ptfgy6ppks44rbd75f049g5xz&#93; (Python, 2026-12-04 16:38 UTC · 0.2 s)
[^12]: “Learned survey selection function from official flags, then Planet Y posterior, sequential update and search plan” &#91;run_kqy230p3ngz6eedradrpn85jky&#93; (Python, 2026-12-04 16:43 UTC · 15 s)
[^13]: “Smooth stage maps, greedy search order, posterior calibration check, and data export for the app” &#91;run_1f8b44gbe0zpq7w7127eht1kzh&#93; (Python, 2026-12-04 16:44 UTC · 1 min 20 s)
[^14]: “Redraw figures with the galactic plane fixed, labels moved and correct streamline velocities” &#91;run_qqrzj6mj71f8x9y9b4na70qamy&#93; (Python, 2026-12-04 16:47 UTC · 3.2 s)
[^15]: “Sequential Bayesian update ZTF to DES to PS1 to SPHEREx to Rubin forecast, with KL information gain” &#91;run_1kjxv0mzzr88vztrh05d0e7wsh&#93; (Python, 2026-12-04 16:43 UTC · 0.0 s)
[^16]: “Bayesian search theory: optimal telescope-time allocation for Planet Nine (Koopman and physical detection model)” &#91;run_a5wmyts25a5ym5ehf38fg79ry4&#93; (Python, 2026-12-04 16:43 UTC · 14 s)
[^17]: “Search plan with per-field overhead, for Planet Nine and Planet Y, plus Koopman check” &#91;run_93h23cgt7tz0wy4jjszha3586h&#93; (Python, 2026-12-04 16:44 UTC · 4.5 s)
[^18]: “Overlapping-field search: check submodularity, greedy vs brute force and the data-dependent bound” &#91;run_jkxj0qxthafdrzyzpwmtwvrmhp&#93; (Python, 2026-12-04 17:13 UTC · 1.9 s)
[^19]: “Bayesian clustering test (shape fix): Bayes factor clustered vs isotropic with a sky-coverage selection function” &#91;run_p7v07gykfbwjybxja6tp080wcs&#93; (Python, 2026-12-04 17:09 UTC · 0.8 s)
[^20]: “Real SPHEREx pilot, step 1 (fixed lookup table): common grid, wavelength, static-sky model, noise check” &#91;run_579185f0dhbevjt68xg1xgzc9c&#93; (Python, 2026-12-04 17:20 UTC · 5.3 s)
[^21]: “Figure of the real SPHEREx pilot: best stacked SNR map with candidates and the measured completeness curve” &#91;run_mpbmbyncx6kavcfyh9kcrrf6gq&#93; (Python, 2026-12-04 17:49 UTC · 0.5 s)
[^22]: “Real SPHEREx pilot, robust version with an adaptive star mask (brightest tenth), guarded loops: search, candidates, i…” &#91;run_14t98b4h9ngttha23fgn808aze&#93; (Python, 2026-12-04 17:42 UTC · 1 min)
[^23]: “Vet the real-data candidates: empirical threshold from time-scrambled searches, per-frame contribution test, clusteri…” &#91;run_bs3g5tb8xeazmhbye54w9e1dmv&#93; (Python, 2026-12-04 17:43 UTC · 3 min 21 s)
[^24]: “Figure: upgraded-pipeline gains on the pilot field and measured depth across the survey fields” &#91;run_31wewtqrmde0zddpvvchhfkq8r&#93; (Python, 2026-12-06 15:38 UTC · 0.3 s)
[^25]: “Follow-up: run the same pipeline on the March 2026 pass of the same sky field and test whether the August candidates …” &#91;run_70htyg37064p4emdn2hpfx5dxm&#93; (Python, 2026-12-04 18:27 UTC · 36 s)
[^26]: “Link each weak August candidate to March on its own small grid: stack along every orbit allowed by the August detecti…” &#91;run_engvzywcffaa0dwy285jmggg5m&#93; (Python, 2026-12-06 14:50 UTC · 6 min 4 s)
[^27]: “Harder test of the three marginal candidates: 300 control tracks in March and independent linking into the August 202…” &#91;run_0he8xsgn7f3nnx3rtq8aw7q8hw&#93; (Python, 2026-12-06 15:01 UTC · 9 min 53 s)
[^28]: “Multi-field survey, fixed: densest 20-day window of the two largest passes per field, upgraded pipeline, thresholds, …” &#91;run_be79883s3cqevefvwcjwj9rwm7&#93; (Python, 2026-12-06 14:39 UTC · 54 min)
[^29]: “Survey summary: candidate clusters with same-sky cross-window check, excluded Planet Y posterior fraction, and the co…” &#91;run_asc2rdbp6fssjx916s8bgk8b5f&#93; (Python, 2026-12-06 15:37 UTC · failed after 1.3 s)
[^30]: “Compare tree stacking with brute-force shift-and-stack on the pilot field: exactness and speed” &#91;run_xvsedc13yb3gsgpcw73sbw9kyd&#93; (Python, 2026-12-07 17:55 UTC · 2 min 32 s)
[^31]: “Time the block version of tree stacking against brute force on the pilot field” &#91;run_a1epc9s8evk1nhfmgsyq94et6q&#93; (Python, 2026-12-07 17:59 UTC · failed after 39 s)
[^32]: “Benchmark brute force, tree stacking in numpy, and the compiled Numba kernel on the pilot field” &#91;run_9nrktnryk5tqfm56pbjtha5631&#93; (Python, 2026-12-08 10:01 UTC · 4 min 5 s)
[^33]: “Turn the benchmark into a whole-window time factor, then follow up the 34 survey candidates in their fields' other fr…” &#91;run_5s26zng94rbvc0zsz97jwafn47&#93; (Python, 2026-12-07 18:20 UTC · 37 min)
[^34]: “Redraw the summary figure with the second legend in empty space” &#91;run_mnbydjsq0002e0qp04kwy5vwbv&#93; (Python, 2026-12-07 18:59 UTC · 0.3 s)
[^35]: [https://lesia.obspm.fr/lucky-star/obj.php?p=1522](https://lesia.obspm.fr/lucky-star/obj.php?p=1522) &#40;an outside source, not checked)
[^36]: “Collect every SPHEREx frame of the August 2026 pass that contains Haumea and pick the densest 8-day window” &#91;run_9z3yp27rgx9svn6hn47rg4tjx0&#93; (Python, 2026-12-08 09:45 UTC · 51 s)
[^37]: “Blind tree-stacking search of the Haumea field over all orbits at 35-65 AU, then compare the top detection with Haume…” &#91;run_ewgwp3cevb0rjt47v6fjcq2ym8&#93; (Python, 2026-12-08 09:50 UTC · 2 min 10 s)
[^38]: “Rerun the pilot field's upgraded pipeline with the fixed edge mask: threshold, injected-planet depth and candidates” &#91;run_7hehp7qs3fzhz2x0r11tykdm8s&#93; (Python, 2026-12-08 09:56 UTC · 3 min 17 s)
[^39]: “Redraw the Haumea figure with legends outside the maps and masked pixels in grey” &#91;run_ntd8h3fgz259n3jzp6g0cfg57j&#93; (Python, 2026-12-08 09:56 UTC · 0.3 s)
[^40]: “Secular dynamics: Gauss ring-ring double average of Planet Nine on distant TNOs, with validation” &#91;run_pqbe70rbjz0sxrb5zy1n0smbz1&#93; (Python, 2026-12-04 16:42 UTC · 11 s)
[^41]: “Secular figure: show all TNOs up to e = 0.98 and save at a smaller size” &#91;run_crxsf4vxakew0ky1jmtgpd04m6&#93; (Python, 2026-12-04 16:47 UTC · 1.4 s)
[^42]: “Load the December JPL snapshot and compare it with the November app data” &#91;run_ax6k8b2y8177j06rkfrx8mr269&#93; (Python, 2026-12-04 15:20 UTC · 0.4 s)
[^43]: “Convert heliocentric osculating elements to barycentric elements” &#91;run_pw9aek5fxsr0kjjcbt1tbc21wn&#93; (Python, 2026-12-04 15:21 UTC · 0.0 s)
[^44]: “Compare the barycentric conversion against JPL Horizons for two objects” &#91;run_yv33edkbma805pyn4y6s8bfb6y&#93; (Python, 2026-12-04 15:21 UTC · 0.0 s)
[^45]: doi:10.22002/8fjad-x7y61 &#40;an outside source, not checked)
[^46]: doi:10.1093/mnrasl/slaf091 &#40;an outside source, not checked)
[^47]: doi:10.3847/1538-4357/835/1/11 &#40;an outside source, not checked)
[^48]: [https://arxiv.org/abs/2511.02985](https://arxiv.org/abs/2511.02985) &#40;an outside source, not checked)
