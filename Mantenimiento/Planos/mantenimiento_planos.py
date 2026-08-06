# -*- coding: utf-8 -*-
"""EDIFICIO DE MANTENIMIENTO - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.4:
    Planta 40 x 25 m · altura 7 m · un solo nivel
    Taller 20 x 20 · Bodega 10 x 15 · Garaje 12 x 15 · Cuarto de llaves 5 x 8

Su propio script de blockout ya razonaba que es una nave industrial de un solo
nivel, no un edificio de varios pisos.
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("Mantenimiento", "EDIFICIO DE MANTENIMIENTO", 40.00, 25.00,
              h_piso=7.00)

ed.niveles = [
    Nivel("N0", "PLANTA UNICA  ·  Nivel +0.00", 0.00, acceso=5.30,
          emergencias=[(2.0, 12.5, "EMERGENCIA"), (38.0, 12.5, "EMERGENCIA")],
          notas=["Nave de un solo nivel, 7.00 m de alto",
                 "Puerta industrial 4.00 x 5.00 en el garaje",
                 "Sin ascensor: no hay plantas superiores"],
          franjas=[
              Franja(8.00, [Sala("OFICINA DE JEFATURA", 6.00),
                            Sala("CUARTO DE LLAVES", 5.00,
                                 nota="tablero de llaves del campus"),
                            Sala("VESTIDORES", 6.00),
                            Sala("BANOS", 6.00),
                            Sala("COMEDOR DE PERSONAL")]),
              Pasillo(2.50, "PASILLO TECNICO  2.50 m"),
              Franja(None, [Sala("TALLER", 20.00,
                                 nota="banco de trabajo perimetral"),
                            Sala("BODEGA", 10.00),
                            Sala("GARAJE", 12.00,
                                 nota="puerta industrial 4.00 x 5.00")]),
          ]),
]


def main():
    print("MANTENIMIENTO")
    return generar_todo(ed, AQUI, con_techo=True)


if __name__ == "__main__":
    main()
