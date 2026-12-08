---
title: "A blind moving-object search in SPHEREx spectral images: exact tree stacking and the recovery of Haumea"
author: "Ivan Chupryna (independent researcher, Ukraine)"
format: Research Notes of the AAS (draft)
---

# A blind moving-object search in SPHEREx spectral images: exact tree stacking and the recovery of Haumea

**Ivan Chupryna** — independent researcher, Ukraine

## Abstract

We present an open pipeline that searches NASA SPHEREx spectral images for slow, distant moving bodies such as the hypothesised Planet Nine and Planet Y. Its core is *tree stacking*, an exact reorganisation of shift-and-stack that shares partial sums between trial orbits. On four real survey windows it reproduces brute-force maps to within 4 × 10⁻⁶ and runs 2.6–4.4× faster. As an end-to-end test we searched 78 SPHEREx frames around the dwarf planet (136108) Haumea blindly over 54,942 orbits at 35–65 au. The strongest signal in the field, at 11.0σ against a 5.0σ scrambled-time threshold, lies 0.4 pixels from Haumea's predicted position. A ten-field search for Planet Y finds no confirmed candidate.

## 1. Motivation

The clustered orbits of distant trans-Neptunian objects have been explained by an undiscovered planet several Earth masses in size (Batygin & Brown 2016). A smaller inclined "Planet Y" has also been proposed (Siraj, Chyba & Tremaine 2025). SPHEREx images the whole sky in 102 infrared channels from 0.75 to 5 µm (SPHEREx collaboration 2025). Each region is revisited many times within a few weeks, which suits shift-and-stack: summing frames along trial orbits to reveal a source too faint for any single exposure.

## 2. Method

**Frame processing.**

- Each SPHEREx Quick Release 3 cutout is resampled to a common 6.15″ grid after zodiacal light is subtracted and flagged pixels are removed.
- The static sky is fitted per pixel as a polynomial in log wavelength, jointly across passes.
- Each frame is matched-filtered with the instrument's effective PSF and a reflected-sunlight spectrum, then normalised robustly.

**Orbits and statistics.**

- Trial orbits are bound tangential motions on a grid of geocentric distances, with exact Earth parallax and half-pixel rounding.
- Detection thresholds come from searches with scrambled frame times.
- Completeness comes from synthetic planets injected through the whole pipeline with the real PSF.

**Tree stacking.** Brute-force stacking costs one image addition per frame per orbit. Over a few days, however, many orbits share the same rounded offsets. We therefore:

1. sort frames in time and cut them into blocks;
2. inside each block, build every distinct partial sum once with a binary tree of half-blocks;
3. add one stored block sum per orbit.

Because the offsets are identical to the brute-force ones, the result is exact up to floating-point summation order. The idea parallels fast dedispersion in radio astronomy (Zackay & Ofek 2017; Gupta et al. 2025). On the pilot field the full-depth tree needs 186,324 image additions against 2,874,765 for brute force. In practice memory traffic, not arithmetic, limits the gain. Across four survey windows the measured speed-up is 2.6–4.4× (median 3.5×). A compiled, parallel kernel adds a further 6–22 %, reaching 4.9× with 8-frame blocks.

## 3. Validation on Haumea

We propagated Haumea's NIMA v14 orbit (Lucky Star project) and retrieved the 78 SPHEREx frames of its densest 8-day window in August 2026 (MJD 61215.95–61223.69). The field was chosen to contain Haumea, but the search used no knowledge of its position or motion. It covered all 54,942 bound orbits at 35–65 au over the full 0.25° field.

- **Detection.** The brightest pixel of the best-SNR map reaches 11.0σ, against a 5.0σ maximum in a time-scrambled search. It lies 0.4 pixels (2.5″) from the predicted position (Figure 1).
- **Distance.** The best orbit's distance, 43.6 au, is poorly constrained over 8 days; the true geocentric distance is 49.4 au.

This test also exposed a masking error. Eroding the frame footprint around every interior bad pixel left only 20 % of pixels usable in this field. Eroding only the outer edge raises that to 61 %, and without the fix Haumea is not detected. On the earlier pilot field the fix leaves the 50 %-completeness depth unchanged (V = 18.24 against 18.28).

![](../results/figures/fig_haumea_blind.png)

**Figure 1.** Blind search of the Haumea field. (a) Best stacked SNR over all 54,942 orbits; masked stars are grey. (b) Zoom on the top detection. Haumea's track, computed from its orbit, is overlaid for comparison only.

## 4. Search for Planet Y

We searched the most probable Planet Y field away from the Galactic plane, then ten further fields (20 windows of 20 days).

- **Pilot depth.** The pilot reaches V = 18.28 at 50 % completeness.
- **Pilot candidates.** All failed follow-up in other passes.
- **Survey candidates.** The survey produced 34 single-window candidates. 22 could be followed along their orbits in other frames; none passes a threshold corrected for 34 trials. 12 fall outside the available cutouts.
- **Excluded probability.** The survey excludes 0.0042 % of the remaining Planet Y probability.
- **Cost of a complete search.** With tree stacking, a complete two-pass search of the 90 % region would take about 5,700 CPU-hours (previously about 19,000). That is a few days on a modest cluster.

## 5. Conclusion

Shift-and-stack on SPHEREx spectral images recovers a known distant body blindly. It can be made exactly and substantially faster by sharing partial sums between orbits. A full SPHEREx search for Planet Y is now a realistic computing project. Code, data products and an interactive demonstration are public at https://github.com/jey4/JarsK-planet-x-spherex.

**Acknowledgments.** This work uses SPHEREx data from the NASA/IPAC Infrared Science Archive. Analysis code and text were developed with the help of an AI assistant (Claude, Anthropic); the author checked the results.

## References

- Batygin, K., & Brown, M. E. 2016, AJ, 151, 22
- Brown, M. E. 2023, Planet Nine reference population v3.0, CaltechDATA, doi:10.22002/8fjad-x7y61
- Gupta, V., Bannister, K. W., Flynn, C., & James, C. 2025, PASA, Efficient Summation of Arbitrary Masks (ESAM)
- Lucky Star project, (136108) Haumea orbit NIMA v14, https://lesia.obspm.fr/lucky-star/obj.php?p=1522
- Siraj, A., Chyba, C. F., & Tremaine, S. 2025, MNRAS Letters, doi:10.1093/mnrasl/slaf091
- SPHEREx collaboration 2025, arXiv:2511.02985
- Zackay, B., & Ofek, E. O. 2017, ApJ, 835, 11
