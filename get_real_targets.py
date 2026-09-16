"""
Project Sagittarius -- Stage 1: fetch the Gaia DR3 pool around the Wow! position.

Coordinate frame (verified against Big Ear 30th Anniversary Report / Wikipedia):
  J2000 (ICRS-aligned) horn positions from Ehman's published values:
    POSITIVE horn: RA 19h25m31s +/- 10s  ->  291.3792 deg
    NEGATIVE horn: RA 19h28m22s +/- 10s  ->  292.0917 deg
    Declination:  -26d57m +/- 20m        ->  -26.95 deg
  Both horns are covered by a 1.0 deg circle centered on their midpoint.

Selection:
  - parallax 5..50 mas  (~65 to ~650 ly)
  - parallax_over_error > 10 (robust distances)
  - ruwe < 1.4 (well-behaved astrometric solutions)
  - NO artificial row cap: every source meeting the criteria is kept
    (the old TOP 50 ... ORDER BY parallax DESC kept the 50 nearest-to-Earth
    sources out of ~1,270 in the pool -- a selection bias, not a sample).

No astroquery dependency: plain urllib against the ESA Gaia TAP sync endpoint.
"""
import csv
import time
import urllib.parse
import urllib.request

TAP_URL = "https://gea.esac.esa.int/tap-server/tap/sync"

POS_HORN = (291.3792, -26.95)
NEG_HORN = (292.0917, -26.95)
MID = ((POS_HORN[0] + NEG_HORN[0]) / 2, POS_HORN[1])
RADIUS_DEG = 1.0

QUERY = f"""
SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec,
       ruwe, phot_g_mean_mag, bp_rp, radial_velocity
FROM gaiadr3.gaia_source
WHERE 1 = CONTAINS(POINT('ICRS', ra, dec),
                   CIRCLE('ICRS', {MID[0]:.4f}, {MID[1]:.4f}, {RADIUS_DEG}))
  AND parallax BETWEEN 5 AND 50
  AND parallax_over_error > 10
  AND ruwe < 1.4
"""

COLUMNS = ["source_id", "ra", "dec", "parallax", "parallax_error", "pmra",
           "pmdec", "ruwe", "phot_g_mean_mag", "bp_rp", "radial_velocity"]


def fetch_tap(query: str, retries: int = 3) -> str:
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query,
    }).encode()
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(TAP_URL, data=data,
                                         headers={"User-Agent": "project-sagittarius/1.0"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                return resp.read().decode("utf-8")
        except Exception as e:  # noqa: BLE001 - retry any transport failure
            last_err = e
            print(f"  attempt {attempt} failed: {e}")
            time.sleep(5 * attempt)
    raise RuntimeError(f"Gaia TAP query failed after {retries} attempts: {last_err}")


def main() -> None:
    print(f"Fetching Gaia DR3 pool: circle {MID[0]:.4f}, {MID[1]:.4f} r={RADIUS_DEG} deg")
    print("Cuts: parallax 5-50 mas, parallax_over_error > 10, ruwe < 1.4, no row cap")
    body = fetch_tap(QUERY)
    lines = body.strip().splitlines()
    if len(lines) < 2:
        raise RuntimeError("TAP returned no rows: " + body[:500])
    rows = list(csv.reader(lines))
    header, data = rows[0], rows[1:]
    assert header == COLUMNS, f"unexpected TAP header: {header}"
    with open("target_stars_data.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows(data)
    print(f"Saved {len(data)} sources -> target_stars_data.csv")


if __name__ == "__main__":
    main()
