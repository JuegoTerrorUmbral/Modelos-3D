# -*- coding: utf-8 -*-
"""ESTUDIOS GENERALES - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.2:
    Planta 70 x 45 m · cinco niveles contando sotano · 19 a 22 m
    Sotano 60 x 35 · Auditorio parcial 20 x 18 · Soda 15 x 12 · Aulas 8 x 10
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

# 4 pisos de 5.00 = 20.00 m, dentro del rango 19-22 de la Guia seccion 17
ed = Edificio("Generales", "ESTUDIOS GENERALES", 70.00, 45.00, h_piso=5.00)

ed.niveles = [
    Nivel("S1", "SOTANO  ·  Nivel -5.00", -5.00, w=60.00, h=35.00,
          ventanas=False,
          notas=["Sotano 60 x 35 m", "Parqueo y servicios"],
          franjas=[
              Franja(14.00, [Sala("PARQUEO SUBTERRANEO", 34.00),
                             Sala("BODEGA GENERAL", 12.00),
                             Sala("CUARTO DE BOMBAS", jugable=False)]),
              Pasillo(2.50, "PASILLO DE SERVICIO  2.50 m"),
              Franja(None, [Sala("SALA DE MAQUINAS", 14.00, jugable=False),
                            Sala("TABLEROS", 10.00, jugable=False),
                            Nucleo(8.00, ascensores=1),
                            Sala("ARCHIVO GENERAL", 12.00),
                            Sala("DEPOSITO")]),
          ]),
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=8.30,
          emergencias=[(2.0, 20.0, "EMERGENCIA"), (68.0, 20.0, "EMERGENCIA")],
          notas=["Soda 15 x 12 m", "Acceso principal por el sur",
                 "Fachada del Arbol del Conocimiento"],
          franjas=[
              Franja(12.00, [Sala("VESTIBULO", 16.00), Sala("SODA", 15.00),
                             Sala("COCINA DE SODA", 10.00),
                             Sala("BODEGA DE SODA", 6.00),
                             Sala("BANOS")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(12.00, [Sala("AULA 1", 10.00), Sala("AULA 2", 10.00),
                             Nucleo(8.00), Sala("AULA 3", 10.00),
                             Sala("SALA DE ESTUDIO")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("AUDITORIO PARCIAL", 20.00),
                            Sala("VESTIBULO DE AUDITORIO", 10.00,
                                 uso="circulacion"),
                            Sala("AULA 4", 10.00), Sala("AULA 5", 10.00),
                            Sala("CUARTO TECNICO", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +5.00", 5.00,
          notas=["Planta de aulas 8 x 10 m"],
          franjas=[
              Franja(12.00, [Sala("AULA 6", 10.00), Sala("AULA 7", 10.00),
                             Sala("AULA 8", 10.00), Sala("AULA 9", 10.00),
                             Sala("SALA DE COMPUTO")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(12.00, [Sala("AULA 10", 10.00), Sala("AULA 11", 10.00),
                             Nucleo(8.00), Sala("BANOS", 10.00),
                             Sala("AULA 12")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("AULA 13", 10.00), Sala("AULA 14", 10.00),
                            Sala("AULA 15", 10.00),
                            Sala("SALA DE PROFESORES", 12.00),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +10.00", 10.00,
          notas=["Departamentos y seminarios"],
          franjas=[
              Franja(12.00, [Sala("SEMINARIO A", 12.00),
                             Sala("SEMINARIO B", 12.00),
                             Sala("AULA 16", 10.00), Sala("AULA 17", 10.00),
                             Sala("SALA DE REUNIONES")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(12.00, [Sala("DEPARTAMENTO DE LETRAS", 14.00),
                             Sala("DEPARTAMENTO DE FILOSOFIA", 12.00),
                             Nucleo(8.00), Sala("BANOS", 10.00),
                             Sala("SECRETARIA")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                            Sala("OFICINA 3", 4.00), Sala("OFICINA 4", 4.00),
                            Sala("OFICINA 5", 4.00),
                            Sala("SALA DE PROFESORES", 12.00),
                            Sala("ARCHIVO")]),
          ]),
    Nivel("N3", "PISO 3  ·  Nivel +15.00", 15.00,
          notas=["Direccion academica"],
          franjas=[
              Franja(12.00, [Sala("DIRECCION", 14.00),
                             Sala("SALA DE JUNTAS", 14.00),
                             Sala("SALA DE CONFERENCIAS", 20.00),
                             Sala("ESPERA")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(12.00, [Sala("ADMINISTRACION", 14.00),
                             Sala("REGISTRO", 12.00), Nucleo(8.00),
                             Sala("BANOS", 10.00), Sala("TESORERIA")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("BIBLIOTECA DE FACULTAD", 20.00),
                            Sala("SALA DE TESIS", 12.00),
                            Sala("AULA DE POSGRADO", 12.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("ESTUDIOS GENERALES")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
