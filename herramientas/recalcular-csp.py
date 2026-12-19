#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recalcula los hashes sha256 de los <script> en linea de index.html y los
escribe en la Content-Security-Policy.  Uso:   python recalcular-csp.py [ruta/index.html]
Hay que ejecutarlo SIEMPRE que se cambie una sola letra dentro de un <script> de index.html;
si no, el navegador bloquea ese script y la app no arranca."""
import base64, hashlib, io, os, re, sys

ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")
html = io.open(ruta, encoding="utf-8", newline="").read()

scripts = re.findall(r"<script>([\s\S]*?)</script>", re.sub(r"<!--[\s\S]*?-->", "", html))          # solo los que NO tienen src
hashes = []
for s in scripts:
    h = "'sha256-" + base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode() + "'"
    if h not in hashes: hashes.append(h)

m = re.search(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(">)', html)
if not m: sys.exit("No encuentro la etiqueta <meta http-equiv=\"Content-Security-Policy\"> en " + ruta)
csp = re.sub(r"\s*'sha256-[A-Za-z0-9+/=]+'", "", m.group(2))
if "'wasm-unsafe-eval'" not in csp: sys.exit("La politica no tiene 'wasm-unsafe-eval' en script-src: no la toco.")
csp = csp.replace("'wasm-unsafe-eval'", "'wasm-unsafe-eval' " + " ".join(hashes), 1)
nuevo = html[:m.start(2)] + csp + html[m.end(2):]

if nuevo == html:
    print("Nada que cambiar: los %d hashes ya estaban al dia." % len(hashes))
else:
    io.open(ruta, "w", encoding="utf-8", newline="").write(nuevo)
    print("Hecho: %d scripts en linea, hashes actualizados en %s" % (len(scripts), ruta))
for h in hashes: print("  ", h)
