#!/usr/bin/env python3
"""Why does one row of the spectral supplement change with the CPU kernels (seed 1, i.i.d. nuisance, GOAL_MULTI, k=1, goal 0)?
The script re-executes the project's own data generator and encoder for that row under two OpenBLAS kernels.
usage: probe_rounding_flip.py GCG01_CHECKOUT OUT.json"""
import importlib.util, json, os, pathlib, subprocess, sys
import numpy as np
CK, OUT = pathlib.Path(sys.argv[1]), sys.argv[2]
def one():
    spec = importlib.util.spec_from_file_location("s", CK / "g34/spectral_transfer_supplement.py"); s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
    seed, stable = 1, False; M = np.linalg.qr(np.random.default_rng(202612250 + seed).normal(size=(4, 4)))[0]
    x, y, o, r = s.generate(202612260 + seed, 600, stable, M); xt, yt, ot, rt = s.generate(202612280 + seed, 300, stable, M); mean = x.mean(0)
    g = np.column_stack([-np.sign(o), 1 - 21 * r.astype(float)]); d = -np.sign(ot); a, _, rho = s.cca(x, g, 2)
    z, zt = (x - mean) @ a[:, :1], (xt - mean) @ a[:, :1]; coef = np.linalg.lstsq(np.c_[np.ones(len(z)), z], g[:, 0], rcond=None)[0]; val = np.c_[np.ones(len(zt)), zt] @ coef
    near = abs(val) < 1e-10
    return dict(test_samples=len(val), regret=float(np.maximum(np.where(val < 0, d, -d), 0).mean()), goal_correlations=rho.tolist(), samples_with_predicted_value_below_1e_10=int(near.sum()), largest_of_them=float(abs(val[near]).max()), next_smallest=float(abs(val[~near]).min()), chosen_action_1=int((val < 0).sum()))
if OUT == "-": print(json.dumps(one()))
else:
    res = {}
    for ct in ("SkylakeX", "Haswell"):
        res[ct] = json.loads(subprocess.run([sys.executable, __file__, str(CK), "-"], env=dict(os.environ, OPENBLAS_CORETYPE=ct), capture_output=True, text=True, check=True).stdout); print(ct, res[ct])
    res["reading"] = "the predicted value of the affected samples is zero up to rounding; its sign, hence the action, is decided by the last bits"
    pathlib.Path(OUT).write_text(json.dumps(res, indent=1)); print(res["reading"])
