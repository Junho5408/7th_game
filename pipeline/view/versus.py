"""python versus.py model.glb sheet.jpg out.png region...   the same patch of the turnaround sheet above our render, at the same scale.
region: view:x,z,h  with view F(ront) / S(ide) / B(ack); x is measured in that picture, h is the visible height, all in units."""
import sys, os, subprocess; from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); glb, sheet, out = sys.argv[1:4]; PX, CHIN = 17.8, 177; C = dict(F=187.6, S=757, B=1050.5); AZ = dict(F=0, S=-90, B=180); W, H = 640, 640
S = Image.open(sheet); T = []; Q = []
for r in sys.argv[4:]:
    v, a = r.split(':'); x, z, h = map(float, a.split(',')); w = h * W / H; cx = C[v] + x * PX; cy = CHIN - (z + 1.36) * PX; T.append(S.crop((round(cx - w / 2 * PX), round(cy - h / 2 * PX), round(cx + w / 2 * PX), round(cy + h / 2 * PX))).resize((W, H), Image.LANCZOS)); Q.append(f'az={AZ[v]},z={z},h={h},' + {'F': f'x={x}', 'S': f'y={-x}', 'B': f'x={-x}'}[v])
subprocess.run(['node', HERE + '/shoot.cjs', glb, out + '.r.png', str(W), str(H), *Q], check=True); o = Image.open(out + '.r.png'); I = Image.new('RGB', (W * len(T), H * 2))
for i, t in enumerate(T): I.paste(t, (i * W, 0))
I.paste(o, (0, H)); I.save(out); os.remove(out + '.r.png')
