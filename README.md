# Project Sagittarius: Retrospective SETI Analysis

### 🕵️ Why This Project? (A Note from the Lead Researcher)

I am a Psychology student (SUNY Empire) and a systems-builder in the Sims 4 ecosystem. To some, an astronomical "cold case" like the Wow! Signal seems out of my lane. To me, it is the ultimate test of **Pattern Recognition.**

My brain works in timelines, systems, and layers. I don't "move on" from mysteries; I carry them forward and build with them. Whether I am diagnosing a software conflict or a 314-year stellar drift, the goal is the same: **Find the Truth.**

*Project Sagittarius* isn't just about space; it's about applying the precision of a psychological forensic audit to the stars. It's about proving that with the right data (Gaia DR3) and a refusal to accept "placeholder" answers, we can turn a 50-year-old anomaly into a solvable system.

---

## Methodology (v2, 2026)

Project Sagittarius is the **stellar-origin branch** of the Wow! cold case: *if* the 1977 signal came from a star system, which stars were actually in the Big Ear beam? It uses Gaia DR3 astrometry, light-travel-time reasoning, and a transparent prior-score matrix.

Version 2 corrects four defects in the original pipeline (see [RE-RUN-REPORT.md](./RE-RUN-REPORT.md) for the receipts):

1. **Epoch.** Gaia DR3 positions are referenced to J2016.0, so the rewind to 1702 is 314 years, not 324.
2. **cos δ.** Gaia `pmra` is μα·cos δ; true RA motion needs the 1/cos δ factor (12% at δ ≈ −27°).
3. **Two horns, one source.** Big Ear had two feed horns ~3 minutes of RA apart and nobody knows which one the signal entered. v1 used a single "bullseye" at RA 290.5°, which was a B1950 horn coordinate applied to J2000 data. v2 evaluates both published horn solutions (Méndez et al. 2025): 19:25:02 −26:57:18 and 19:27:55 −26:57:13 (J2000).
4. **A box, not a point.** The localisation is ~10′ in RA by ±20′ in Dec per horn. Arcsecond-scale "matching" is impossible at this resolution. v2 reports every Gaia star inside each box and ranks them by priors (spectral class, stability, parallax quality, brightness, radial velocity).

## Results (v2)

| Horn (J2000) | Stars in ±5′×±20′ box | K / G type | at 100–300 ly | nearest |
|---|---|---|---|---|
| East · 19:25:02 −26:57:18 | 64 | 13 / 6 | **0** | 370 ly |
| West · 19:27:55 −26:57:13 | 61 | 8 / 5 | **0** | 479 ly |

(Gaia DR3, parallax > 2 mas, parallax/error > 5. Full ranked lists: [`stars_in_box_arecibo2025.csv`](./stars_in_box_arecibo2025.csv).)

Rewinding stellar positions from 2016 to 1702 changes box membership by one star in 125. Proper motion over three centuries is real but irrelevant at Big Ear's angular resolution; the box and the priors do the selecting. Widening the box to ±10′×±30′ admits four stars at 100–300 ly; the most notable is Gaia DR3 6765984508218291712 (258 ly, G = 10.9, K-type colour, 12′ from the east-horn centre), whose Gaia radial velocity (−8 km/s) does not match the −84 km/s implied by the revised Wow! frequency.

> **Hard truth, revised.** The previous README reported a candidate within 0.002° of the signal centre at 284 ly. That number is not reproducible from this repository's inputs: the repo's own `prime_candidates.csv` gives 0.359°, the star's Gaia parallax puts it at 212 ly (emission year 1765, not 1702), its Gaia colour is M-dwarf not K, and with the corrected horn coordinates it lies 27′ outside the nearest error box. The second listed candidate (…0416) was a float-rounding artefact of the same source_id. Those claims are withdrawn. The v1 scripts are kept for the record; the corrected pipeline is [`sagittarius_v2.py`](./sagittarius_v2.py).

## The competing explanation

Méndez, Ortiz Ceballos & Zuluaga (2024, arXiv:2408.08513) and Méndez et al. (2025, arXiv:2508.10657) propose that the Wow! signal was a maser-like/superradiance flare of a small cold hydrogen cloud triggered by a magnetar or soft-gamma-repeater burst — an origin that needs no star. Their 2025 re-analysis of the original Ohio SETI printouts also moved the signal's position (above), raised its flux to ≥ 256 Jy, and revised its frequency to 1420.726 MHz, implying a heliocentric velocity of −84 km/s. This repository does not dispute that hypothesis; it maps what the stellar alternative would require, and so far finds no star at 100–300 ly inside either horn box.

---

## Research Documentation
The foundational logic for **Project Sagittarius** is contained within the following technical files:

1.  **[RE-RUN-REPORT.md](./RE-RUN-REPORT.md)** — the honest 2026 re-run: every claim marked REF / FIELD / ASSUMPTION / OPEN.
2.  **[Full Research Paper](./Final%20Project.md)** — the v1 comprehensive study (see its banner: the 0.002° / 284 ly claims are withdrawn).
3.  **[Abstract](./Abstract.md)** — high-level goals and "Cold Case" reframing.
4.  **[Scientific Validity Statement](./Scientific%20Validity%20Statement.md)** — technical justification of the astrometric methods.
5.  **[Candidate Ranking Matrix](./Candidate%20Ranking%20Matrix.md)** — the original 0–5 scoring breakdown.
6.  **[Candidate Stars Table](./Candidate%20Stars%20Table.md)** — the original search pool metadata.

---

## Reproducibility

```
uv pip install numpy pandas astropy astroquery
python sagittarius_v2.py
```

This framework is designed to be **reproducible**. It serves as a blueprint for tracing other non-repeating signals, such as Fast Radio Bursts (FRBs) or other historical radio anomalies, by substituting coordinate and distance parameters.

## Citations

- Méndez, A., Ortiz Ceballos, K., Zuluaga, J. I. (2024). *Arecibo Wow! I: An Astrophysical Explanation for the Wow! Signal.* arXiv:2408.08513.
- Méndez, A., et al. (2025). *Arecibo Wow! II: Revised Properties of the Wow! Signal from Archival Ohio SETI Data.* arXiv:2508.10657.
- Gaia Collaboration (2023). *Gaia Data Release 3.* A&A 674, A1.
