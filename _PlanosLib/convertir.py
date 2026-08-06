# -*- coding: utf-8 -*-
"""Convierte los SVG de una carpeta Planos a PNG (vista previa) y PDF (revision).

Usa Chrome en modo headless, que ya esta instalado; no hace falta Inkscape.
El SVG se envuelve en un HTML para que Chrome respete el tamano exacto.

Uso:  python convertir.py <carpeta_planos>
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME):
    CHROME = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: {w}px {h}px; margin: 0; }}
html,body {{ margin:0; padding:0; background:#fff; }}
svg {{ display:block; }}
</style></head><body>{svg}</body></html>"""


def medidas(svg):
    w = re.search(r'width="([\d.]+)"', svg)
    h = re.search(r'height="([\d.]+)"', svg)
    return float(w.group(1)), float(h.group(1))


def convertir(ruta_svg, png=True, pdf=True):
    with open(ruta_svg, encoding="utf-8") as fh:
        svg = fh.read()
    w, h = medidas(svg)
    # absoluta: Chrome resuelve las rutas de salida contra SU directorio de
    # trabajo, no contra el nuestro
    base = os.path.splitext(os.path.abspath(ruta_svg))[0]
    tmp = os.path.join(tempfile.gettempdir(),
                       "plano_%s.html" % os.path.basename(base))
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(HTML.format(w=int(w), h=int(h), svg=svg))
    url = "file:///" + tmp.replace("\\", "/")
    # perfil propio: si no, Chrome se conecta a la instancia que el usuario ya
    # tenga abierta, no hace nada y deja el archivo viejo en su sitio
    perfil = tempfile.mkdtemp(prefix="planos_chrome_")
    comunes = ["--headless=new", "--disable-gpu", "--no-sandbox",
               "--hide-scrollbars", "--force-device-scale-factor=1",
               "--virtual-time-budget=4000",
               "--user-data-dir=" + perfil]

    def correr(out, extra):
        antes = os.path.getmtime(out) if os.path.exists(out) else None
        subprocess.run([CHROME] + comunes + extra + [url],
                       capture_output=True, timeout=120)
        if not os.path.exists(out):
            return None
        if antes is not None and os.path.getmtime(out) == antes:
            return None          # Chrome no lo reescribio: no es un exito
        return out

    hechos = []
    if png:
        r = correr(base + ".png",
                   ["--window-size=%d,%d" % (int(w), int(h)),
                    "--screenshot=" + base + ".png"])
        if r:
            hechos.append(r)
    if pdf:
        r = correr(base + ".pdf",
                   ["--print-to-pdf-no-header", "--no-pdf-header-footer",
                    "--print-to-pdf=" + base + ".pdf"])
        if r:
            hechos.append(r)
    for f in (tmp,):
        try:
            os.remove(f)
        except OSError:
            pass
    shutil.rmtree(perfil, ignore_errors=True)
    return hechos


def main(carpeta):
    svgs = sorted(f for f in os.listdir(carpeta) if f.lower().endswith(".svg"))
    if not svgs:
        print("no hay SVG en", carpeta)
        return
    total = []
    for s in svgs:
        hechos = convertir(os.path.join(carpeta, s))
        total.extend(hechos)
        print("  %-26s -> %s" % (s, ", ".join(os.path.basename(h) for h in hechos)
                                 or "FALLO"))
    print("\n%d archivos generados" % len(total))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
