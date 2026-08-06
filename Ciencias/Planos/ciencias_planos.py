# -*- coding: utf-8 -*-
"""FACULTAD DE CIENCIAS - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.6:
    Planta 75 x 55 m · cuatro pisos
    Invernadero 25 x 18 · Fisica 14 x 18 · Optica 12 x 16
    Quimica 14 x 18 · Biologia 15 x 20 · Herbario 10 x 14
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

# Altura de piso 5.00 m: la Guia seccion 4 pide 4.50 a 5.50 para laboratorios.
ed = Edificio("Ciencias", "FACULTAD DE CIENCIAS", 75.00, 55.00, h_piso=5.00)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=9.30,
          emergencias=[(2.5, 27.5, "EMERGENCIA"), (72.5, 27.5, "EMERGENCIA")],
          notas=["Invernadero 25 x 18 m, cubierta de vidrio",
                 "Campanas de extraccion en quimica"],
          franjas=[
              # bandas ajustadas para que el invernadero tenga sus 18.00 m de
              # fondo oficiales, no el resto que sobre
              Franja(None, [Sala("VESTIBULO", 18.00),
                            Sala("RECEPCION", 8.00),
                            Sala("SALA DE ESTUDIANTES", 14.00),
                            Sala("BANOS", 12.00),
                            Sala("CUARTO DE GASES", jugable=False)]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(18.00, [Sala("QUIMICA", 14.00), Sala("OPTICA", 12.00),
                             Nucleo(9.00), Sala("FISICA", 14.00),
                             Sala("PREPARACION")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(18.00, [Sala("INVERNADERO", 25.00,
                                 nota="25 x 18 m · cubierta de vidrio"),
                             Sala("HERBARIO", 10.00),
                             Sala("BIOLOGIA", 15.00),
                             Sala("BODEGA DE REACTIVOS", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +5.00", 5.00,
          notas=["Laboratorios docentes"],
          franjas=[
              Franja(12.00, [Sala("LAB. QUIMICA 1", 16.00),
                             Sala("LAB. QUIMICA 2", 16.00),
                             Sala("LAB. FISICA 1", 16.00),
                             Sala("BANOS", 12.00),
                             Sala("DEPOSITO", jugable=False)]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(16.00, [Sala("AULA 1", 12.00), Sala("AULA 2", 12.00),
                             Nucleo(9.00), Sala("AULA 3", 12.00),
                             Sala("SALA DE COMPUTO")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("LAB. BIOLOGIA 1", 20.00),
                            Sala("LAB. BIOLOGIA 2", 18.00),
                            Sala("MICROSCOPIA", 14.00),
                            Sala("CAMARA DE CULTIVO", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +10.00", 10.00,
          notas=["Investigacion y departamentos"],
          franjas=[
              Franja(12.00, [Sala("LAB. DE INVESTIGACION A", 18.00),
                             Sala("LAB. DE INVESTIGACION B", 18.00),
                             Sala("SALA DE INSTRUMENTOS", 14.00),
                             Sala("BANOS", 12.00),
                             Sala("DEPOSITO", jugable=False)]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(16.00, [Sala("DEPARTAMENTO DE FISICA", 16.00),
                             Sala("DEPARTAMENTO DE QUIMICA", 16.00),
                             Nucleo(9.00),
                             Sala("DEPARTAMENTO DE BIOLOGIA", 16.00),
                             Sala("SECRETARIA")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                            Sala("OFICINA 3", 4.00), Sala("OFICINA 4", 4.00),
                            Sala("OFICINA 5", 4.00), Sala("OFICINA 6", 4.00),
                            Sala("SALA DE PROFESORES", 14.00),
                            Sala("ARCHIVO CIENTIFICO")]),
          ]),
    Nivel("N3", "PISO 3  ·  Nivel +15.00", 15.00,
          notas=["Direccion, posgrado y observatorio"],
          franjas=[
              Franja(12.00, [Sala("DECANATO", 16.00),
                             Sala("SALA DE JUNTAS", 14.00),
                             Sala("ADMINISTRACION", 14.00),
                             Sala("BANOS", 12.00), Sala("ESPERA")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(16.00, [Sala("AULA DE POSGRADO", 16.00),
                             Sala("SALA DE TESIS", 14.00), Nucleo(9.00),
                             Sala("SEMINARIO", 14.00),
                             Sala("BIBLIOTECA CIENTIFICA")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("OBSERVATORIO", 18.00,
                                 nota="acceso a cubierta"),
                            Sala("LAB. DE POSGRADO", 18.00),
                            Sala("SALA DE COLECCIONES", 16.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("CIENCIAS")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
