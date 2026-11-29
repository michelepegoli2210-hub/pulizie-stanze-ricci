# Karen tutta intera (1.120.0): dai fotogrammi di karen3-fai.py ai sei file del pacco (poi karen2-pacco.py fa lo zip).
#   python3 -I -B strumenti/karen3-codifica.py <cartella dei fotogrammi> <cartella dei file finiti> [crf] [il viso nel tondo .webp]
# I fotogrammi chiave: all'inizio di ogni pezzo E dove ogni pezzo finisce («a»): lì l'app mette in pausa e torna a quel
# punto preciso; se non fosse un fotogramma chiave il telefono dovrebbe rifare tutto il pezzo (anche 20 secondi) per niente.
import os, sys, json, subprocess, shutil
da, out = sys.argv[1], sys.argv[2]; crf = sys.argv[3] if len(sys.argv) > 3 else '32'
os.makedirs(out, exist_ok=True)
sc = json.load(open(f'{da}/jv-lei.json', encoding='utf-8')); sj = json.load(open(f'{da}/saluto.json'))
tot = sj['fotogrammi']; assert len(os.listdir(f'{da}/saluto')) == tot, (len(os.listdir(f'{da}/saluto')), tot)
pezzi = [sc['saluto'], sc['risaluto']] + sc.get('ferma', {}).get('pezzi', [])
chiavi = sorted(set(sj['chiavi']) | {round(p['a'] * 24) for p in pezzi if round(p['a'] * 24) < tot})
tempi = ','.join('0' if k == 0 else f'{k / 24 - 0.002:.3f}' for k in chiavi)
print('fotogrammi', tot, '· chiavi', chiavi, '·', tempi, flush=True)
base = ['ffmpeg', '-v', 'error', '-y', '-framerate', '24']
vp9 = ['-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', crf, '-row-mt', '1', '-deadline', 'good', '-cpu-used', '2', '-auto-alt-ref', '0', '-g', '9999', '-an']
subprocess.run(base + ['-i', f'{da}/saluto/f%04d.png'] + vp9 + ['-force_key_frames', tempi, f'{out}/jv-lei-saluto-3d.webm'], check=True); print('saluto codificato', os.path.getsize(f'{out}/jv-lei-saluto-3d.webm'), flush=True)
subprocess.run(base + ['-i', f'{da}/parla/f%04d.png'] + vp9 + [f'{out}/jv-lei-parla-3d.webm'], check=True); print('parla codificato', os.path.getsize(f'{out}/jv-lei-parla-3d.webm'), flush=True)
# controllo: quanti fotogrammi e dove sono i fotogrammi chiave
r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', f'{out}/jv-lei-saluto-3d.webm'], capture_output=True, text=True, check=True).stdout.strip().split('\n')
veri = [i for i, l in enumerate(r) if 'K' in l.split(',')[1]]
print('nel file:', len(r), 'fotogrammi · chiavi ai fotogrammi', veri, flush=True)
assert len(r) == tot and veri == chiavi, 'i fotogrammi chiave non sono dove devono'
from PIL import Image
for k, n in ((0, 'jv-lei-inizio.webp'), (239, 'jv-lei-ferma.webp')):
    Image.open(f'{da}/saluto/f{k:04d}.png').convert('RGBA').save(f'{out}/{n}', 'WEBP', quality=90, method=6)
viso = sys.argv[4] if len(sys.argv) > 4 else 'finiti/jv-lei-viso.webp'   # il viso nel tondo (fai-viso-jarvis.py): se c'è già, è lo stesso
if os.path.isfile(viso): shutil.copy(viso, f'{out}/jv-lei-viso.webp')
else: print('MANCA il viso nel tondo: fallo con fai-viso-jarvis.py e mettilo in', out, flush=True)
shutil.copy(f'{da}/jv-lei.json', f'{out}/jv-lei.json')
print('FINITO', {n: os.path.getsize(f'{out}/{n}') for n in sorted(os.listdir(out))}, flush=True)
