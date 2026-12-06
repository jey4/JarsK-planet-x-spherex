"""SPHEREx moving-planet search pipeline (Planet X / Planet Y project).

Stages: load cutouts -> common grid -> static-sky model -> matched filter (Gaussian or EPSF)
-> robust per-frame normalisation -> shift-and-stack over trial orbits (integer or half-pixel)
-> empirical threshold from time-scrambled searches -> injection-recovery.
"""
import json, struct, warnings
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from astropy.coordinates import get_body_barycentric, solar_system_ephemeris
from scipy.ndimage import map_coordinates, convolve, binary_erosion, binary_dilation, shift as ndshift
from scipy.interpolate import RegularGridInterpolator
warnings.filterwarnings("ignore")
solar_system_ephemeris.set("builtin")

SOURCE = 1 << 21
PIXDEG = 6.15/3600
LC = np.array([0.55, 0.935, 1.375, 2.035, 3.125, 4.12, 4.71]); MS = np.array([4.80, 4.50, 4.57, 4.95, 5.75, 6.35, 6.62])
BHI = np.array([1.12, 1.65, 2.44, 3.85, 4.43, 5.01])
ATMF = {"gray": [1, 1, 1, 1, 1, 1], "methane": [0.25, 0.12, 0.04, 0.01, 0.01, 0.02], "clear": [0.8, 0.5, 0.25, 0.15, 0.1, 0.1]}


def grid_wcs(ra0, de0, npix):
    w = WCS(naxis=2); w.wcs.ctype = ["RA---TAN", "DEC--TAN"]; w.wcs.crval = [ra0, de0]
    w.wcs.crpix = [(npix+1)/2, (npix+1)/2]; w.wcs.cdelt = [-PIXDEG, PIXDEG]; return w


def unpack(binfiles, outdir):
    import os; os.makedirs(outdir, exist_ok=True); index = []
    for p in binfiles:
        raw = open(p, "rb").read(); n = struct.unpack("<Q", raw[:8])[0]; idx = json.loads(raw[16:16+n].decode()); off = 16 + n
        for rec in idx:
            fn = f"{outdir}/{len(index):03d}_{rec['obs']}_{rec['band'][-2:]}.fits"; open(fn, "wb").write(raw[off:off+rec["size"]]); off += rec["size"]; rec["file"] = fn; index.append(rec)
    return index


def epsf_native(h, cx_det, cy_det):
    """EPSF (5x oversampled, sky-oriented) nearest to detector position, binned to native 7x7, normalised."""
    t = h["EPSF"].data; k = int(np.argmin((t["XCENTER"] - cx_det)**2 + (t["YCENTER"] - cy_det)**2))
    e = np.array(t["EPSF"][k], float); e = np.pad(e, ((1, 1), (1, 1)))                     # 35 x 35
    nat = e.reshape(7, 5, 7, 5).sum(axis=(1, 3)); nat = np.clip(nat, 0, None); return nat/nat.sum()


def load_frames(files, ra0, de0, npix=150):
    cw = grid_wcs(ra0, de0, npix); yy, xx = np.mgrid[0:npix, 0:npix]; gra, gde = cw.wcs_pix2world(xx, yy, 0)
    nF = len(files); DAT = np.full((nF, npix, npix), np.nan, np.float32); VAR = np.full_like(DAT, np.nan); LAM = np.full_like(DAT, np.nan)
    MJD = np.zeros(nF); FWHM = np.zeros(nF); DET = np.zeros(nF, int); EP = []
    for k, f in enumerate(files):
        h = fits.open(f); im = h["IMAGE"]; hdr = im.header; w = WCS(hdr); px, py = w.all_world2pix(gra, gde, 0)
        data = (im.data - h["ZODI"].data).astype(float); var = h["VARIANCE"].data.astype(float); fl = h["FLAGS"].data
        bad = ((fl & ~SOURCE) != 0) | ~np.isfinite(data) | ~np.isfinite(var) | (var <= 0); data[bad] = np.nan; var[bad] = np.nan
        d = h["WCS-WAVE"].data[0]
        ip = RegularGridInterpolator((np.asarray(d["Y"], float), np.asarray(d["X"], float)), np.asarray(d["VALUES"])[..., 0], bounds_error=False, fill_value=None)
        TX, TY = np.meshgrid(np.arange(hdr["NAXIS1"]) + 2 - hdr["CRPIX1W"], np.arange(hdr["NAXIS2"]) + 2 - hdr["CRPIX2W"])
        lam_img = ip(np.stack([TY.ravel(), TX.ravel()], -1)).reshape(TX.shape)
        DAT[k] = map_coordinates(data, [py, px], order=1, mode="constant", cval=np.nan)
        VAR[k] = map_coordinates(var, [py, px], order=1, mode="constant", cval=np.nan)
        LAM[k] = map_coordinates(lam_img, [py, px], order=1, mode="constant", cval=np.nan)
        MJD[k] = hdr["MJD-AVG"]; FWHM[k] = hdr["PSF_FWHM"]; DET[k] = hdr["DETECTOR"]
        cxd = hdr["NAXIS1"]/2 - hdr["CRPIX1A"]; cyd = hdr["NAXIS2"]/2 - hdr["CRPIX2A"]; EP.append(epsf_native(h, cxd, cyd))
    return dict(DAT=DAT, VAR=VAR, LAM=LAM, MJD=MJD, FWHM=FWHM, DET=DET, EP=np.array(EP), cw=cw, ra0=ra0, de0=de0, npix=npix)


def static_model(DAT, VAR, LAM, deg=3, extra=None):
    """Per-pixel weighted polynomial in log(lambda); extra = (DAT2, VAR2, LAM2) frames used only to constrain the fit."""
    D_, V_, L_ = DAT, VAR, LAM
    if extra is not None:
        D_ = np.concatenate([DAT, extra[0]]); V_ = np.concatenate([VAR, extra[1]]); L_ = np.concatenate([LAM, extra[2]])
    x = np.log(L_/2.0); good = np.isfinite(D_) & np.isfinite(V_) & np.isfinite(x)
    Xd = np.stack([x**p for p in range(deg+1)], -1); Xd[~good] = 0; wgt = np.where(good, 1/np.where(good, V_, 1), 0.0); Dz = np.nan_to_num(D_)
    keep = good.copy()
    for _ in range(3):
        ww = wgt*keep; A = np.einsum("kyxi,kyx,kyxj->yxij", Xd, ww, Xd) + np.eye(deg+1)*1e-9; b = np.einsum("kyxi,kyx,kyx->yxi", Xd, ww, Dz)
        cf = np.linalg.solve(A, b[..., None])[..., 0]; MOD = np.einsum("kyxi,yxi->kyx", Xd, cf); z = (Dz - MOD)*np.sqrt(wgt); keep = good & (np.abs(z) < 4)
    chi = ((z**2)*keep).sum(0)/np.maximum(keep.sum(0) - deg - 1, 1)
    n = DAT.shape[0]; RES = np.where(good[:n], Dz[:n] - MOD[:n], np.nan); VARi = VAR*np.maximum(chi, 1)[None]
    starsig = np.nanmedian(np.abs(MOD[:n])/np.sqrt(np.where(good[:n], VAR, np.nan)), axis=0)
    return RES, VARi, starsig, good[:n]


def ck_map(LAM, atm="gray"):
    omega = (PIXDEG*np.pi/180)**2; lam = np.nan_to_num(LAM, nan=2.0)
    f = np.array(ATMF[atm])[np.clip(np.searchsorted(BHI, lam), 0, 5)]
    return np.where(np.isfinite(LAM), f*3631*10**(-0.4*(np.interp(lam, LC, MS) - 4.80))/(1e6*omega), 0.0)


def psf_kernel(F, k, use_epsf):
    if use_epsf: return F["EP"][k]
    sig = F["FWHM"][k]/2.3548/6.15; r = np.arange(-4, 5); g = np.exp(-0.5*(r[:, None]**2 + r[None, :]**2)/sig**2); return g/g.sum()


def matched(F, RES, VARi, CK, use_epsf):
    nF = RES.shape[0]; NUM = np.zeros(RES.shape, np.float32); DEN = np.zeros_like(NUM)
    for k in range(nF):
        P = psf_kernel(F, k, use_epsf); ok = np.isfinite(RES[k]) & np.isfinite(VARi[k]); iv = np.where(ok, 1/np.where(ok, VARi[k], 1), 0)
        NUM[k] = CK[k]*convolve(np.where(ok, RES[k], 0)*iv, P, mode="constant"); DEN[k] = CK[k]**2*convolve(iv, P**2, mode="constant")
    return NUM, DEN


def masks(good, starsig):
    STAR = binary_dilation(np.nan_to_num(starsig, nan=np.inf) > np.nanpercentile(starsig, 90), iterations=1)
    EDGE = np.array([~binary_erosion(good[k], iterations=3) for k in range(good.shape[0])]); return STAR, EDGE


def frame_snr(NUM, DEN, STAR, EDGE):
    out = np.zeros_like(NUM); w = np.zeros_like(DEN)
    for k in range(NUM.shape[0]):
        m = (DEN[k] > 0) & ~EDGE[k] & ~STAR
        if m.sum() < 200: continue
        s = np.where(m, NUM[k]/np.sqrt(np.where(m, DEN[k], 1)), 0); med = np.median(s[m]); mad = 1.4826*np.median(np.abs(s[m] - med))
        if not np.isfinite(mad) or mad <= 0: continue
        out[k] = np.clip(np.where(m, (s - med)/mad, 0), -4, 4); w[k] = np.where(m, np.sqrt(DEN[k])/mad, 0)
    return out, w


class Geometry:
    def __init__(self, F):
        self.F = F; MJD = F["MJD"]; self.tref = MJD.mean()
        self.Er = get_body_barycentric("earth", Time(self.tref, format="mjd")).xyz.to("au").value
        self.E = get_body_barycentric("earth", Time(MJD, format="mjd")).xyz.to("au").value.T
        self.Sun = get_body_barycentric("sun", Time(self.tref, format="mjd")).xyz.to("au").value
        ra0, de0 = np.radians(F["ra0"]), np.radians(F["de0"])
        self.u0 = np.array([np.cos(de0)*np.cos(ra0), np.cos(de0)*np.sin(ra0), np.sin(de0)])
        e1 = np.cross([0, 0, 1], self.u0); self.e1 = e1/np.linalg.norm(e1); self.e2 = np.cross(self.u0, self.e1)

    def offsets(self, Dg, v1, v2, mjd=None):
        MJD = self.F["MJD"] if mjd is None else np.asarray(mjd); E = self.E if mjd is None else get_body_barycentric("earth", Time(MJD, format="mjd")).xyz.to("au").value.T
        pos = (self.Er + Dg*self.u0)[None, :] + (MJD - self.tref)[:, None]*(v1*self.e1 + v2*self.e2)[None, :]; g = pos - E
        ra = np.degrees(np.arctan2(g[:, 1], g[:, 0])) % 360; de = np.degrees(np.arcsin(g[:, 2]/np.linalg.norm(g, axis=1)))
        px, py = self.F["cw"].wcs_world2pix(ra, de, 0); n = self.F["npix"]; return px - (n-1)/2, py - (n-1)/2

    def trials(self, dmin=80.0, dmax=260.0):
        out = []; Dg = dmin
        while Dg <= dmax:
            vmax = np.sqrt(2)*2*np.pi/np.sqrt(np.linalg.norm(self.Er + Dg*self.u0 - self.Sun))/365.25
            lever = max(np.max(np.abs(self.offsets(Dg, vmax, 0)[0] - self.offsets(Dg, 0, 0)[0])), 1e-6); dv = vmax*0.5/lever
            for v1 in np.arange(-vmax, vmax + 1e-12, dv):
                for v2 in np.arange(-vmax, vmax + 1e-12, dv):
                    if v1*v1 + v2*v2 <= vmax*vmax: out.append((Dg, v1, v2))
            step = 0.5/max(np.max(np.abs(np.array(self.offsets(Dg, 0, 0)) - np.array(self.offsets(Dg*1.01, 0, 0)))), 1e-6)*0.01*Dg; Dg += step
        return np.array(out)


class Stacker:
    """Shift-and-stack with integer (sub=1) or half-pixel (sub=2) offsets."""
    def __init__(self, S, W, OFFf, sub=1):
        self.sub = sub; nF, n, _ = S.shape; self.n = n; self.nF = nF
        self.O = np.round(OFFf*sub).astype(int)                          # (trial, 2, frame) in 1/sub pixels
        self.PAD = int(np.abs(self.O).max()//sub) + 3
        shifts = [(a, b) for a in range(sub) for b in range(sub)]
        self.SP = {}; self.WP = {}
        for (a, b) in shifts:
            Sa = S*W if (a, b) == (0, 0) else np.array([ndshift(S[k]*W[k], (-b/sub, -a/sub), order=1, mode="constant") for k in range(nF)])
            Wa = W**2 if (a, b) == (0, 0) else np.array([ndshift(W[k]**2, (-b/sub, -a/sub), order=1, mode="constant") for k in range(nF)])
            sp = np.zeros((nF, n + 2*self.PAD, n + 2*self.PAD), np.float32); wp = np.zeros_like(sp)
            sp[:, self.PAD:self.PAD+n, self.PAD:self.PAD+n] = Sa; wp[:, self.PAD:self.PAD+n, self.PAD:self.PAD+n] = Wa
            self.SP[(a, b)] = sp; self.WP[(a, b)] = wp

    def stack(self, j, perm=None):
        ox, oy = self.O[j]
        if perm is not None: ox, oy = ox[perm], oy[perm]
        sn = np.zeros((self.n, self.n), np.float32); sw = np.zeros_like(sn); s = self.sub
        for k in range(self.nF):
            ix, fx = divmod(int(ox[k]), s); iy, fy = divmod(int(oy[k]), s)
            y0 = self.PAD + iy; x0 = self.PAD + ix
            sn += self.SP[(fx, fy)][k, y0:y0+self.n, x0:x0+self.n]; sw += self.WP[(fx, fy)][k, y0:y0+self.n, x0:x0+self.n]
        return sn, sw

    def search(self, perm=None, sample=None):
        best = np.full((self.n, self.n), -np.inf, np.float32); besti = np.zeros((self.n, self.n), np.int32); smp = []
        for j in range(self.O.shape[0]):
            sn, sw = self.stack(j, perm); snr = np.where(sw > 0, sn/np.sqrt(np.maximum(sw, 1e-30)), 0)
            u = snr > best; best[u] = snr[u]; besti[u] = j
            if sample is not None and j in sample: smp.append((snr, sw))
        return best, besti, smp

    def at(self, j, x, y):
        ox, oy = self.O[j]; s = self.sub; sn = 0.0; sw = 0.0
        for k in range(self.nF):
            ix, fx = divmod(int(ox[k]), s); iy, fy = divmod(int(oy[k]), s)
            sn += self.SP[(fx, fy)][k, self.PAD + y + iy, self.PAD + x + ix]; sw += self.WP[(fx, fy)][k, self.PAD + y + iy, self.PAD + x + ix]
        return sn, sw
