# -*- coding: utf-8 -*-
"""SODA - planos de diseno.

Definitivo seccion 10.14:
    Planta 35 x 25 m · Comedor 20 x 18 · Cocina 10 x 12 · Bodega 6 x 8

Edificio exento de un solo nivel. La soda interior de Estudios Generales
(15 x 12 m) es otra cosa y esta en Generales/Planos.
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("Soda", "SODA DEL CAMPUS", 35.00, 25.00, h_piso=4.50)

ed.niveles = [
    Nivel("N0", "PLANTA UNICA  ·  Nivel +0.00", 0.00, acceso=12.00,
          emergencias=[(2.0, 12.5, "EMERGENCIA"), (33.0, 12.5, "EMERGENCIA")],
          notas=["Comedor 20 x 18 m", "Cocina 10 x 12 m",
                 "Un solo nivel, 4.50 m de alto"],
          franjas=[
              Franja(18.00, [Sala("COMEDOR", 20.00,
                                  nota="mesas de 4 · barra de servicio"),
                             Sala("BARRA Y CAJA", 5.00, uso="circulacion"),
                             Sala("COCINA", 9.00)]),
              Pasillo(2.20, "PASILLO DE SERVICIO  2.20 m"),
              Franja(None, [Sala("BANOS", 8.00),
                            Sala("BODEGA", 6.00),
                            Sala("CAMARA FRIA", 5.00, jugable=False),
                            Sala("VESTIDORES DE PERSONAL", 6.00),
                            Sala("CUARTO DE BASURA", jugable=False)]),
          ]),
]


def main():
    print("SODA")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
