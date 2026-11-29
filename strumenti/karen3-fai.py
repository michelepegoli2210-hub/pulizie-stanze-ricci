# Karen nuova TUTTA INTERA (29/11/2026, 1.120.0; Michele: «questo filmato qui di Karen è molto bello, ha dei tacchi… io vorrei
# vederla tutta completa, perché altrimenti non ha senso, viene troppo tagliata… facciamole vedere anche i piedi»).
# Come karen2-fai.py, coi pezzi «ferma» in più, e senza ritaglio: il fotogramma intero (720x1280), dalla testa ai piedi.
#   <uscita>/saluto: saluto (0-239) + risaluto (240-391) + i pezzi «ferma» (treccia, giro + saluto, e ogni altra cartella di pieni/)
#   <uscita>/parla:  parla (240)
#   <uscita>/jv-lei.json (la scheda: v 2, figura «intera», saluto, risaluto, ferma) · <uscita>/saluto.json (i fotogrammi chiave)
#   python3 -I -B strumenti/karen3-fai.py <uscita>      (dalla cartella dove c'è pieni/, fatta con karen2-chiave.py)
import os, sys, json, numpy as np, cv2
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import karen2_taglia as tg
import attacco as at
OUT = sys.argv[1] if len(sys.argv) > 1 else 'outi'
X0, Y0, WC, HC, SFUMA = 0, 0, 720, 1280, 0          # niente ritaglio: tutta intera
tg.W, tg.H = 720, 1280                              # e la misura vera dei video: nessun fotogramma viene rifatto più piccolo
N, FERMI, MISTI, CODA = 104, 16, 10, 8              # il risaluto parte dal fotogramma N del saluto; fermi, dissolvenza, coda
OGNI = [25, 45]
MODO = 'deep' if hasattr(cv2, 'optflow') else 'dis'
def pieno(v, k): return cv2.cvtColor(cv2.imread(f'pieni/{v}/f{k:04d}.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
def V(v, k): return tg.taglia(pieno(v, k), X0, Y0, WC, HC, SFUMA)
def leggi(cart, k): return cv2.cvtColor(cv2.imread(f'{OUT}/{cart}/f{k:04d}.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
def scivola(a, b, w):
    F, err, buono = at.flusso_pulito(a, b, modo=MODO, liscio=2.0)
    (m,), _ = at.di_mezzo([at.premoltiplica(a)], [at.premoltiplica(b)], F, w)
    al = np.clip(m[..., 3:4], 0, 255) / 255
    col = np.where(al > 0.004, m[..., :3] / np.maximum(al, 0.004), 0)
    return np.clip(np.dstack([col, al * 255]) + 0.5, 0, 255).astype(np.uint8), float(np.hypot(F[..., 0], F[..., 1])[a[..., 3] > 128].mean())
def dolce(t): return t * t * (3 - 2 * t)
for c in ('saluto', 'parla'):
    os.makedirs(f'{OUT}/{c}', exist_ok=True)
    for f in os.listdir(f'{OUT}/{c}'): os.remove(os.path.join(OUT, c, f))
K = [0]
def scrivi(rgba, cart='saluto', k=None):
    n = K[0] if k is None else k
    cv2.imwrite(f'{OUT}/{cart}/f{n:04d}.png', cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    if k is None: K[0] += 1
def copia(k_da):   # lo stesso fotogramma già scritto, senza rifarlo (collegamento)
    os.link(f'{OUT}/saluto/f{k_da:04d}.png', f'{OUT}/saluto/f{K[0]:04d}.png'); K[0] += 1
# --- il saluto (0-239)
for k in range(240): scrivi(V('saluto', k))
POSA = 239; posa = leggi('saluto', POSA)
print('saluto scritto', flush=True)
# --- il risaluto (240-391): fermi sulla posa, dissolvenza che scivola fino al fotogramma N+j, poi i fotogrammi veri
for _ in range(FERMI): copia(POSA)
for j in range(MISTI):
    fr, sp = scivola(posa, leggi('saluto', N + j), dolce((j + 1) / (MISTI + 1))); scrivi(fr)
    print(f'  risaluto misto {j}: spostamento medio {sp:.1f} px', flush=True)
for i in range(N + MISTI, 240): copia(i)
BASE = K[0]; assert BASE == 392, BASE
# --- parla
for i in range(240): scrivi(V('parla', i), 'parla', i)
print('parla scritto', flush=True)
# --- i pezzi «ferma»
def pezzo(nome, arrivo_k, coda=0):
    inizio = K[0]
    arrivo = leggi('saluto', arrivo_k)
    for _ in range(FERMI): copia(POSA)
    sp = []
    for j in range(MISTI):
        fr, s = scivola(posa, V(nome, j), dolce((j + 1) / (MISTI + 1))); sp.append(s); scrivi(fr)
    for j in range(MISTI, 240 - MISTI): scrivi(V(nome, j))
    sp2 = []
    for j in range(MISTI):
        fr, s = scivola(V(nome, 240 - MISTI + j), arrivo, dolce((j + 1) / (MISTI + 1))); sp2.append(s); scrivi(fr)
    for i in range(coda): copia(i)          # il saluto intero attaccato (solo per «giro»)
    fine = K[0]
    for _ in range(CODA): copia(POSA)
    print(f'  {nome}: fotogrammi {inizio}-{K[0] - 1} ({(K[0] - inizio) / 24:.2f} s); spostamento medio in entrata {np.mean(sp):.1f} px, in uscita {np.mean(sp2):.1f} px', flush=True)
    return {"nome": nome, "da": round((inizio + FERMI - 2) / 24, 4), "a": round(fine / 24, 4), "gesti": round(fine / 24, 4)}, inizio
pezzi, chiavi = [], [0, 240]
ordine = [('treccia', POSA, 0), ('giro', 0, 240)] + [(n, POSA, 0) for n in sorted(os.listdir('pieni')) if n not in ('saluto', 'parla', 'giro', 'treccia')]
for nome, arr, coda in ordine:
    if not os.path.isdir(f'pieni/{nome}'): continue
    p, ini = pezzo(nome, arr, coda); pezzi.append(p); chiavi.append(ini)
T2 = 240 / 24
scheda = {"v": 2, "nome": "Karen col vestito nero", "figura": "intera",
          "saluto": {"da": 0, "a": T2, "gesti": 9.25},
          "risaluto": {"da": round(T2 + FERMI / 24, 4), "a": round(BASE / 24, 4), "gesti": round((240 + FERMI + MISTI + (212 - N - MISTI)) / 24, 3)},
          "ferma": {"ogni": OGNI, "pezzi": pezzi}}
json.dump(scheda, open(f'{OUT}/jv-lei.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({"chiavi": chiavi, "fotogrammi": K[0]}, open(f'{OUT}/saluto.json', 'w'))
print('totale', K[0], 'fotogrammi =', round(K[0] / 24, 2), 's · chiavi', chiavi, '·', json.dumps(scheda), flush=True)
