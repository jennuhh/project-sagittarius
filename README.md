# Project Sagittarius: Retrospective SETI Analysis

### 🕵️ Why This Project? (A Note from the Lead Researcher)

I am a Psychology student (SUNY Empire) and a systems-builder in the Sims 4 ecosystem. To some, an astronomical "cold case" like the Wow! Signal seems out of my lane. To me, it is the ultimate test of **Pattern Recognition.**

My brain works in timelines, systems, and layers. I don't "move on" from mysteries; I carry them forward and build with them. Whether I am diagnosing a software conflict or a fifty-year-old stellar drift, the goal is the same: **Find the Truth.**

*Project Sagittarius* isn't just about space; it's about applying the precision of a psychological forensic audit to the stars. It's about proving that with the right data (Gaia DR3) and a refusal to accept "placeholder" answers, we can turn a 50-year-old anomaly into a solvable system.

---

## Methodology (Revised, September 2026)

The core of this project is a multi-parameter scoring matrix designed to filter the Sagittarius constellation and characterize the stars inside the Wow! Signal's error box. The pipeline:

1. **Frame it right.** Horn positions use Ehman's published J2000 (ICRS) values: positive horn 19h25m31s, negative horn 19h28m22s, declination -26d57m +/- 20m. (An earlier revision used B1950 values unconverted against ICRS Gaia astrometry, a 0.785 degree frame mismatch.)
2. **Propagate, don't double-correct.** Gaia DR3 catalog positions (epoch J2016.0) are propagated back 38.4 years to the August 1977 detection date, with the cos(dec) correction on RA. A star's apparent position at detection already equals its physical position at emission for a star at a few hundred light-years: the 1977 apparent sky IS the physical ~1702 star field. The sky is a time machine by default; the light-travel correction is read off it, not applied twice. (An earlier revision rewound 324 years, which applied the correction a second time.)
3. **Cut for quality.** parallax 5 to 50 mas, parallax_over_error > 10, ruwe < 1.4. The full pool after cuts is 153 sources; nothing is discarded by an arbitrary row cap.
4. **Score against the error box, not a bullseye.** The signal entered one horn or the other but not both, and the +/- 20 arcmin declination uncertainty is ~93 times larger than the largest proper-motion correction in this pool. Candidates cannot be separated from one another at fine scales. What the pipeline answers honestly is: which stars sit inside the error box, ranked.

## Results (Validated Data)

**33 stars** fall within 0.35 degrees of a horn (11 positive, 22 negative). Six pass a main-sequence G/K color-magnitude cut. The standouts:

| Star ID | Horn | Separation (deg) | M_G | bp_rp | Distance (ly) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Gaia DR3 6765790345636231552** | negative | **0.031** | 4.76 | 0.93 | 538 |
| **Gaia DR3 6765743307154166528** | negative | 0.074 | 6.86 | 1.38 | 427 |
| Gaia DR3 6765984508218291712 | positive | 0.280 | 6.45 | 1.19 | 258 |
| Gaia DR3 6766126727473628800 | negative | 0.328 | 7.91 | 1.83 | 506 |

> **Honest Read:** The strongest positional candidate (6765790345636231552) is a near-solar main-sequence star 0.031 degrees from the negative horn. It sits at 538 light-years, outside the 100 to 300 light-year window the original scoring matrix favored, so the positional and distance criteria currently point at different stars. This project reports the tension rather than resolving it by assumption. No spectral types are asserted without color-magnitude support. The full 33-star table is in the [Candidate Stars Table](./Candidate%20Stars%20Table.md).

## Prior Work

An independent reviewer of this repository identified prior art this project must engage rather than duplicate: **Caballero (2022)** searched Gaia for sun-like stars in the Wow! region, selecting 66 G- and K-type stars and flagging one, 2MASS 19281982-2640123, as a potential solar twin; **Perez et al. (2022)** followed up with Green Bank and Allen Telescope Array observations of that star, finding nothing. Caballero's headline star sits at ~1,788 light-years, outside this project's parallax window (5 to 50 mas, ~65 to ~650 light-years), and was found without the astrometric quality cuts used here. This project's contribution is the **near field**: the closer, astrometrically robust population the prior search could not see, with the strongest positional candidate 0.031 degrees from a horn inside that regime.

## Acknowledgments

The author thanks an independent reviewer who re-ran the full pipeline from the public repository, identified a coordinate-frame inconsistency and a propagation-epoch error, and confirmed the ranked candidate list through independent query of the Gaia DR3 archive. The September 2026 revision was prompted by that review.

---

## Research Documentation
The foundational logic for **Project Sagittarius** is contained within the following technical files:

1.  **[Full Research Paper](./Final%20Project.md)** – The comprehensive study and forensic analysis (a revision note at the top lists the September 2026 corrections).
2.  **[Abstract](./Abstract.md)** – High-level goals and "Cold Case" reframing.
3.  **[Scientific Validity Statement](./Scientific%20Validity%20Statement.md)** – Technical justification of the astrometric methods.
4.  **[Candidate Ranking Matrix](./Candidate%20Ranking%20Matrix.md)** – Scoring breakdown, with placeholder columns documented.
5.  **[Candidate Stars Table](./Candidate%20Stars%20Table.md)** – The full 33-star error-box membership list, generated programmatically from the committed CSVs.
6.  **[References](./References.md)** – Bibliography for prior work and the Wow! coordinate source.

---

## Extensibility
This framework is designed to be **reproducible**. Every number in the documentation is generated by the committed scripts from the committed CSVs; re-running the three stages against the live Gaia TAP archive regenerates all of it. It serves as a blueprint for tracing other non-repeating signals, such as Fast Radio Bursts (FRBs) or other historical radio anomalies, by substituting coordinate and distance parameters.
