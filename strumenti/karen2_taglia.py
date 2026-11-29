# un fotogramma intero (720x1280 RGBA) → la misura dell'app (540x960) con un ritaglio 9:16
#   taglia(rgba uint8, x0, y0, wc, hc, sfuma) -> rgba uint8 540x960
import numpy as np, cv2
W, H = 540, 960
def taglia(rgba, x0, y0, wc, hc, sfuma=0):
    f = rgba.astype(np.float32)
    a = f[..., 3:4] / 255
    pm = np.dstack([f[..., :3] * a, f[..., 3:4]])
    # il ritaglio può uscire dal fotogramma (sopra): lì è vuoto
    Hs, Ws = pm.shape[:2]
    tela = np.zeros((hc, wc, 4), np.float32)
    sx0, sy0 = max(0, x0), max(0, y0); sx1, sy1 = min(Ws, x0 + wc), min(Hs, y0 + hc)
    tela[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = pm[sy0:sy1, sx0:sx1]
    inter = cv2.INTER_AREA if wc > W else cv2.INTER_CUBIC
    r = cv2.resize(tela, (W, H), interpolation=inter)
    al = np.clip(r[..., 3:4] / 255, 0, 1)
    col = np.where(al > 0.004, r[..., :3] / np.maximum(al, 0.004), 0)
    if sfuma:   # ai due lati sfuma: un braccio che esce non viene tagliato di netto
        x = np.arange(W, dtype=np.float32)
        s = np.clip(np.minimum(x, W - 1 - x) / float(sfuma), 0, 1)
        al = al * (s * s * (3 - 2 * s))[None, :, None]
    return np.clip(np.dstack([col, al * 255]) + 0.5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    import sys
    from PIL import Image
    src, dst, x0, y0, wc, hc = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
    sf = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    im = np.asarray(Image.open(src).convert('RGBA'))
    Image.fromarray(taglia(im, x0, y0, wc, hc, sf), 'RGBA').save(dst)
    print(dst)
