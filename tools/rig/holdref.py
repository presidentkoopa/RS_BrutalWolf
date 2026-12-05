"""holdref.py: where BD22 VR's held objects sit in the off hand's drawn frame (cm, F L U), per baked hold frame.
Reads the BD22 VR repo (tools/handfit/offhand/objects.py does the parsing). Writes holdref.json."""
import sys, types, json, numpy as np
BD = '/home/claude/presidentkoopa/rsq_bd_vr_reloaded'
st = types.ModuleType('ohfit'); st.SRC = BD + '/src'; sys.modules['ohfit'] = st
sys.path[:0] = [BD + '/tools/handfit/offhand', BD + '/tools/handfit/fbx_fitter', BD + '/tools/handfit/port']
import objects as B
out = {}
def rec(name, letter, V, top=None):
    c = (V.min(0) + V.max(0)) / 2; X = V - V.mean(0); w, E = np.linalg.eigh(X.T @ X); ax = E[:, 2]
    ext = [float(np.ptp(X @ E[:, k])) for k in (2, 1, 0)]
    out[name] = dict(letter=letter, centre=c.round(3).tolist(), lo=V.min(0).round(3).tolist(), hi=V.max(0).round(3).tolist(), axis=ax.round(4).tolist(), ext=[round(e, 2) for e in ext],
                     e2=E[:, 1].round(4).tolist(), top=None if top is None else np.round(top, 3).tolist())
    print(name, letter, out[name])
for i in range(1, 19):
    try:
        o = B.rsr(i); rec(o['name'], 'ABCDEFGHIJKLMNOPQR'[i - 1], o['V'], o['top_in_hand'])
    except Exception as e: print('rsr', i, 'ERR', repr(e)[:200])
for i, l in ((1, 'S'), (2, 'T'), (3, 'U'), (10, 'V'), (11, 'W')):
    try:
        o = B.rsb(i); rec(o['name'], l, o['V'])
    except Exception as e: print('rsb', i, 'ERR', repr(e)[:200])
try:
    o = B.pump(1); rec(o['name'], 'X', o['V'])
except Exception as e: print('pump ERR', repr(e)[:200])
json.dump(out, open('/home/claude/bwwork/tools/holdref.json', 'w'), indent=1)
