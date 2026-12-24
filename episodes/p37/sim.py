import sys, glob, os, json, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, '/home/claude/bl')
import numpy as np, soundfile as sf, torch; import fixvoice as FV
def emb(f): p = FV.Fix(f, 'x').p[0]; e = p.ref_spk_embedding.float().numpy().ravel(); return e / np.linalg.norm(e)
fs = sys.argv[1:]; E = {}
for f in fs:
    try: E[f] = emb(f)
    except Exception as e: print('no', f, str(e)[:80])
np.savez('/dev/shm/p37/emb.npz', **{k.replace('/', '|'): v for k, v in E.items()}); K = list(E); M = np.array([E[k] for k in K]); S = M @ M.T; print('names', [k.split('/')[-1][:-4] for k in K])
for i, k in enumerate(K): print(k[-26:-4].rjust(24), ' '.join(f'{v:.2f}' for v in S[i]))
