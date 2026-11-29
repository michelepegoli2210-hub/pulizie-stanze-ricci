# Karen nuova (29/11/2026) · dai fotogrammi interi senza sfondo (pieni/saluto, pieni/parla: chiave.py) ai fotogrammi del pacco:
#   out/saluto: il saluto (parte di spalle, si gira, due baci, ferma di fronte) e DOPO, nello stesso filmato, il «risaluto»
#               (ferma di fronte → due baci → ferma): è il pezzo che si vede quando la tocchi, così non salta di spalle.
#   out/parla:  parla (parte e finisce nella stessa posa ferma)
# Il risaluto: qualche fotogramma fermo sulla posa (l'app si ferma lì), poi una dissolvenza corta dalla posa ai fotogrammi veri
# di quando è appena girata (prima che alzi la mano), poi i fotogrammi veri fino alla fine.
import os, sys, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from karen2_taglia import taglia
X0, Y0, WC, HC, SFUMA = 112, 27, 495, 880, 20      # il ritaglio 9:16: dalla testa a sopra le ginocchia
N, FERMI, MISTI = 104, 16, 10                      # il risaluto: da che fotogramma del saluto, quanti fermi, quanti di dissolvenza
def leggi(v, k): return cv2.cvtColor(cv2.imread(f'pieni/{v}/f{k:04d}.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
def scrivi(cart, k, rgba): cv2.imwrite(f'{cart}/f{k:04d}.png', cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 3])
def mescola(a, b, w):   # da a (w=0) a b (w=1), col colore moltiplicato per la trasparenza
    fa, fb = a.astype(np.float32), b.astype(np.float32)
    pa = np.dstack([fa[..., :3] * fa[..., 3:4] / 255, fa[..., 3:4]]); pb = np.dstack([fb[..., :3] * fb[..., 3:4] / 255, fb[..., 3:4]])
    m = pa * (1 - w) + pb * w; al = m[..., 3:4] / 255
    col = np.where(al > 0.004, m[..., :3] / np.maximum(al, 0.004), 0)
    return np.clip(np.dstack([col, m[..., 3:4]]) + 0.5, 0, 255).astype(np.uint8)
for c in ('out/saluto', 'out/parla'): os.makedirs(c, exist_ok=True)
sal = [taglia(leggi('saluto', k), X0, Y0, WC, HC, SFUMA) for k in range(240)]
k = 0
for f in sal: scrivi('out/saluto', k, f); k += 1
posa = sal[239]
for _ in range(FERMI): scrivi('out/saluto', k, posa); k += 1
# la dissolvenza «che scivola» (attacco.py): ogni punto di lei va dal posto che ha nella posa al posto che ha nel fotogramma
# vero mentre il colore passa dall'uno all'altro: niente doppio contorno attorno alla testa
import attacco as at
MODO = 'deep' if hasattr(cv2, 'optflow') else 'dis'
def scivola(a, b, w):
    F, err, buono = at.flusso_pulito(a, b, modo=MODO, liscio=2.0)
    (m,), _ = at.di_mezzo([at.premoltiplica(a)], [at.premoltiplica(b)], F, w)
    al = np.clip(m[..., 3:4], 0, 255) / 255
    col = np.where(al > 0.004, m[..., :3] / np.maximum(al, 0.004), 0)
    return np.clip(np.dstack([col, al * 255]) + 0.5, 0, 255).astype(np.uint8), float(np.hypot(F[..., 0], F[..., 1])[a[..., 3] > 128].mean())
for j in range(MISTI):
    t = (j + 1) / (MISTI + 1); w = t * t * (3 - 2 * t)
    fr, sp = scivola(posa, sal[N + j], w)
    print(f'  misto {j}: peso {w:.2f}, spostamento medio {sp:.1f} px', flush=True)
    scrivi('out/saluto', k, fr); k += 1
for i in range(N + MISTI, 240): scrivi('out/saluto', k, sal[i]); k += 1
tot = k
for i in range(240): scrivi('out/parla', i, taglia(leggi('parla', i), X0, Y0, WC, HC, SFUMA))
T2 = 240 / 24
scheda = {"v": 2, "nome": "Karen col vestito nero",
          "saluto": {"da": 0, "a": T2, "gesti": 9.25},
          "risaluto": {"da": round(T2 + FERMI / 24, 4), "a": round(tot / 24, 4), "gesti": round((240 + FERMI + MISTI + (212 - N - MISTI)) / 24, 3)}}
json.dump(scheda, open('out/jv-lei.json', 'w'), ensure_ascii=False)
json.dump({"chiavi": [0, 240], "fotogrammi": tot}, open('out/saluto.json', 'w'))
print('saluto', tot, 'fotogrammi =', round(tot / 24, 3), 's ·', json.dumps(scheda))
