# Project Sagittarius: Abstract (Revised, September 2026)

In 1977, the *Wow! Signal* was recorded as a one-time, narrowband radio anomaly with characteristics suggestive of an artificial, non-terrestrial origin. Despite extensive attention, no source has ever been identified. *Project Sagittarius* presents a novel, retrospective approach to SETI analysis, treating the signal as a *solvable cold case* rather than a static mystery.

## The Methodology

This research combines:
- **Gaia DR3 stellar data interrogation** with astrometric quality cuts (parallax_over_error > 10, ruwe < 1.4)
- **Proper-motion propagation to the detection epoch** (J2016.0 back 38.4 years to August 1977, with the cos(dec) correction on RA)
- **Light-travel framing done once.** The apparent position of a star at detection already equals its physical position at emission for a star at a few hundred light-years. The 1977 apparent sky IS the physical ~1702 star field; the light-travel correction is read off the sky rather than applied a second time.

All positions use Ehman's published J2000 (ICRS) horn coordinates. By propagating each star to the detection date, the study reconstructs the apparent sky Big Ear actually observed, which is simultaneously the star field as it physically stood around 1702.

## Conclusion

Because the signal's declination uncertainty (+/- 20 arcmin) is roughly 93 times larger than the largest proper-motion correction in the search pool, no single star can be identified as the origin at fine angular scales. Instead, this study delivers what the measurement uncertainty actually supports: a ranked, fully reproducible membership list of **33 main-sequence-bearing error-box candidates** (11 in the positive horn, 22 in the negative), with the strongest positional candidate being a near-solar G-type star (Gaia DR3 6765790345636231552) 0.031 degrees from the negative horn at 538 light-years. Relative to prior work (Caballero 2022; Perez et al. 2022), this study searches the astrometrically robust near field, a population the earlier search could not reach. The methodology offers SETI a reproducible toolset designed to trace not only where a signal came from, *but when we were in its line of sight.*

## Acknowledgment

The September 2026 revision was prompted by an independent reviewer who re-ran the full pipeline from the public repository and identified a coordinate-frame inconsistency and a propagation-epoch error.
