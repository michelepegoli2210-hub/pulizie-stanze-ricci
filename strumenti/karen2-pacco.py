# 1.119.0 · il «pacco» nuovo di Karen: uno zip SENZA compressione coi sei file (l'app lo legge da sé, karenZip): la scheda
# (jv-lei.json: i pezzi del filmato), le due foto ferme (di spalle = da dove parte il saluto; di fronte), il viso, i due filmati.
# Resta FUORI dal sito e da GitHub: lo carica Michele sul suo telefono (Altro → «Carica il file di Karen»).
#   python3 -I strumenti/karen2-pacco.py <cartella coi file finiti> <uscita.zip>
import sys, zipfile, os, json
NOMI = ["jv-lei.json", "jv-lei-inizio.webp", "jv-lei-ferma.webp", "jv-lei-viso.webp", "jv-lei-saluto-3d.webm", "jv-lei-parla-3d.webm"]
da, out = sys.argv[1], sys.argv[2]
s = json.load(open(os.path.join(da, "jv-lei.json"), encoding="utf-8")); assert s.get("v") == 2 and s["saluto"]["a"] > s["saluto"]["da"]
with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:
    for n in NOMI: z.write(os.path.join(da, n), n)
with zipfile.ZipFile(out) as z: print(out, os.path.getsize(out), [(i.filename, i.file_size, i.compress_type) for i in z.infolist()])
