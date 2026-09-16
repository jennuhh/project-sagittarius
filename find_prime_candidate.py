"""
Project Sagittarius -- Stage 3: rank propagated stars against the Wow! error box.

Frame: everything is J2000/ICRS (Gaia DR3 astrometry is ICRS). The horn
positions are Ehman's published J2000 values; the old script used values
matching the B1950 epoch unconverted, a 0.785 deg frame mismatch at the
Gaia end -- about 26x larger than any proper-motion correction applied.

Scoring: spherical separation (the old planar sqrt(dRA^2 + dDec^2) ran
~12% high at dec -27 because it omitted the cos(dec) factor on RA).
Each star is scored against its NEAREST horn, since the signal entered
one horn or the other but not both (Ehman 1977 ambiguity).

Distances: parallax (mas) -> parsec (1000/plx) -> light-years (x3.26156).
The old print labelled the parsec value "light-years"; both are now shown
with correct labels.

The declination uncertainty on the signal is +/- 20 arcmin (0.333 deg) and
RA +/- 10 s of time (~0.042 deg): the error box is ~93x larger than the
largest 38.4-year proper-motion correction in this pool. So this ranking
identifies which stars sit inside the error box, NOT a single origin.
"""
import csv
import math

POS_HORN = (291.3792, -26.95)   # 19h25m31s,  -26d57m  (J2000)
NEG_HORN = (292.0917, -26.95)   # 19h28m22s,  -26d57m  (J2000)
LY_PER_PC = 3.26156

IN_FILE = "stars_position_1977.csv"
OUT_FILE = "prime_candidates.csv"


def spherical_sep_deg(ra1, dec1, ra2, dec2):
    """Great-circle separation in degrees."""
    ra1, dec1, ra2, dec2 = map(math.radians, (ra1, dec1, ra2, dec2))
    hav = (math.sin((dec2 - dec1) / 2) ** 2 +
           math.cos(dec1) * math.cos(dec2) * math.sin((ra2 - ra1) / 2) ** 2)
    return math.degrees(2 * math.asin(math.sqrt(hav)))


def score(row: dict) -> dict:
    ra, dec = float(row["ra_1977"]), float(row["dec_1977"])
    d_pos = spherical_sep_deg(ra, dec, *POS_HORN)
    d_neg = spherical_sep_deg(ra, dec, *NEG_HORN)
    horn, d_min = ("positive", d_pos) if d_pos <= d_neg else ("negative", d_neg)

    parallax = float(row["parallax"])
    d_pc = 1000.0 / parallax
    return {
        **row,
        "nearest_horn": horn,
        "sep_positive_horn_deg": f"{d_pos:.4f}",
        "sep_negative_horn_deg": f"{d_neg:.4f}",
        "distance_from_wow_deg": f"{d_min:.4f}",
        "distance_pc": f"{d_pc:.2f}",
        "distance_ly": f"{d_pc * LY_PER_PC:.1f}",
    }


def main() -> None:
    with open(IN_FILE) as f:
        rows = list(csv.DictReader(f))

    scored = sorted((score(r) for r in rows),
                    key=lambda r: float(r["distance_from_wow_deg"]))
    fieldnames = list(scored[0].keys())
    with open(OUT_FILE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(scored)

    in_box = [r for r in scored if float(r["distance_from_wow_deg"]) <= 0.35]
    print(f"Ranked {len(scored)} stars against the Wow! horns -> {OUT_FILE}")
    print(f"Stars within 0.35 deg of a horn: {len(in_box)} "
          f"({sum(1 for r in in_box if r['nearest_horn'] == 'positive')} positive / "
          f"{sum(1 for r in in_box if r['nearest_horn'] == 'negative')} negative)")
    print("\nTop 10 by separation from nearest horn:")
    for i, r in enumerate(scored[:10], 1):
        print(f"{i:2}. {r['source_id']}  {r['nearest_horn']:<8} "
              f"sep {float(r['distance_from_wow_deg']):.3f} deg  "
              f"G={float(r['phot_g_mean_mag']):.2f}  "
              f"{r['distance_ly']} ly  bp_rp={r['bp_rp'] or 'n/a'}")
    print("\nRemember: the +/-20 arcmin declination error box dwarfs these "
          "separations; this is a ranked error-box membership list, not a "
          "single-origin identification.")


if __name__ == "__main__":
    main()
