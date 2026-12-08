import numpy as np
import pytest

from planetx import Stacker, TreeStacker, synthetic_field


@pytest.mark.parametrize("sub", [1, 2])
def test_tree_matches_brute_force(sub):
    S, W, OFFf, mjd, _ = synthetic_field(n=40, n_frames=24, n_trials=400, seed=1)
    bf, _, _ = Stacker(S, W, OFFf, sub).search()
    for L in (2, 8):
        tr, _ = TreeStacker(S, W, OFFf, sub, mjd=mjd).search(L=L)
        assert np.allclose(tr, bf, atol=1e-4)


def test_tree_handles_weights_and_masks():
    rng = np.random.default_rng(3)
    S, W, OFFf, mjd, _ = synthetic_field(n=40, n_frames=20, n_trials=300, seed=2)
    W = rng.uniform(0.2, 1.5, W.shape).astype(np.float32); W[:, :5, :] = 0      # masked strip
    bf, _, _ = Stacker(S, W, OFFf, 2).search()
    ts = TreeStacker(S, W, OFFf, 2, mjd=mjd)
    tr, _ = ts.search(L=4)
    tt, _ = ts.search_tree(chunk=50)
    assert np.allclose(tt, bf, atol=1e-4)
    assert np.allclose(tr, bf, atol=1e-4)


def test_injected_mover_is_recovered():
    S, W, OFFf, mjd, truth = synthetic_field(n=64, n_frames=48, n_trials=800, snr_per_frame=1.5, seed=4)
    best, besti = TreeStacker(S, W, OFFf, 2, mjd=mjd).search()
    y, x = np.unravel_index(np.argmax(best), best.shape)
    assert abs(x - truth["x"]) <= 1 and abs(y - truth["y"]) <= 1
    assert best[y, x] > 6


def test_set_data_matches_rebuild():
    S, W, OFFf, mjd, _ = synthetic_field(n=32, n_frames=16, n_trials=200, seed=5)
    ts = TreeStacker(S, W, OFFf, 2, mjd=mjd)
    perm = np.random.default_rng(0).permutation(len(mjd))
    ts.set_data(S[perm], W[perm]); a, _ = ts.search()
    b, _ = TreeStacker(S[perm], W[perm], OFFf, 2, mjd=mjd).search()
    assert np.allclose(a, b, atol=1e-5)


def test_numba_engine_matches_brute_force():
    pytest.importorskip("numba")
    S, W, OFFf, mjd, _ = synthetic_field(n=40, n_frames=24, n_trials=400, seed=6)
    bf, _, _ = Stacker(S, W, OFFf, 2).search()
    for L in (2, 8):
        nb, _ = TreeStacker(S, W, OFFf, 2, mjd=mjd).search(L=L, engine="numba")
        assert np.allclose(nb, bf, atol=1e-4)


def test_fixed_edge_mask_keeps_interior():
    from planetx.pipeline import masks
    good = np.ones((1, 60, 60), bool); rng = np.random.default_rng(0)
    good[0][rng.random((60, 60)) < 0.05] = False          # 5 % scattered bad pixels
    _, EDGE = masks(good, np.zeros((60, 60)))
    assert (~EDGE[0]).mean() > 0.75                        # only the outer 3-pixel border is cut
