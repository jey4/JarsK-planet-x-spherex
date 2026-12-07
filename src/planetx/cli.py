"""Command line interface: `planetx demo`, `planetx download`, `planetx search`."""
import argparse
import glob
import os
import sys
import time

import numpy as np


def cmd_demo(a):
    from .pipeline import Stacker
    from .synthetic import synthetic_field
    from .tree_stack import TreeStacker
    S, W, OFFf, mjd, truth = synthetic_field(n=a.size, n_frames=a.frames, n_trials=a.trials, seed=a.seed)
    t0 = time.time(); best_bf, _, _ = Stacker(S, W, OFFf, 2).search(); t_bf = time.time() - t0
    t0 = time.time(); best_tr, besti = TreeStacker(S, W, OFFf, 2, mjd=mjd).search(); t_tr = time.time() - t0
    y, x = np.unravel_index(np.argmax(best_tr), best_tr.shape)
    print(f"synthetic field {a.size}x{a.size}, {a.frames} frames, {a.trials} trial tracks")
    print(f"brute force {t_bf:.2f} s, tree {t_tr:.2f} s, max |difference| {np.abs(best_tr - best_bf).max():.2e}")
    print(f"brightest detection at x={x}, y={y}, SNR={best_tr[y, x]:.1f}, trial {besti[y, x]}; injected at x={truth['x']}, y={truth['y']}, trial {truth['trial']}")


def cmd_download(a):
    here = os.path.dirname(os.path.abspath(__file__))
    script = os.path.join(here, "..", "..", "scripts", "download_cutouts.py")
    args = [sys.executable, script, "--ra", str(a.ra), "--dec", str(a.dec), "--size", str(a.size), "--out", a.out]
    if a.mjd_min is not None: args += ["--mjd-min", str(a.mjd_min)]
    if a.mjd_max is not None: args += ["--mjd-max", str(a.mjd_max)]
    os.execv(sys.executable, args)


def cmd_search(a):
    import pandas as pd
    from .pipeline import Geometry, ck_map, frame_snr, load_frames, masks, matched, static_model
    from .tree_stack import TreeStacker
    files = sorted(glob.glob(os.path.join(a.frames, "*.fits")))
    if not files: sys.exit(f"no FITS files in {a.frames}")
    F = load_frames(files, a.ra, a.dec, npix=a.npix); print(f"{len(files)} frames loaded")
    geo = Geometry(F); TR = geo.trials(a.dmin, a.dmax); OFFf = np.array([np.array(geo.offsets(*t)) for t in TR])
    print(f"{len(TR)} trial orbits at {a.dmin}-{a.dmax} AU")
    RES, VARi, starsig, good = static_model(F["DAT"], F["VAR"], F["LAM"], deg=a.deg); STAR, EDGE = masks(good, starsig)
    NUM, DEN = matched(F, RES, VARi, ck_map(F["LAM"]), True); S, W = frame_snr(NUM, DEN, STAR, EDGE)
    t0 = time.time(); best, besti = TreeStacker(S, W, OFFf, 2, mjd=F["MJD"]).search(); print(f"stacked in {time.time() - t0:.1f} s")
    valid = ~STAR; valid[:8] = valid[-8:] = False; valid[:, :8] = valid[:, -8:] = False
    sd = np.std(best[valid]); mu = np.median(best[valid]); z = (best - mu)/sd
    ys, xs = np.nonzero(valid & (z > a.threshold)); rows = []
    for y, x in zip(ys, xs):
        ra, de = F["cw"].wcs_pix2world(x, y, 0); D, v1, v2 = TR[besti[y, x]]
        rows.append({"x": int(x), "y": int(y), "ra": float(ra), "dec": float(de), "z": float(z[y, x]), "distance_AU": float(D)})
    os.makedirs(a.out, exist_ok=True)
    pd.DataFrame(rows).sort_values("z", ascending=False).to_csv(os.path.join(a.out, "candidates.csv"), index=False)
    np.savez_compressed(os.path.join(a.out, "search.npz"), best=best, besti=besti, z=z, trials=TR)
    print(f"{len(rows)} pixels above z = {a.threshold}; results in {a.out}/")
    print("note: z here is a quick robust scale; for a calibrated threshold use time-scrambled searches as in the notebooks")


def main(argv=None):
    p = argparse.ArgumentParser(prog="planetx", description=__doc__)
    sp = p.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("demo", help="run brute-force and tree stacking on a synthetic field")
    d.add_argument("--size", type=int, default=64); d.add_argument("--frames", type=int, default=48)
    d.add_argument("--trials", type=int, default=1500); d.add_argument("--seed", type=int, default=0); d.set_defaults(f=cmd_demo)
    g = sp.add_parser("download", help="download SPHEREx cutouts of a field from IRSA")
    g.add_argument("--ra", type=float, required=True); g.add_argument("--dec", type=float, required=True)
    g.add_argument("--size", type=float, default=0.25); g.add_argument("--mjd-min", type=float); g.add_argument("--mjd-max", type=float)
    g.add_argument("--out", required=True); g.set_defaults(f=cmd_download)
    s = sp.add_parser("search", help="search a folder of SPHEREx cutouts for moving sources")
    s.add_argument("--frames", required=True); s.add_argument("--ra", type=float, required=True); s.add_argument("--dec", type=float, required=True)
    s.add_argument("--npix", type=int, default=150); s.add_argument("--dmin", type=float, default=80); s.add_argument("--dmax", type=float, default=260)
    s.add_argument("--deg", type=int, default=3); s.add_argument("--threshold", type=float, default=6.0)
    s.add_argument("--out", default="planetx_out"); s.set_defaults(f=cmd_search)
    a = p.parse_args(argv); a.f(a)


if __name__ == "__main__":
    main()
