"""
Project Sagittarius -- Stage 2: propagate stellar positions to the detection epoch.

WHY 38.4 YEARS AND NOT 324:

A star's APPARENT position at time t already IS its physical position at the
emission time (t - light_travel_time). The sky is a time machine by default;
you do not correct for light travel, you read it off.

Consequence: the apparent position of a star in August 1977 equals its
physical position around 1702 for a star at ~275 ly. They are the same point.
The former 324-year rewind (2026 -> 1702) therefore applied the light-travel
correction TWICE: once by reading the 1977 sky (automatic), and once more by
hand, landing on the apparent position of 1702 (physical ~1427).

The correct operation is to propagate each Gaia DR3 catalogue position
(reference epoch J2016.0) back to the detection date, August 15 1977
(1977.62). This lands on the 1977 apparent sky = the physical ~1702 star,
which is what the light-travel framing of the project always meant.

Propagation details:
  - Gaia's `pmra` is mu_alpha* (already includes the cos(dec) factor), so a
    change in the RA coordinate itself requires dividing by cos(dec).
  - Drift over the old 324-year rewind is still printed per star so the
    magnitude of the removed double-count stays visible and auditable.
"""
import csv
import math

# J2016.0 (Gaia DR3 reference epoch) -> August 15.62, 1977 (02:16 UTC Aug 16 EST)
YEARS_TO_PROPAGATE = 2016.0 - 1977.62   # = 38.38 years
OLD_REWIND_YEARS = 2026 - 1702          # 324, kept only for the comparison printout

IN_FILE = "target_stars_data.csv"
OUT_FILE = "stars_position_1977.csv"


def propagate(row: dict) -> dict:
    dec = float(row["dec"])
    cos_dec = math.cos(math.radians(dec))
    pmra = float(row["pmra"])       # mas/yr, mu_alpha* (cos dec included)
    pmdec = float(row["pmdec"])     # mas/yr

    ra_1977 = float(row["ra"]) - (pmra / cos_dec) / 3_600_000.0 * YEARS_TO_PROPAGATE
    dec_1977 = dec - pmdec / 3_600_000.0 * YEARS_TO_PROPAGATE
    drift_1977 = math.hypot(pmra / cos_dec, pmdec) * YEARS_TO_PROPAGATE / 1000.0  # arcsec
    drift_324 = math.hypot(pmra / cos_dec, pmdec) * OLD_REWIND_YEARS / 1000.0     # arcsec
    return {
        **row,
        "ra_1977": f"{ra_1977:.8f}",
        "dec_1977": f"{dec_1977:.8f}",
        "drift_arcsec": f"{drift_1977:.4f}",
        "drift_324yr_arcsec_for_comparison": f"{drift_324:.4f}",
    }


def main() -> None:
    with open(IN_FILE) as f:
        rows = list(csv.DictReader(f))

    out_rows = [propagate(r) for r in rows]
    fieldnames = list(out_rows[0].keys())
    with open(OUT_FILE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(out_rows)

    fastest = max(out_rows, key=lambda r: float(r["drift_arcsec"]))
    print(f"Propagated {len(out_rows)} stars {YEARS_TO_PROPAGATE:.2f} yr "
          f"(J2016.0 -> Aug 1977) -> {OUT_FILE}")
    print(f"Fastest mover: {fastest['source_id']}: "
          f"{float(fastest['drift_arcsec']):.2f} arcsec over 38.4 yr "
          f"vs {float(fastest['drift_324yr_arcsec_for_comparison']):.2f} arcsec "
          f"over the removed 324-yr double-count.")
    print("Note: the 38.4-yr apparent position IS the physical ~1702 position "
          "for a ~275 ly star; light travel is read off the sky, not rewound twice.")


if __name__ == "__main__":
    main()
