"""Exact tree-based shift-and-stack.

Brute-force shift-and-stack adds every frame once per trial orbit:
cost = (number of trials) x (number of frames) image additions.

Over a short stretch of time, many different trial orbits move the image by the
same rounded amounts, so their partial sums over that stretch are identical.
This module splits the frames (sorted by time) into halves recursively, builds
each partial sum once per *distinct* rounded relative-offset pattern, and joins
halves with one integer image shift and one addition. Because the rounded
offsets are exactly those of the brute-force search, the stacked maps are the
same up to floating-point summation order. The idea mirrors the Fast
Dispersion Measure Transform used in radio astronomy (Zackay & Ofek 2017),
here applied to moving-object tracks with exact (non-linear) Earth parallax.

Offsets are in units of 1/sub pixel (sub = 1 integer, sub = 2 half-pixel),
matching spherex_pipeline.Stacker.
"""
import numpy as np
from scipy.ndimage import shift as ndshift


class TreeStacker:
    def __init__(self, S, W, OFFf, sub=2, mjd=None, leaf=1):
        S = np.asarray(S, np.float32); W = np.asarray(W, np.float32)
        nF, n, _ = S.shape; self.n, self.nF, self.sub = n, nF, sub
        order = np.argsort(mjd) if mjd is not None else np.arange(nF)
        self.order = order
        O = np.round(np.asarray(OFFf)*sub).astype(np.int64)[:, :, order]       # (T, 2 [x,y], nF) time-sorted
        self.O = O
        self.R = int(np.abs(O).max()//sub) + 2
        self.dom = n + 2*self.R
        self.SW = (S*W)[order]; self.W2 = (W**2)[order]
        self._planes(self.SW, self.W2)
        self.stats = {}

    # ---- phase planes: frame k seen at sub-pixel phase (fx, fy), padded to the working domain
    def _planes(self, SW, W2):
        n, R, s = self.n, self.R, self.sub
        self.P = {}
        for fx in range(s):
            for fy in range(s):
                if (fx, fy) == (0, 0):
                    a, b = SW, W2
                else:
                    a = np.array([ndshift(x, (-fy/s, -fx/s), order=1, mode="constant") for x in SW], np.float32)
                    b = np.array([ndshift(x, (-fy/s, -fx/s), order=1, mode="constant") for x in W2], np.float32)
                pa = np.zeros((self.nF, 2, n + 4*R, n + 4*R), np.float32)
                pa[:, 0, 2*R:2*R+n, 2*R:2*R+n] = a; pa[:, 1, 2*R:2*R+n, 2*R:2*R+n] = b
                self.P[(fx, fy)] = pa

    def set_data(self, S, W):
        """Swap in new frames (e.g. with injected planets or permuted in time) keeping the geometry."""
        S = np.asarray(S, np.float32)[self.order]; W = np.asarray(W, np.float32)[self.order]
        self._planes(S*W, W**2)

    # G(seg, phase, rel)[c, y, x] on domain y, x in [-R, n+R):
    #   sum over k in seg of P[phase_k][k, c, y + iy_k, x + ix_k],  (ix_k, phase_k) = divmod(phase + rel_k, sub)
    def _leaf(self, k, ph):
        R, n = self.R, self.n
        return self.P[(int(ph[0]), int(ph[1]))][k, :, R:R+n+2*R, R:R+n+2*R]

    @staticmethod
    def _shift_add(dst, src, qx, qy):
        """dst[y, x] += src[y + qy, x + qx], zero outside."""
        H = dst.shape[-1]
        ys0, ys1 = max(0, -qy), min(H, H - qy); xs0, xs1 = max(0, -qx), min(H, H - qx)
        if ys1 > ys0 and xs1 > xs0:
            dst[:, ys0:ys1, xs0:xs1] += src[:, ys0+qy:ys1+qy, xs0+qx:xs1+qx]

    def _build(self, a, b, keys):
        """keys: int array (K, 2 + 2*(b-a)) = [phx, phy, relx_a..relx_{b-1}, rely_a..rely_{b-1}].
        Returns array (K, 2, dom, dom) of partial sums, one per key row."""
        L = b - a; s = self.sub
        if L == 1:
            out = np.empty((len(keys), 2, self.dom, self.dom), np.float32)
            for i, kk in enumerate(keys): out[i] = self._leaf(a, kk[:2])
            self.stats["adds"] = self.stats.get("adds", 0) + len(keys)
            return out
        m = a + L//2; Lm = m - a
        ph = keys[:, :2]; rx = keys[:, 2:2+L]; ry = keys[:, 2+L:2+2*L]
        lkeys = np.concatenate([ph, rx[:, :Lm], ry[:, :Lm]], 1)
        tx = ph[:, 0] + rx[:, Lm]; ty = ph[:, 1] + ry[:, Lm]
        qx, px = np.divmod(tx, s); qy, py = np.divmod(ty, s)
        rkeys = np.concatenate([np.stack([px, py], 1), rx[:, Lm:] - rx[:, Lm:Lm+1], ry[:, Lm:] - ry[:, Lm:Lm+1]], 1)
        ul, il = np.unique(lkeys, axis=0, return_inverse=True); ur, ir = np.unique(rkeys, axis=0, return_inverse=True)
        il = il.ravel(); ir = ir.ravel()
        GL = self._build(a, m, ul); GR = self._build(m, b, ur)
        out = GL[il].copy()
        for i in range(len(keys)):
            self._shift_add(out[i], GR[ir[i]], int(qx[i]), int(qy[i]))
        self.stats["adds"] = self.stats.get("adds", 0) + len(keys)
        self.stats.setdefault("keys_per_level", {}).setdefault(L, 0); self.stats["keys_per_level"][L] += len(keys)
        return out

    def _block_keys(self, a, b):
        O = self.O[:, :, a:b]; s = self.sub
        q0x, p0x = np.divmod(O[:, 0, 0], s); q0y, p0y = np.divmod(O[:, 1, 0], s)
        keys = np.concatenate([np.stack([p0x, p0y], 1), O[:, 0, :] - O[:, 0, :1], O[:, 1, :] - O[:, 1, :1]], 1)
        uk, inv = np.unique(keys, axis=0, return_inverse=True)
        return uk, inv.ravel(), q0x, q0y

    def plan_blocks(self, mem_gb=2.5, sizes=(16, 8, 4, 2)):
        """Largest block length whose stored crops plus the transient full-domain build fit in mem_gb."""
        n = self.n
        for L in sizes:
            byt = 0; peak = 0
            for a in range(0, self.nF, L):
                uk, inv, qx, qy = self._block_keys(a, min(self.nF, a + L))
                sx = np.zeros(len(uk)); sy = np.zeros(len(uk))
                np.maximum.at(sx, inv, qx - qx.min()); np.maximum.at(sy, inv, qy - qy.min())
                mnx = np.full(len(uk), np.inf); mny = np.full(len(uk), np.inf)
                np.minimum.at(mnx, inv, qx - qx.min()); np.minimum.at(mny, inv, qy - qy.min())
                byt += float(np.sum((n + sx - mnx)*(n + sy - mny)))*2*4
                peak = max(peak, 2.5*len(uk)*2*4*self.dom**2)          # build holds ~2.5x the block's keys at full size
            if (byt + peak)/1e9 <= mem_gb: return L, (byt + peak)/1e9
        return sizes[-1], byt/1e9

    def search_blocks(self, L=None, mem_gb=3.0, batch=64):
        """Exact search: tree-build partial sums inside time blocks of L frames, keep only the crops that
        trials need, then add one crop per block for each trial (nF/L additions instead of nF)."""
        n, R, s = self.n, self.R, self.sub; T = len(self.O)
        if L is None: L, _ = self.plan_blocks(mem_gb)
        blocks = []
        for a in range(0, self.nF, L):
            b = min(self.nF, a + L); uk, inv, qx, qy = self._block_keys(a, b)
            G = self._build(a, b, uk) if b - a > 1 else np.stack([self._leaf(a, k[:2]) for k in uk])
            y0 = R + qy; x0 = R + qx
            ylo = np.full(len(uk), 10**9); xlo = np.full(len(uk), 10**9); yhi = np.zeros(len(uk), int); xhi = np.zeros(len(uk), int)
            np.minimum.at(ylo, inv, y0); np.minimum.at(xlo, inv, x0); np.maximum.at(yhi, inv, y0 + n); np.maximum.at(xhi, inv, x0 + n)
            crops = [np.ascontiguousarray(G[k][:, ylo[k]:yhi[k], xlo[k]:xhi[k]]) for k in range(len(uk))]
            del G
            blocks.append((crops, inv, (y0 - ylo[inv]).astype(int), (x0 - xlo[inv]).astype(int)))
        self.stats = {"trials": T, "block_len": L, "blocks": len(blocks)}
        best = np.full((n, n), -np.inf, np.float32); besti = np.zeros((n, n), np.int32)
        acc = np.zeros((batch, 2, n, n), np.float32)
        for j0 in range(0, T, batch):
            js = range(j0, min(T, j0 + batch)); acc[:] = 0
            for crops, inv, oy, ox in blocks:
                for i, j in enumerate(js):
                    c = crops[inv[j]]; acc[i] += c[:, oy[j]:oy[j]+n, ox[j]:ox[j]+n]
            m = len(js); sn = acc[:m, 0]; sw = acc[:m, 1]
            snr = np.where(sw > 0, sn/np.sqrt(np.maximum(sw, 1e-30)), 0)
            k = snr.argmax(0); v = np.take_along_axis(snr, k[None], 0)[0]
            u = v > best; best[u] = v[u]; besti[u] = (j0 + k)[u]
        return best, besti

    def search(self, L=None, mem_gb=2.5, engine="auto"):
        """Best SNR map over all trials and the index of the best trial, like Stacker.search().
        engine: "numba" (compiled, parallel), "numpy", or "auto" (numba when installed)."""
        if engine in ("auto", "numba") and _HAVE_NUMBA:
            return self.search_blocks_numba(L=L, mem_gb=mem_gb)
        if engine == "numba":
            raise ImportError("numba is not installed: pip install numba")
        return self.search_blocks(L=L, mem_gb=mem_gb)

    def search_blocks_numba(self, L=None, mem_gb=2.5):
        """Same result as search_blocks(), with the per-orbit block additions and the SNR maximum fused
        into one compiled, parallel loop (no temporary images)."""
        n, R = self.n, self.R; T = len(self.O)
        if L is None: L, _ = self.plan_blocks(mem_gb)
        parts, kstart, kw, kh = [], [], [], []; INV, OY, OX = [], [], []; pos = 0; gk = 0
        for a in range(0, self.nF, L):
            b = min(self.nF, a + L); uk, inv, qx, qy = self._block_keys(a, b)
            G = self._build(a, b, uk) if b - a > 1 else np.stack([self._leaf(a, k[:2]) for k in uk])
            y0 = R + qy; x0 = R + qx
            ylo = np.full(len(uk), 10**9); xlo = np.full(len(uk), 10**9); yhi = np.zeros(len(uk), int); xhi = np.zeros(len(uk), int)
            np.minimum.at(ylo, inv, y0); np.minimum.at(xlo, inv, x0); np.maximum.at(yhi, inv, y0 + n); np.maximum.at(xhi, inv, x0 + n)
            for k in range(len(uk)):
                c = np.ascontiguousarray(G[k][:, ylo[k]:yhi[k], xlo[k]:xhi[k]]).ravel(); parts.append(c)
                kstart.append(pos); kh.append(yhi[k] - ylo[k]); kw.append(xhi[k] - xlo[k]); pos += c.size
            del G
            INV.append(inv + gk); OY.append(y0 - ylo[inv]); OX.append(x0 - xlo[inv]); gk += len(uk)
        store = np.concatenate(parts).astype(np.float32); del parts
        best = np.full((n, n), -np.inf, np.float32); besti = np.zeros((n, n), np.int32)
        _fused_search(store, np.asarray(kstart, np.int64), np.asarray(kw, np.int64), np.asarray(kh, np.int64),
                      np.ascontiguousarray(np.array(INV, np.int64)), np.ascontiguousarray(np.array(OY, np.int64)),
                      np.ascontiguousarray(np.array(OX, np.int64)), n, best, besti)
        self.stats = {"trials": T, "block_len": L, "blocks": len(INV), "engine": "numba"}
        return best, besti

    def search_tree(self, chunk=4000):
        """Full-depth tree (fewest additions, but memory-hungry; kept for reference)."""
        n, R, s = self.n, self.R, self.sub; O = self.O; T = len(O)
        q0x, p0x = np.divmod(O[:, 0, 0], s); q0y, p0y = np.divmod(O[:, 1, 0], s)
        keys = np.concatenate([np.stack([p0x, p0y], 1), O[:, 0, :] - O[:, 0, :1], O[:, 1, :] - O[:, 1, :1]], 1)
        uk, inv = np.unique(keys, axis=0, return_inverse=True); inv = inv.ravel()
        best = np.full((n, n), -np.inf, np.float32); besti = np.zeros((n, n), np.int32)
        self.stats = {"trials": T, "unique_root_keys": len(uk)}
        # build in chunks of root keys to bound memory (chunks share no work at the root only)
        for c0 in range(0, len(uk), chunk):
            sel = np.arange(c0, min(len(uk), c0 + chunk)); G = self._build(0, self.nF, uk[sel])
            for jj in np.nonzero((inv >= c0) & (inv < c0 + len(sel)))[0]:
                g = G[inv[jj] - c0]; y0 = R + int(q0y[jj]); x0 = R + int(q0x[jj])
                sn = g[0, y0:y0+n, x0:x0+n]; sw = g[1, y0:y0+n, x0:x0+n]
                snr = np.where(sw > 0, sn/np.sqrt(np.maximum(sw, 1e-30)), 0)
                u = snr > best; best[u] = snr[u]; besti[u] = jj
            del G
        return best, besti


try:
    import numba as _nb
    _HAVE_NUMBA = True

    @_nb.njit(parallel=True, fastmath=False)
    def _fused_search(store, kstart, kw, kh, inv, oy, ox, n, best, besti):
        B, T = inv.shape
        for y in _nb.prange(n):
            sn = np.zeros(n, np.float64); sw = np.zeros(n, np.float64)
            for j in range(T):
                for x in range(n):
                    sn[x] = 0.0; sw[x] = 0.0
                for b in range(B):
                    k = inv[b, j]; w = kw[k]; h = kh[k]
                    base0 = kstart[k] + (oy[b, j] + y)*w + ox[b, j]; base1 = base0 + h*w
                    for x in range(n):
                        sn[x] += store[base0 + x]; sw[x] += store[base1 + x]
                for x in range(n):
                    if sw[x] > 0:
                        v = sn[x]/np.sqrt(sw[x])
                        if v > best[y, x]:
                            best[y, x] = v; besti[y, x] = j
                    elif 0.0 > best[y, x]:
                        best[y, x] = 0.0; besti[y, x] = j
except ImportError:  # pragma: no cover
    _HAVE_NUMBA = False
