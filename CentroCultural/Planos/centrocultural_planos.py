# -*- coding: utf-8 -*-
"""CENTRO CULTURAL Y MEMORIAL - planos de diseno.

Definitivo seccion 10.18:
    Edificio 30 x 20 m · dos pisos
    Plaza memorial 25 x 20 m · Sala de investigacion diurna
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("CentroCultural", "CENTRO CULTURAL Y MEMORIAL", 30.00, 20.00,
              h_piso=4.50)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=6.30,
          emergencias=[(28.0, 10.0, "EMERGENCIA")],
          notas=["Sala de investigacion diurna",
                 "Da a la plaza memorial 25 x 20 m (ver Plaza/Planos)"],
          franjas=[
              Franja(8.00, [Sala("VESTIBULO", 10.00),
                            Sala("RECEPCION", 5.00),
                            Sala("BANOS")]),
              Pasillo(2.50, "PASILLO  2.50 m"),
              Franja(None, [Sala("SALA DE INVESTIGACION", 12.00,
                                 nota="uso diurno"),
                            Sala("SALA DE MEMORIA", 10.00),
                            Nucleo(6.00, ascensores=1, servicio=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.50", 4.50,
          notas=["Archivo documental y taller"],
          franjas=[
              Franja(8.00, [Sala("ARCHIVO DOCUMENTAL", 12.00),
                            Sala("SALA DE CONSULTA", 8.00),
                            Sala("BANOS")]),
              Pasillo(2.50, "PASILLO  2.50 m"),
              Franja(None, [Sala("TALLER DE MEMORIA", 12.00),
                            Sala("OFICINA", 5.00),
                            Nucleo(6.00, ascensores=1, servicio=False)]),
          ]),
]


def main():
    print("CENTRO CULTURAL")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
