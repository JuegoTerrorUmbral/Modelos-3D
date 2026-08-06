# -*- coding: utf-8 -*-
"""Convierte a PNG y PDF los SVG de todas las carpetas <Edificio>/Planos."""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))

from convertir import convertir

total = 0
for nombre in sorted(os.listdir(RAIZ)):
    if nombre.startswith("_") or nombre.startswith("."):
        continue
    carpeta = os.path.join(RAIZ, nombre, "Planos")
    if not os.path.isdir(carpeta):
        continue
    svgs = sorted(f for f in os.listdir(carpeta) if f.lower().endswith(".svg"))
    if not svgs:
        continue
    print("%s (%d laminas)" % (nombre, len(svgs)))
    for s in svgs:
        hechos = convertir(os.path.join(carpeta, s))
        total += len(hechos)
        print("   %-28s %s" % (s, "ok" if len(hechos) == 2 else "PARCIAL"))
print("\n%d archivos PNG/PDF generados" % total)
