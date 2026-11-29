# Karen nuova (29/11/2026): i due video di Flow col verde dietro → fotogrammi interi 720x1280 senza sfondo (RGBA), uno per file.
#   python3 -I -B strumenti/karen2-chiave.py <video> <cartella>     (es. … saluto.mp4 pieni/saluto)
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import verde
W, H = 720, 1280
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
n = W * H * 3; k = 0; prec = None
while True:
    buf = p.stdout.read(n)
    if len(buf) < n: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    rgba = verde.ritaglia(fr).astype(np.float32)
    m = rgba[..., 3] / 255
    # niente tremolio del bordo dove sta ferma (come negli altri filmati)
    if prec is not None:
        fermo = np.abs(m - prec) < 0.12
        m = np.where(fermo, 0.65 * prec + 0.35 * m, m)
    prec = m.copy()
    fin = np.dstack([rgba[..., :3], np.clip(m * 255, 0, 255)])
    cv2.imwrite(os.path.join(out, f"f{k:04d}.png"), cv2.cvtColor(np.clip(fin + 0.5, 0, 255).astype(np.uint8), cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    k += 1
p.stdout.close(); p.wait()
print(out, k, "fotogrammi")
