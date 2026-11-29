# Project Sagittarius · re-run report

Honest re-run of the Wow! reverse-mapping pipeline. Everything below was produced in one session on 2026-11-16 from a fresh clone of `jennuhh/project-sagittarius` (HEAD `2c81652`) in a read-only workspace. Nothing was pushed, forked, or posted.

**Marker key.** Every claim line carries one:
`REF` cited from a published source · `FIELD` produced by a command in this run and read back · `ASSUMPTION` a modelling choice I made (could be chosen differently) · `OPEN` not resolved by this run.

Files (all under `staged/`): `sagittarius_v2.py`, `verify_propagation.py`, `data/gaia_dr3_wow_field_plxoe5_plx2.csv` (Gaia input), `out/stars_in_box_arecibo2025.csv` (main output), `out/stars_in_box_arecibo2025_wide20x60.csv`, `out/stars_in_box_legacy.csv`, `out/original_50_corrected.csv`, `out/*.log`, `README-PATCH.md`.

---

## 1 · verdict in four lines

- FIELD · The repo's own scripts, re-run unmodified on the repo's own `target_stars_data.csv`, put the best star **0.359°** from the bullseye, not 0.002°. The 0.002° figure does not come from any file in the repo.
- FIELD · With corrected epochs, cos δ, and the published two-horn error boxes, there are **64 stars in the east-horn box and 61 in the west-horn box** (Gaia DR3, parallax > 2 mas, parallax/error > 5). **None** of them lies at 100–300 ly. The nearest is 370 ly (east) / 479 ly (west).
- FIELD · Rewinding to 1702 changes box membership by **one star out of 125**. Three centuries of proper motion is invisible at the Big Ear's ±20′ resolution. The "1702 reconstruction" is not what selects candidates; the error box and the priors are.
- REF · The competing explanation (Méndez et al. 2024, 2025) needs no star at all: a cold HI cloud brightened by a magnetar/SGR flare. That hypothesis is now also supported by a revised frequency (1420.726 MHz → −84 km/s heliocentric) that few nearby stars share.

---

## 2 · re-verification of Limen's audit (ground truth, re-checked)

| # | Audit claim | Re-check | Marker |
|---|---|---|---|
| 1 | README says 0.002°, `prime_candidates.csv` says 0.359° | `prime_candidates.csv` line 2: `distance_from_wow = 0.3592014…`. Re-running `reconstruct_1702.py` + `find_prime_candidate.py` reproduces 0.3592 to 14 decimal places (max diff 5.7e-14 deg). 0.002° not reproducible. **Confirmed.** | FIELD |
| 2 | 15.37 mas → 212 ly; README 284 ly; 1702 emission → 275 ly | 1000/15.3722 = 65.05 pc = **212.2 ly**. 284 ly ⇔ 11.48 mas (matches the "Parallax 11.48" in *Candidate Stars Table.md*, which is **not** Gaia's parallax for that source_id — Gaia DR3 live query returns 15.372). 1977.62 − 1702 = **275.6 ly** ⇔ 11.83 mas. **Confirmed**; see §5. | FIELD |
| 3 | Rewind should be 314 yr (J2016), and pmra needs /cos δ | Gaia live query: `ref_epoch = 2016.0` for all four IDs; field CSV has a single `ref_epoch` value, 2016.0. `reconstruct_1702.py` line 7: `2026 − 1702 = 324`; line 13 uses `pmra` raw. At δ = −27.28°, 1/cos δ = 1.125 (12.5%). **Confirmed.** | FIELD |
| 4 | 290.5° is the midpoint of the two horns (~289.3°/291.3°) | **Not supported.** No pair of published horn RAs has midpoint 290.5°. Big Ear J2000 horn RAs are 291.38°/292.09° (Ehman 1997) or 291.26°/291.98° (Méndez 2025). The closest match is the **B1950** positive-horn RA 19h22m24.64s = 290.60°, truncated to 19h22m = 290.5°. *Final Project.md* §2.1 quotes exactly those B1950 values. So the bullseye is most plausibly a B1950 RA applied to ICRS/J2000 Gaia data — a 0.76–0.88° frame error, not a midpoint. The rest of the audit point (one horn, not a midpoint; tens-of-arcminutes box) stands. | FIELD |

Other defects found while reproducing (not in the audit):

- FIELD · `find_prime_candidate.py` prints `int(row['source_id'])` from a float `iterrows()` row, which rounds 19-digit IDs. The repo's `prime_candidates.csv` and the README both list **…0416** as a second star; it is the same star as …0288 after float rounding. Live Gaia query for `6765857965600060416` returns **no row**. The "second candidate" does not exist.
- FIELD · `find_prime_candidate.py` line 24 prints `1000/parallax` as "light-years". That is parsecs. For …0288 it printed **65.1 "ly"** (= 65.1 pc = 212 ly).
- FIELD · The input sample was `TOP 50 … ORDER BY parallax DESC` inside a 2° circle, i.e. the 50 *nearest* stars; it spans 90–267 ly (`original_50_corrected.csv`). No star at 284 ly could have been in it.
- FIELD · …0288 is listed as "K-Type". Gaia DR3 gives `bp_rp = 3.13`, `teff_gspphot` empty, G = 16.10 at 65 pc → M_G ≈ 12.0. Those are mid-M-dwarf numbers, not K. (SIMBAD cross-check attempted; the CDS TAP endpoint returned 404 during this run — **not** verified independently. OPEN)
- FIELD · *Candidate Stars Table.md* "Full Astrophysical Metadata (Validated)" values (parallax 11.48/11.43/10.51/7.76, 1702 RA/Dec 290.501/−26.999 …) match no row of `target_stars_data.csv`, `stars_position_1702.csv`, or a live Gaia DR3 query. **Not reproducible from any repo input.** The git history shows this table replaced a prior table of obviously placeholder IDs (`…5000`, `…0123`) in commit `0f5a6b5`.

---

## 3 · what `sagittarius_v2.py` does differently

| Change | v1 | v2 | Marker |
|---|---|---|---|
| Epoch base | 2026 (hard-coded) | Gaia `ref_epoch` J2016.0, checked at load | FIELD |
| Rewind | 324 yr | 314 yr to 1702.0; also −38.4 yr to the 1977.62 detection epoch | FIELD |
| RA motion | `pmra` raw | `pmra / cos δ` | FIELD |
| Target | one point, RA 290.5 / Dec −27.0 | **both** horns, J2000, from Méndez 2025 Table 4 (`--horns legacy` gives Ehman 1997) | REF |
| Localization | distance to a point (flat, no cos δ) | membership in a ±5′ (RA) × ±20′ (Dec) box per horn; `--ra-half/--dec-half` to widen | ASSUMPTION |
| Output | top 3 by distance to point | every star in each box, ranked by a 0–35 prior score | ASSUMPTION |
| Sample | 50 nearest stars in 2° | all Gaia DR3 sources in a 1.8°×1.1° box with parallax > 2 mas and parallax/error > 5 (1 063 rows) | ASSUMPTION |
| IDs | float-rounded | int64 end to end | FIELD |

Box geometry · REF: Méndez 2025 §V assumes an 8′ beamwidth in RA and quotes ±3 s (= ±0.67′ at δ = −27°) pointing error; §IX keeps ±20′ in Dec "linked with the large beam size in declination". ASSUMPTION: I round the RA full width up to 10′. The task body's "10′×40′" is this box.

Prior score (max 35, ASSUMPTION throughout; it mirrors the 7-category/35-point matrix in *Candidate Ranking Matrix.md* using only columns Gaia actually supplies): location-in-box 0–5, light-travel window 100–300 ly = 5, spectral class K 5 / G 4 / M 2 / F 1 (Gaia `teff_gspphot`, else `bp_rp` colour bins), stability (variability flag, RUWE < 1.4, `non_single_star = 0`) 0–5, parallax S/N 3–5, G-mag 1–5, radial-velocity match to −84 km/s 0–5 (unknown = 2). Exoplanets and metallicity are **not** scored: no exoplanet catalogue was cross-matched and `mh_gspphot` is missing for most of the box stars. Weights are mine; change them and the ranking changes.

Propagation check · FIELD (`out/verify_propagation.log`): against astropy `apply_space_motion` (full rigorous propagation), v2's linear formula differs by ≤ 0.036″ for the v1 winner plus the five highest-proper-motion stars in the field; v1's formula differs by up to **4.35″** (for …0288). Both are far below the box size — which is the point of §4.3.

---

## 4 · results

### 4.1 Horn boxes (Méndez 2025 coordinates, epoch 1702) · FIELD (`out/run_arecibo2025.log`)

| Horn | Centre (J2000) | Stars in box | K | G | at 100–300 ly | with Gaia RV | nearest |
|---|---|---|---|---|---|---|---|
| positive / east | 19:25:02 −26:57:18 | **64** | 13 | 6 | **0** | 11 | 370 ly |
| negative / west | 19:27:55 −26:57:13 | **61** | 8 | 5 | **0** | 11 | 479 ly |

Direct ADQL count with **no quality cut at all** of Gaia sources with parallax 10.87–32.62 mas (100–300 ly) inside each ±5′×±20′ box at J2016: **0 and 0.** FIELD.

Top three per horn by prior score (full list in the CSV; `score_total` is the ASSUMPTION-weighted prior, not a probability):

| Horn | Rank | Gaia DR3 source_id | dist (ly) | emission yr | class | G | RV km/s | score |
|---|---|---|---|---|---|---|---|---|
| east | 1 | 6765995919952019456 | 1 367 | 610 | G | 12.63 | −89.6 | 25.8 |
| east | 2 | 6765984271999168512 | 1 067 | 911 | K | 15.34 | — | 24.9 |
| east | 3 | 6765775811466577024 | 1 395 | 582 | K | 13.97 | +67.7 | 24.0 |
| west | 1 | 6765794262646200960 | 1 544 | 434 | K | 15.34 | — | 25.8 |
| west | 2 | 6765793884688637824 | 1 044 | 933 | K | 15.37 | — | 24.3 |
| west | 3 | 6766186028082069376 | 1 437 | 541 | K | 15.94 | — | 24.1 |

Read this table as "the best-characterised stars that happen to sit in the beam", not as origin candidates: their light-travel times put any emission in the 400s–900s CE, which contradicts the project's 1702 framing. The ranking is dominated by the spectral-class and brightness priors because the distance prior scores every one of them identically (1 point).

### 4.2 The one star the −84 km/s constraint picks out · FIELD

Méndez 2025 (REF, §IX) note "at least three" Gaia stars in the proposed regions with radial velocity comparable to −84 km/s. In this run, inside the two boxes with Gaia RV within 15 km/s of −84: **9 (east) + 6 (west)**, all at ≥ 1 360 ly and most at > 6 000 ly. The nearest is east-box rank 1 above (1 367 ly, −89.6 ± 1.1 km/s). OPEN: whether a stellar-origin model wants the emitter at the HI rest frequency at all — a technological transmitter can be at any frequency, so RV is a weak prior; a natural HI cloud must be at −84 km/s.

### 4.3 Epoch does not matter · FIELD

Box membership at epoch 1702 vs epoch 1977.62: identical in the west box; the east box differs by **one star** (6765955478538130560, in at 1977, out at 1702 — it sits on the edge). Proper motions of ≤ 0.34″/yr × 314 yr ≤ 108″ ≈ 1.8′ against a 40′ tall box. The "1702 reconstruction" is methodologically sound as astrometry but does not discriminate between candidates at this localization. Any future version of this project should say so plainly.

### 4.4 Sensitivity: widen to ±10′×±30′ · FIELD (`out/run_wide.log`)

East 213 stars, **3** at 100–300 ly; west 194 stars, **1** at 100–300 ly. The four:

| Horn | source_id | dist (ly) | emission yr | class | G | RV | offset (ΔRA·cos δ, ΔDec) |
|---|---|---|---|---|---|---|---|
| east | 6765984508218291712 | 258 | 1720 | K (bp_rp 1.19) | 10.94 | −8.1 | −7.9′, +10.0′ |
| east | 6765766190738707968 | 284 | 1694 | M (bp_rp 2.37) | 14.25 | −30.3 | −1.6′, −21.0′ |
| east | 6765962277467140736 | 294 | 1684 | M (bp_rp 2.07) | 20.41 | — | −7.5′, −3.8′ |
| west | 6765805910597118080 | 154 | 1824 | M (bp_rp 3.12) | 14.92 | — | −6.5′, +5.2′ |

The first row (G = 10.9, K-colour, 258 ly, 12.1′ from the east-horn centre at J2016) is the strongest *stellar-origin-branch* object this run found, and it is **outside** the published ±5′ RA box. It was already in Jenna's original 50-star sample (row 47 of `target_stars_data.csv`) and ranks first in `original_50_corrected.csv` by separation from the east horn. Its RV (−8.1 km/s) does not match −84 km/s. ASSUMPTION: calling it "closest" depends on the box widening; OPEN: no exoplanet/activity data pulled.

### 4.5 The v1 "winner" · FIELD

Gaia DR3 6765857965600060288 at 1702: **27.0′ west and 18.0′ south of the east-horn centre; 65.5′ west of the west-horn centre.** Outside both boxes, including the widened one. It was the v1 winner only because v1's bullseye sat 0.76° west of the actual east horn. Corrected numbers: 212.2 ly, implied emission year **1765**, G = 16.10, bp_rp = 3.13 (M-dwarf colour), no Gaia RV.

### 4.6 Her original 50 stars, corrected · FIELD (`out/original_50_corrected.csv`)

Max position change from fixing epoch + cos δ: **5.2″** — invisible at box scale, which is why §4.3 holds. Within 20′ of either horn centre at 1702: **2** of 50 (6765984508218291712 at 12.7′ east-horn; 6765805910597118080 at 8.4′ west-horn).

---

## 5 · the distance story, reconciled (never blended)

| Figure | Where it comes from | Consistent with | Marker |
|---|---|---|---|
| **212.2 ly** (65.05 pc) | Gaia DR3 parallax 15.372 ± 0.048 mas for …0288 (317σ) | the Gaia input. Implies emission **1765**, not 1702. | FIELD |
| **284 ly** | README / Candidate Stars Table; ⇔ parallax 11.48 mas | nothing in the data. 11.48 mas is not Gaia's value for this source_id and matches no row of any repo CSV. **Not reproducible.** | FIELD |
| **275.6 ly** | 1977.62 − 1702.0 light-years; the project's framing applied backwards | the 1702 narrative only. ⇔ 11.83 mas; no star in either box has that parallax. | FIELD |

Statement for the README: the parallax distance (212 ly) is the only one tied to a measurement; 284 ly and 275 ly describe the *wanted* answer, not the star. If the project keeps …0288 at all, its emission year is 1765 ± 1 (parallax error contributes ± 0.7 ly). If the project keeps 1702, it needs a star at 275 ± ~10 ly inside a horn box — this run finds none in the ±5′×±20′ boxes and one (…291712, 258 ly, east, 12′ off-centre) in the widened box.

---

## 6 · positioning against Arecibo Wow! (the "cloud branch") · REF

- Méndez, A., Ortiz Ceballos, K., Zuluaga, J. I. (2024). *Arecibo Wow! I: An Astrophysical Explanation for the Wow! Signal.* arXiv:2408.08513 (v2, 2024-09-11), submitted to ApJ. Drift scans with Arecibo at 1420 MHz (Feb–May 2020) found narrowband (10 kHz) signals near the HI line "two orders of magnitude less intense" than Wow!, identified as small cold HI clouds; hypothesis: Wow! was "sudden brightening of the hydrogen line in these clouds triggered by a strong transient radiation source, such as a magnetar flare or a soft gamma repeater (SGR)", via maser-flare or Dicke superradiance; "proposes a new source of false positives in technosignature searches".
- Méndez, A., Ortiz Ceballos, K. N., Zuluaga, J. I., Palencia-Torres, K. D., Smith, A. J., Cardona Rodríguez, A., Socas-Navarro, H., Kipping, D., Hubbard-James, H.-S., Le, M., Rincón-Torres, A. (2025). *Arecibo Wow! II: Revised Properties of the Wow! Signal from Archival Ohio SETI Data.* arXiv:2508.10657 (2025-08-14), "to be submitted to ApJ". From re-transcribed Ohio SETI printouts (Aug 13–17 1977): positive/east horn **19:25:02 ± 3 s, −26:57:18 ± 20′**; negative/west horn **19:27:55 ± 3 s, −26:57:13 ± 20′** (J2000); frequency **1420.726 ± 0.005 MHz** (a filter-bank channel-order inversion plus a 2nd-LO correction) ⇒ V_hel = −84 ± 1 km/s, V_LSR = −74 ± 2 km/s; flux ≥ 256 ± 63 Jy; duration ≥ 73.4 s; source size ≤ 1.9′; "Wow2"/"Wow3" repeat signals in the same archive confirmed as compact HI clouds against HI4PI. Conclusion: "align with an astrophysical origin … maser flare or superradiance burst from small, cold HI clouds".
- Status · REF/OPEN: both are arXiv preprints as of this run; neither is listed as accepted. Cite them as preprints.

How this repo should sit next to them (proposed wording is in `README-PATCH.md`): Project Sagittarius is the **stellar-origin branch** — *if* the Wow! signal came from a star system, which stars were in the beam? The cloud branch needs no star, explains the narrow bandwidth, the single-horn detection, and (with the 2025 frequency) the odd velocity. The stellar branch's honest output is the two in-box lists in §4.1 plus the observation that nothing in either box is at 100–300 ly. Neither branch has a confirmed source.

Things the stellar branch inherits from Méndez 2025 whether it likes it or not: the bullseye moves 0.76° east; the RA error shrinks to ±3 s; the Dec error does not shrink; the two-horn ambiguity is permanent; and the ≤ 1.9′ source size is a beam-fit limit, not a localisation.

---

## 7 · reproduction receipts

```
$ git clone https://github.com/jennuhh/project-sagittarius   # HEAD 2c81652
$ uv venv --python 3.10 .venv && uv pip install numpy pandas astropy astroquery
  -> astropy 6.1.7, astroquery 0.4.11, pandas 2.3.3, numpy 2.2.6
$ python -I reconstruct_1702.py && python -I find_prime_candidate.py   # repo scripts, unmodified
  1. STAR ID: 6765857965600060416   Distance from Bullseye in 1702: 0.3592 degrees   Estimated Distance: 65.1 light-years
$ Gaia ADQL: source_id IN (…0288, …0416, …4736, …1664)  -> 3 rows; …0416 absent; ref_epoch 2016.0 ×3
$ Gaia ADQL field box ra 290.6–292.4, dec −27.5–−26.4, plx>2, plx/err>5 -> 1063 rows (88 876 sources unfiltered in the 290.9–292.4 slice)
$ python sagittarius_v2.py --gaia data/gaia_dr3_wow_field_plxoe5_plx2.csv --out out
  dt = -314.00 yr (v1 used -324); east 64 / west 61 in box; 100-300 ly: 0 / 0
  v1 'winner' …0288: 212.2 ly, emission 1765; offset from east horn @1702 = -27.0', -18.0' -> outside box
$ python sagittarius_v2.py … --ra-half 10 --dec-half 30 --tag _wide20x60   -> east 213 (3 at 100-300 ly), west 194 (1)
$ python sagittarius_v2.py … --horns legacy   -> east 74 / west 51 in box; 100-300 ly: 0 / 0
$ python verify_propagation.py data/…csv   -> max |v2 − astropy| 0.036", max |v1 − astropy| 4.352"
md5  d68e6e71d4895756848d8648be7739da  out/stars_in_box_arecibo2025.csv
md5  6ec1cf7648bca83e80f764256cd3c57e  data/gaia_dr3_wow_field_plxoe5_plx2.csv
```

Failures during the run: SIMBAD TAP (`simbad.cds.unistra.fr/simbad/sim-tap/capabilities`) returned 404 twice — spectral types were therefore **not** cross-checked against SIMBAD. astropy emitted an `ErfaWarning: dubious year` for epoch 1702 (expected for pre-1960 TAI–UTC; harmless at this precision).

---

## 8 · open items (not done here, not claimed)

- OPEN · Exoplanet and activity cross-match for the four widened-box 100–300 ly stars and the in-box lists (NASA Exoplanet Archive / TESS).
- OPEN · Whether to keep a 100–300 ly prior at all: no published constraint ties Wow! to that range; it is the project's assumption.
- OPEN · Dec refinement: Méndez 2025 say they "have not yet refined the pointing declination". If a later paper narrows ±20′, re-run with `--dec-half`.
- OPEN · Bayesian ranking (proper priors × box likelihood) instead of the additive 0–35 score. The additive matrix is kept because it is hers and it is transparent.
- OPEN · GitHub side: nothing changed. All edits are proposals in `README-PATCH.md`.
