"""A small synthetic field for demos and tests: noise frames, smooth trial tracks, and one injected mover."""
import numpy as np


def synthetic_field(n=64, n_frames=48, n_trials=1500, snr_per_frame=1.2, seed=0, sub=2):
    """Return (S, W, OFFf, mjd, truth).

    S, W  : (n_frames, n, n) normalised frames and weights, as produced by pipeline.frame_snr
    OFFf  : (n_trials, 2, n_frames) offsets in pixels of each trial track relative to the field centre
    mjd   : frame times (days), deliberately unsorted to exercise time ordering
    truth : dict with the injected trial index and pixel position
    """
    rng = np.random.default_rng(seed)
    mjd = np.sort(rng.uniform(0, 18, n_frames))[rng.permutation(n_frames)]
    t = (mjd - mjd.mean())[None, :]
    # tracks: linear motion plus a parallax-like annual wobble, like slow distant bodies
    # a dense regular grid of velocities and parallax amplitudes, as in a real trial-orbit search
    g = max(2, int(round((n_trials/4)**(1/2))))
    V = np.linspace(-0.6, 0.6, g); PAR = np.linspace(0.0, 3.0, 4)
    vx, vy, par = [a.ravel()[:, None] for a in np.meshgrid(V, V, PAR, indexing="ij")]
    ox = vx*t + par*np.sin(2*np.pi*t/365.25*8); oy = vy*t + 0.3*par*np.cos(2*np.pi*t/365.25*8)
    OFFf = np.stack([ox, oy], 1)
    S = rng.standard_normal((n_frames, n, n)).astype(np.float32)
    W = np.ones_like(S)
    j = int(rng.integers(n_trials)); x0, y0 = n//2 + 3, n//2 - 5
    O = np.round(OFFf[j]*sub)/sub
    for k in range(n_frames):
        X, Y = x0 + O[0, k], y0 + O[1, k]
        if float(X).is_integer() and float(Y).is_integer():
            S[k, int(Y), int(X)] += snr_per_frame
        else:  # spread over the 2x2 neighbourhood the half-pixel planes sample
            ix, iy = int(np.floor(X)), int(np.floor(Y)); fx, fy = X - ix, Y - iy
            for dy, wy in ((0, 1 - fy), (1, fy)):
                for dx, wx in ((0, 1 - fx), (1, fx)):
                    S[k, iy + dy, ix + dx] += snr_per_frame*wx*wy
    return S, W, OFFf, mjd, {"trial": j, "x": x0, "y": y0}
