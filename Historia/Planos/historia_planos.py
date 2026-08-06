# -*- coding: utf-8 -*-
"""FACULTAD DE HISTORIA - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.12:
    Planta 50 x 40 m · tres pisos
    Hemeroteca 15 x 18 · Mapoteca 12 x 15
    Archivo fotografico 10 x 12 · Museo 15 x 20
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("Historia", "FACULTAD DE HISTORIA", 50.00, 40.00, h_piso=4.50)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=8.30,
          emergencias=[(2.0, 20.0, "EMERGENCIA"), (48.0, 20.0, "EMERGENCIA")],
          notas=["Museo 15 x 20 m", "Acceso principal por el sur"],
          franjas=[
              Franja(10.00, [Sala("VESTIBULO", 16.00),
                             Sala("RECEPCION", 6.00),
                             Sala("TIENDA DEL MUSEO", 8.00),
                             Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(20.00, [Sala("MUSEO", 15.00,
                                  nota="sala de exposicion permanente"),
                             Sala("SALA TEMPORAL", 12.00), Nucleo(8.00),
                             Sala("DEPOSITO DE COLECCION", 10.00,
                                  jugable=False),
                             Sala("RESTAURACION")]),
              Pasillo(2.50, "PASILLO NORTE  2.50 m"),
              Franja(None, [Sala("AULA 1", 10.00), Sala("AULA 2", 10.00),
                            Sala("SALA DE ESTUDIO", 12.00),
                            Sala("CUARTO DE MAQUINAS", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.50", 4.50,
          notas=["Hemeroteca 15 x 18 m", "Mapoteca 12 x 15 m"],
          franjas=[
              Franja(18.00, [Sala("HEMEROTECA", 15.00),
                             Sala("MAPOTECA", 12.00), Nucleo(8.00),
                             Sala("ARCHIVO FOTOGRAFICO", 10.00),
                             Sala("SALA DE CONSULTA")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(None, [Sala("AULA 3", 10.00), Sala("AULA 4", 10.00),
                            Sala("SEMINARIO", 12.00),
                            Sala("BANOS", 8.00),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +9.00", 9.00,
          notas=["Direccion, departamentos e investigacion"],
          franjas=[
              Franja(10.00, [Sala("DIRECCION", 12.00),
                             Sala("SALA DE JUNTAS", 10.00),
                             Sala("ADMINISTRACION", 10.00),
                             Sala("ESPERA")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(12.00, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                             Sala("OFICINA 3", 4.00), Nucleo(8.00),
                             Sala("BANOS", 8.00),
                             Sala("SECRETARIA")]),
              Pasillo(2.50, "PASILLO NORTE  2.50 m"),
              Franja(None, [Sala("CENTRO DE INVESTIGACION", 16.00),
                            Sala("SALA DE TESIS", 12.00),
                            Sala("BIBLIOTECA DE FACULTAD", 14.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("HISTORIA")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
