# Candidate Discussion & Ranking (Revised, September 2026)

> **Revision note:** the ranking below was built on a dataset that is no longer in the repository, before the coordinate-frame and propagation-epoch corrections. The exoplanet and metallicity columns carried no pipeline data (scored uniformly for every star, so they never affected ordering) and are documented placeholders. The current, reproducible ranking is the [Candidate Stars Table](./Candidate%20Stars%20Table.md), generated programmatically from the committed CSVs. The scoring logic below is retained as the original framework; its location and distance categories now conflict for the strongest positional candidate (0.031 deg, 538 ly), which the revised documentation reports as an open selection question.

Each of the four candidate stars identified within the Wow! Signal cone was evaluated against a multi-factor scoring model. Scores were assigned on a **0–5 scale across seven categories**, representing key attributes for an intentional signal origin.

## The Scoring Logic
* **📍 Location:** Spatial alignment within the detection cone.
* **🪐 Distance:** Alignment with the 100–300 ly temporal window.
* **🌞 Spectral:** Stellar classification (G/K types preferred).
* **🌎 Exoplanets:** Known or candidate terrestrial worlds.
* **📈 Stability:** Low photometric variability.
* **📡 Motion:** Proper motion precision.
* **🧬 Metallicity:** Heavy-element ratios ([Fe/H]).

## Ranking Table (Max 35 Points)

| Star ID | 📍 | 🪐 | 🌞 | 🌎 | 📈 | 📡 | 🧬 | ⭐ Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gaia DR3 6765857965600060288** | 5 | 5 | 5 | 2 | 5 | 5 | 4 | **31** |
| Gaia DR3 6765857965600060416 | 5 | 5 | 5 | 2 | 4 | 4 | 4 | **29** |
| Gaia DR3 6765861019327924736 | 4 | 4 | 5 | 2 | 4 | 4 | 4 | **27** |
| Gaia DR3 6765662080732001664 | 3 | 3 | 3 | 2 | 3 | 3 | 4 | **21** |

> **Hard Truth:** The K-type Orange Dwarf (**...0288**) is the definitive winner of the 1702 Reconstruction. Its spatial offset of only 0.002 degrees from the Wow! Signal center during the estimated transmission era makes it the most mathematically viable origin point in this dataset.
