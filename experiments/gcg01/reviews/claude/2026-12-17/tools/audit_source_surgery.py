#!/usr/bin/env python3
"""Are the campaigns built by text substitution really the campaigns described?

rework3_parallel.B, aef_next.A/E, rework_e.py and extend_rework.py create their experiment by calling
str.replace() on the source of an earlier script and exec()-ing the result.  A pattern that is not found
is silently ignored.  Here every replace() of every chain is recorded with its number of matches; the
generated program is compiled but NOT executed.
usage: audit_source_surgery.py G34_DIR EVIDENCE OUT.json
"""
import inspect, json, pathlib, sys
G, EV, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); sys.path.insert(0, str(G))
LOG = []


class S(str):
    def replace(self, old, new, count=-1):
        LOG.append((old, str.count(self, old))); return S(str.replace(self, old, new, count))
    def __getitem__(self, k): return S(str.__getitem__(self, k))
    def __add__(self, o): return S(str.__add__(self, o))


class Stop(Exception): pass
real = inspect.getsource; inspect.getsource = lambda o: S(real(o))
def fake_exec(code, env=None): compile(str(code), "generated", "exec"); raise Stop
rep = {}
def record(name):
    rep[name] = dict(substitutions=len(LOG), not_found=[o[:110] for o, n in LOG if n == 0], multiple=[dict(pattern=o[:80], matches=n) for o, n in LOG if n > 1]); LOG.clear()
    print(f"{name:28s} substitutions={rep[name]['substitutions']:3d} not found={len(rep[name]['not_found'])} several matches={len(rep[name]['multiple'])}"); [print("      NOT FOUND:", x) for x in rep[name]["not_found"]]

import rework3_parallel as r3, aef_next as ax, spectral_factorial as sf
for nm, mod, fn in (("rework3_parallel.B (5f.4d)", r3, "B"), ("aef_next.A", ax, "A"), ("aef_next.E", ax, "E")):
    mod.exec = fake_exec
    try: getattr(mod, fn)()
    except Stop: pass
    record(nm)
src = (EV / "GCG01_E1_parallel_2026-12-17/rework_e.py").read_text().split("exec(s,m.__dict__)")[0]; exec(compile(src, "rework_e", "exec"), {"__name__": "x"}); record("rework_e.py (E2)")
for lab, p in (("extend_rework.py (github)", G / "extend_rework.py"), ("extend_rework.py (archive)", EV / "GCG01_2026-12-17_supplement/extend_rework.py")):
    t = p.read_text().split("(p/'rework3")[0].replace("s=(p/'rework2_parallel.py').read_text()", "s=S((p/'rework2_parallel.py').read_text())")
    ns = {"S": S, "__file__": str(G / "extend_rework.py"), "__name__": "x"}; exec(compile(t, lab, "exec"), ns); compile(str(ns["s"]), "generated", "exec"); record(lab)
    if "archive" in lab: rep["generated_supplement_identical_to_archived_rework3"] = str(ns["s"]) == (EV / "GCG01_2026-12-17_supplement/rework3_parallel.py").read_text()
print("regenerated supplement script identical to the archived one:", rep["generated_supplement_identical_to_archived_rework3"])
OUT.write_text(json.dumps(rep, indent=1))
