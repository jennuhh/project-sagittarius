#!/usr/bin/env python3
"""
sagittarius_v2.py — honest re-run of the Project Sagittarius reverse-mapping pipeline.

What changed vs. reconstruct_1702.py / find_prime_candidate.py (v1):

  1. EPOCH.  Gaia DR3 astrometry is referenced to J2016.0 (ref_epoch column), not
     "now".  Rewinding to 1702.0 is therefore 314.0 yr, not 2026-1702 = 324 yr.
     Both 1702.0 (the project's framing) and 1977.62 (the Big Ear detection epoch —
     the epoch at which a star actually had to sit inside the beam) are computed.
  2. cos(dec).  Gaia `pmra` is mu_alpha* = mu_alpha * cos(dec).  True change in RA
     is pmra / cos(dec).  At dec = -27 deg that is an 12% correction v1 omitted.
  3. HORNS.  Big Ear had two feed horns ~3 min of RA apart; the signal entered ONE of
     them and nobody knows which.  v1 used a single "bullseye" at RA 290.5 deg, which
     is neither horn (see RE-RUN-REPORT.md).  v2 evaluates BOTH horn solutions.
  4. ERROR BOX.  Localization is a box, not a point: ~8-10 arcmin in RA (beam HPBW +
     +/-3 s pointing) by +/-20 arcmin in dec.  Arcsecond "matching" is meaningless at
     this resolution.  v2 reports every star INSIDE each box, ranked by a prior score.
  5. SAMPLE.  v1 took the 50 nearest stars (ORDER BY parallax DESC, TOP 50) in a 2 deg
     circle, which capped the sample at ~266 ly and excluded every star at the
     README's quoted 284 ly.  v2 uses a flat box query (parallax_over_error > 5,
     parallax > 2 mas => d < 500 pc) saved in data/gaia_dr3_wow_field_plxoe5_plx2.csv.
  6. DISTANCE UNITS.  v1 printed 1000/parallax as "light-years"; that is parsecs.
     v2 reports pc and ly separately and the implied emission year.
  7. SOURCE_ID.  v1 printed int(row['source_id']) from an iterrows() float row, which
     silently rounds 19-digit IDs (…0288 -> …0416).  v2 keeps IDs as int64/str.

Horn coordinates (J2000) are taken from Arecibo Wow! II (Mendez et al. 2025,
arXiv:2508.10657, Table 4).  The pre-2025 Ehman (1997/98) values are available with
--horns legacy.

Usage:
    python sagittarius_v2.py --gaia data/gaia_dr3_wow_field_plxoe5_plx2.csv --out out/
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------------
GAIA_REF_EPOCH = 2016.0          # Gaia DR3 ref_epoch (checked: unique value in the field CSV)
EPOCH_1702 = 1702.0              # the project's "transmission era" framing
EPOCH_WOW = 1977.6205            # 1977 Aug 16 03:16 UTC as a decimal year (detection epoch)
PC_TO_LY = 3.2615638             # IAU: 1 pc = 3.2616 ly
MAS_PER_DEG = 3_600_000.0

# Horn solutions.  RA in sexagesimal hours, Dec in sexagesimal degrees, J2000.
HORN_SETS = {
    # Arecibo Wow! II, Mendez et al. 2025 (arXiv:2508.10657) Table 4.
    "arecibo2025": {
        "positive_east": ("19:25:02", "-26:57:18", 3.0, 20.0),   # ra, dec, ra_err_s, dec_err_arcmin
        "negative_west": ("19:27:55", "-26:57:13", 3.0, 20.0),
    },
    # Ehman 1997/98 values as tabulated in the same Table 4 ("Previous Values").
    "legacy": {
        "positive_east": ("19:25:31", "-26:57:00", 10.0, 20.0),
        "negative_west": ("19:28:22", "-26:57:00", 10.0, 20.0),
    },
}

# Error-box half-widths.  RA: 8 arcmin HPBW (Arecibo Wow! II, Sec. V "assuming a
# beamwidth of 8 arcminutes in the right ascension") plus the pointing error, rounded
# up to a 10 arcmin full width.  Dec: +/-20 arcmin (unchanged since 1977; AW2 Sec. IX).
BOX_HALF_RA_ARCMIN = 5.0
BOX_HALF_DEC_ARCMIN = 20.0

# Arecibo Wow! II heliocentric radial velocity implied by 1420.726 MHz if the emitter
# was at the HI rest frequency: -84 +/- 1 km/s.  Used ONLY as a bonus prior.
WOW_VHEL_KMS = -84.0


# ----------------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------------
def hms_to_deg(s: str) -> float:
    h, m, sec = (float(x) for x in s.split(":"))
    return 15.0 * (h + m / 60.0 + sec / 3600.0)


def dms_to_deg(s: str) -> float:
    sign = -1.0 if s.strip().startswith("-") else 1.0
    d, m, sec = (float(x) for x in s.strip().lstrip("+-").split(":"))
    return sign * (d + m / 60.0 + sec / 3600.0)


def propagate(df: pd.DataFrame, target_epoch: float) -> tuple[pd.Series, pd.Series]:
    """Linear proper-motion propagation from GAIA_REF_EPOCH to target_epoch.

    pmra is mu_alpha*cos(dec)  -> dRA = pmra / cos(dec) * dt
    pmdec is mu_delta          -> dDec = pmdec * dt
    Perspective acceleration and radial-velocity foreshortening are ignored; for
    314 yr and |pm| < ~1 arcsec/yr the neglected term is << 1 arcsec, i.e. far below
    the 10x40 arcmin box.  (Cross-checked against astropy apply_space_motion in
    verify_propagation.py.)
    """
    dt = target_epoch - GAIA_REF_EPOCH            # negative when rewinding
    cosd = np.cos(np.deg2rad(df["dec"]))
    ra = df["ra"] + (df["pmra"] / cosd) * dt / MAS_PER_DEG
    dec = df["dec"] + df["pmdec"] * dt / MAS_PER_DEG
    return ra, dec


def box_offsets(ra, dec, horn_ra, horn_dec):
    """Offsets from the horn centre in arcmin: (dRA*cos(dec_horn), dDec)."""
    cosd = math.cos(math.radians(horn_dec))
    d_ra = (ra - horn_ra) * cosd * 60.0
    d_dec = (dec - horn_dec) * 60.0
    return d_ra, d_dec


# ----------------------------------------------------------------------------------
# Prior score (0-5 per category, max 35 — mirrors the 7-category / 35-point matrix in
# Candidate Ranking Matrix.md, with categories that can actually be evaluated from
# Gaia DR3 columns).  Every weight here is an ASSUMPTION, not a measurement.
# ----------------------------------------------------------------------------------
def spectral_class(row) -> str:
    t = row.get("teff_gspphot")
    if pd.notna(t):
        if t >= 7500: return "A+"
        if t >= 6000: return "F"
        if t >= 5300: return "G"
        if t >= 3900: return "K"
        return "M"
    c = row.get("bp_rp")
    if pd.notna(c):                     # rough main-sequence colour bins (Pecaut & Mamajek style)
        if c < 0.30: return "A+"
        if c < 0.78: return "F"
        if c < 0.98: return "G"
        if c < 1.84: return "K"
        return "M"
    return "?"


def score_row(row, d_ra, d_dec) -> dict:
    s = {}
    # Location: 5 at box centre, falling to 3 at the box edge (membership already binary).
    frac = max(abs(d_ra) / BOX_HALF_RA_ARCMIN, abs(d_dec) / BOX_HALF_DEC_ARCMIN)
    s["loc"] = round(5 - 2 * min(frac, 1.0), 2)
    # Distance / light-travel window: emission 1677-1877 (100-300 ly) scores 5.
    ly = row["dist_ly"]
    if 100 <= ly <= 300: s["dist"] = 5
    elif 50 <= ly < 100 or 300 < ly <= 500: s["dist"] = 3
    else: s["dist"] = 1
    # Spectral type: K preferred (long-lived, quiet), then G.
    s["spec"] = {"K": 5, "G": 4, "M": 2, "F": 1, "A+": 0, "?": 1}[row["spec_class"]]
    # Stability: variability flag + astrometric single-star cleanliness.
    flag = row.get("phot_variable_flag", "NOT_AVAILABLE")
    st = 0 if flag == "VARIABLE" else (5 if flag == "CONSTANT" else 3)
    if (pd.notna(row.get("ruwe")) and row["ruwe"] < 1.4) and (row.get("non_single_star", 0) == 0):
        st = min(5, st + 2)
    s["stab"] = st
    # Astrometric quality (parallax S/N) — drives how trustworthy the distance is.
    poe = row["parallax_over_error"]
    s["astrom"] = 5 if poe >= 20 else 4 if poe >= 10 else 3
    # Brightness (G mag): brighter = better characterised / easier follow-up.
    g = row["phot_g_mean_mag"]
    s["bright"] = 5 if g < 12 else 4 if g < 14 else 3 if g < 16 else 2 if g < 18 else 1
    # Radial-velocity match to the AW2 implied -84 km/s (bonus-only prior).
    rv = row.get("radial_velocity")
    if pd.isna(rv): s["rv"] = 2          # unknown: neutral
    else:
        dv = abs(rv - WOW_VHEL_KMS)
        s["rv"] = 5 if dv <= 5 else 3 if dv <= 15 else 0
    s["total"] = round(sum(s.values()), 2)
    return s


# ----------------------------------------------------------------------------------
def main(argv=None):
    global BOX_HALF_RA_ARCMIN, BOX_HALF_DEC_ARCMIN
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gaia", required=True, help="Gaia DR3 field CSV (see docstring)")
    ap.add_argument("--out", default="out", help="output directory")
    ap.add_argument("--horns", default="arecibo2025", choices=sorted(HORN_SETS))
    ap.add_argument("--epoch", type=float, default=EPOCH_1702, help="rewind target epoch (default 1702.0)")
    ap.add_argument("--ra-half", type=float, default=BOX_HALF_RA_ARCMIN, help="RA half-width of the box in arcmin (default 5)")
    ap.add_argument("--dec-half", type=float, default=BOX_HALF_DEC_ARCMIN, help="Dec half-width of the box in arcmin (default 20)")
    ap.add_argument("--tag", default="", help="suffix for the output filename")
    args = ap.parse_args(argv)
    BOX_HALF_RA_ARCMIN, BOX_HALF_DEC_ARCMIN = args.ra_half, args.dec_half

    df = pd.read_csv(args.gaia, dtype={"source_id": "int64"})
    if "ref_epoch" in df:
        eps = df["ref_epoch"].dropna().unique()
        if not np.allclose(eps, GAIA_REF_EPOCH):
            sys.exit(f"ref_epoch mismatch: {eps}")
    dt = args.epoch - GAIA_REF_EPOCH
    print(f"[v2] Gaia ref_epoch {GAIA_REF_EPOCH} -> target {args.epoch}: dt = {dt:+.2f} yr  (v1 used -324)")
    print(f"[v2] detection epoch {EPOCH_WOW}: dt = {EPOCH_WOW - GAIA_REF_EPOCH:+.2f} yr")
    print(f"[v2] horn set: {args.horns}; box = +/-{BOX_HALF_RA_ARCMIN:.0f}' RA x +/-{BOX_HALF_DEC_ARCMIN:.0f}' Dec")

    # Distances and implied emission year (light-travel time back from 1977.62).
    df["dist_pc"] = 1000.0 / df["parallax"]
    df["dist_ly"] = df["dist_pc"] * PC_TO_LY
    df["emission_year"] = EPOCH_WOW - df["dist_ly"]
    df["spec_class"] = df.apply(spectral_class, axis=1)

    # Positions at the requested epoch (1702) and at the detection epoch (1977.62).
    df["ra_1702"], df["dec_1702"] = propagate(df, args.epoch)
    df["ra_1977"], df["dec_1977"] = propagate(df, EPOCH_WOW)
    df["drift_1702_arcsec"] = np.hypot(df["pmra"], df["pmdec"]) * abs(dt) / 1000.0
    # What v1 would have computed (324 yr, no cos dec) — kept so the diff is auditable.
    df["ra_1702_v1"] = df["ra"] - df["pmra"] / MAS_PER_DEG * 324
    df["dec_1702_v1"] = df["dec"] - df["pmdec"] / MAS_PER_DEG * 324

    os.makedirs(args.out, exist_ok=True)
    results = []
    for horn, (ra_s, dec_s, ra_err_s, dec_err_m) in HORN_SETS[args.horns].items():
        hra, hdec = hms_to_deg(ra_s), dms_to_deg(dec_s)
        print(f"\n=== {horn} horn: RA {ra_s} ({hra:.4f} deg) +/-{ra_err_s:.0f}s, Dec {dec_s} ({hdec:.4f} deg) +/-{dec_err_m:.0f}'")
        for epoch_tag, (rac, decc) in {"1702": ("ra_1702", "dec_1702"), "1977": ("ra_1977", "dec_1977")}.items():
            d_ra, d_dec = box_offsets(df[rac], df[decc], hra, hdec)
            inside = (d_ra.abs() <= BOX_HALF_RA_ARCMIN) & (d_dec.abs() <= BOX_HALF_DEC_ARCMIN)
            sub = df[inside].copy()
            sub["horn"] = horn
            sub["epoch_used"] = epoch_tag
            sub["dra_arcmin"] = d_ra[inside].round(3)
            sub["ddec_arcmin"] = d_dec[inside].round(3)
            scores = sub.apply(lambda r: score_row(r, r["dra_arcmin"], r["ddec_arcmin"]), axis=1, result_type="expand")
            sub = pd.concat([sub, scores.add_prefix("score_")], axis=1)
            sub = sub.sort_values(["score_total", "parallax_over_error"], ascending=[False, False])
            sub.insert(0, "rank", range(1, len(sub) + 1))
            results.append(sub)
            n_var = int((sub["phot_variable_flag"] == "VARIABLE").sum())
            print(f"  epoch {epoch_tag}: {len(sub):3d} stars inside box  "
                  f"(K-type {int((sub.spec_class=='K').sum())}, G-type {int((sub.spec_class=='G').sum())}, "
                  f"100-300 ly {int(sub.dist_ly.between(100,300).sum())}, with RV {int(sub.radial_velocity.notna().sum())}, variable {n_var})")
            if epoch_tag == "1702":
                cols = ["rank", "source_id", "dist_ly", "emission_year", "spec_class", "phot_g_mean_mag",
                        "radial_velocity", "dra_arcmin", "ddec_arcmin", "score_total"]
                with pd.option_context("display.width", 200, "display.max_columns", 20):
                    print(sub[cols].head(10).to_string(index=False, float_format=lambda x: f"{x:.2f}"))

    out = pd.concat(results, ignore_index=True)
    # column order: identity, membership, scores, then raw Gaia
    lead = ["rank", "horn", "epoch_used", "source_id", "dra_arcmin", "ddec_arcmin", "score_total",
            "score_loc", "score_dist", "score_spec", "score_stab", "score_astrom", "score_bright", "score_rv",
            "spec_class", "dist_pc", "dist_ly", "emission_year", "drift_1702_arcsec",
            "ra_1702", "dec_1702", "ra_1977", "dec_1977", "ra_1702_v1", "dec_1702_v1"]
    rest = [c for c in out.columns if c not in lead]
    out = out[lead + rest]
    path = os.path.join(args.out, f"stars_in_box_{args.horns}{args.tag}.csv")
    out.to_csv(path, index=False, float_format="%.6f")
    print(f"\n[v2] wrote {path}: {len(out)} rows ({out[['horn','epoch_used']].value_counts().to_dict()})")

    # Where did the v1 "winner" land?
    v1_id = 6765857965600060288
    if (df.source_id == v1_id).any():
        r = df[df.source_id == v1_id].iloc[0]
        print(f"\n[v2] v1 'winner' {v1_id}: parallax {r.parallax:.3f} mas -> {r.dist_pc:.1f} pc = {r.dist_ly:.1f} ly, "
              f"emission year {r.emission_year:.0f}; G={r.phot_g_mean_mag:.2f}; class {r.spec_class}")
        for horn, (ra_s, dec_s, *_r) in HORN_SETS[args.horns].items():
            d_ra, d_dec = box_offsets(r.ra_1702, r.dec_1702, hms_to_deg(ra_s), dms_to_deg(dec_s))
            print(f"      offset from {horn} horn @1702: dRA*cos = {d_ra:+.1f}', dDec = {d_dec:+.1f}'  "
                  f"-> {'INSIDE' if abs(d_ra)<=BOX_HALF_RA_ARCMIN and abs(d_dec)<=BOX_HALF_DEC_ARCMIN else 'outside'} box")
    return out


if __name__ == "__main__":
    main()
