"""Download SPHEREx QR3 spectral-image cutouts of one sky field from NASA/IPAC IRSA.

Usage:
    python scripts/download_cutouts.py --ra 253.125 --dec -34.229 --size 0.25 \
        --mjd-min 61260 --mjd-max 61280 --out data/cutouts/pilot

The script queries IRSA's Simple Image Access (SIA) service for SPHEREx images that
contain the field centre, keeps the detector images (bandpass names starting
"SPHEREx-D"), optionally restricts them to an MJD window, and saves one FITS cutout
per image. Each cutout keeps the multi-extension structure the pipeline expects
(IMAGE, FLAGS, VARIANCE, ZODI, PSF/EPSF, WCS-WAVE). A 0.25 deg cutout is about 4 MB.
"""
import argparse
import csv
import io
import os
import sys
import time
import urllib.parse
import urllib.request

SIA = "https://irsa.ipac.caltech.edu/SIA"


def query(ra, dec):
    params = {"POS": f"CIRCLE {ra} {dec} 0.01", "RESPONSEFORMAT": "CSV", "FACILITY": "SPHEREx"}
    url = SIA + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=120) as r:
        text = r.read().decode()
    rows = list(csv.DictReader(io.StringIO(text)))
    return [row for row in rows if row.get("energy_bandpassname", "").startswith("SPHEREx-D")]


def mjd_of(row):
    for key in ("t_min", "t_midpoint", "date_obs_mjd"):
        if row.get(key):
            try:
                return float(row[key])
            except ValueError:
                pass
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ra", type=float, required=True)
    ap.add_argument("--dec", type=float, required=True)
    ap.add_argument("--size", type=float, default=0.25, help="cutout size in degrees")
    ap.add_argument("--mjd-min", type=float, default=None)
    ap.add_argument("--mjd-max", type=float, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=None, help="download at most this many images")
    a = ap.parse_args()

    rows = query(a.ra, a.dec)
    if a.mjd_min is not None or a.mjd_max is not None:
        lo = a.mjd_min if a.mjd_min is not None else -1e9
        hi = a.mjd_max if a.mjd_max is not None else 1e9
        rows = [r for r in rows if (m := mjd_of(r)) is not None and lo <= m <= hi]
    rows = rows[: a.limit] if a.limit else rows
    print(f"{len(rows)} SPHEREx images to download", file=sys.stderr)

    os.makedirs(a.out, exist_ok=True)
    for i, row in enumerate(rows):
        name = os.path.basename(urllib.parse.urlparse(row["access_url"]).path) or f"img_{i:04d}.fits"
        dest = os.path.join(a.out, f"{i:04d}_{name}")
        if os.path.exists(dest):
            continue
        url = f"{row['access_url']}?center={a.ra},{a.dec}&size={a.size}deg"
        for attempt in range(3):
            try:
                tmp = dest + ".part"
                urllib.request.urlretrieve(url, tmp)
                os.replace(tmp, dest)
                break
            except Exception as exc:  # network hiccups: retry
                print(f"retry {attempt + 1} for {name}: {exc}", file=sys.stderr)
                time.sleep(5)
        print(f"[{i + 1}/{len(rows)}] {dest}", file=sys.stderr)


if __name__ == "__main__":
    main()
