"""python cut.py DUMP_DIR name t0 t1 out.json "where it comes from, its name there, its licence"   keeps [t0, t1] of a dump in the form capture.py reads."""
import json, os, sys
D, n, a, b, out, src = sys.argv[1:7]; a, b = float(a), float(b); R = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../mender/capture/sword_combo.json')); B = R['bones']; F = json.load(open(f'{D}/{n}.json'))['F'][round(a * 60):round(b * 60) + 1]
json.dump(dict(source=src, rate=60, start=a, bones=B, bind=R['bind'], frames=[[[round(x, 4) for x in f[k]] for k in B] for f in F]), open(out, 'w'), separators=(',', ':')); print(out, len(F), 'frames')
