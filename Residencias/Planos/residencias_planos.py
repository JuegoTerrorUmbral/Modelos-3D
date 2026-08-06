# -*- coding: utf-8 -*-
"""RESIDENCIAS ESTUDIANTILES - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.16:
    Tres bloques de 55 x 18 m · cinco pisos · 17 a 19 m
    Habitaciones individuales 3.5 x 4.5 · Dobles 4.5 x 5
    Cocina 8 x 10 · Sala 10 x 12 · Lavanderia 6 x 8

Los planos describen UN bloque tipo; los tres son iguales y se replican en
el mapa (ver README, supuesto S-03).
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

# 5 pisos de 3.50 = 17.50 m, dentro del rango 17-19 de la Guia seccion 17.
# La Guia seccion 4 fija 3.20 a 3.60 m de altura de piso en residencias.
ed = Edificio("Residencias", "RESIDENCIAS - BLOQUE TIPO", 55.00, 18.00,
              h_piso=3.50)


def planta_habitaciones(clave, titulo, cota, n0=1):
    """Planta tipo: doble crujia de habitaciones con pasillo central 2.50."""
    ind = [Sala("IND %d" % (n0 + i), 3.50) for i in range(8)]
    dob = [Sala("DOBLE %d" % (n0 + i), 4.50) for i in range(6)]
    return Nivel(clave, titulo, cota,
                 notas=["Individuales 3.50 x 4.50 m",
                        "Dobles 4.50 x 5.00 m"],
                 franjas=[
                     Franja(4.50, ind + [Sala("BANOS COMPARTIDOS")]),
                     Pasillo(2.50, "PASILLO CENTRAL  2.50 m"),
                     Franja(None, dob + [Nucleo(8.00, ascensores=1,
                                                servicio=False)]),
                 ])


ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=6.30,
          emergencias=[(2.0, 8.5, "EMERGENCIA"), (53.0, 8.5, "EMERGENCIA")],
          notas=["Zonas comunes del bloque",
                 "Cocina 8 x 10 · Sala 10 x 12 · Lavanderia 6 x 8"],
          franjas=[
              Franja(5.00, [Sala("VESTIBULO", 10.00),
                            Sala("CONSERJERIA", 5.00),
                            Sala("LAVANDERIA", 8.00),
                            Sala("BANOS", 6.00),
                            Sala("DEPOSITO", jugable=False)]),
              Pasillo(2.50, "PASILLO CENTRAL  2.50 m"),
              Franja(None, [Sala("SALA COMUN", 12.00),
                            Sala("COCINA COMUN", 10.00),
                            Sala("COMEDOR", 10.00),
                            Nucleo(8.00, ascensores=1, servicio=False)]),
          ]),
    planta_habitaciones("N1", "PISO 1  ·  Nivel +3.50", 3.50, 1),
    planta_habitaciones("N2", "PISO 2  ·  Nivel +7.00", 7.00, 9),
    planta_habitaciones("N3", "PISO 3  ·  Nivel +10.50", 10.50, 17),
    planta_habitaciones("N4", "PISO 4  ·  Nivel +14.00", 14.00, 25),
]


def main():
    print("RESIDENCIAS")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
