# -*- coding: utf-8 -*-
"""FACULTAD DE INGENIERIA - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.5:
    Edificio 85 x 60 m · cuatro pisos
    Taller 50 x 35 (8 m de alto) · Taller mecanico 25 x 30
    Materiales 15 x 18 · Electrica 16 x 20 · Electronica 14 x 18
    Robotica 18 x 22 · Prototipos 14 x 18
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

# 4 pisos de 4.50 = 18.00 m. El taller de la planta baja es de doble altura
# (8.00 m, Definitivo 10.5), por lo que ocupa N0 y parte de N1.
ed = Edificio("Ingenieria", "FACULTAD DE INGENIERIA", 85.00, 60.00, h_piso=4.50)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=9.30,
          emergencias=[(2.5, 30.0, "EMERGENCIA"), (82.5, 30.0, "EMERGENCIA"),
                       (42.5, 57.5, "SALIDA DE TALLER")],
          notas=["Taller 50 x 35 m, doble altura 8.00 m",
                 "Puerta industrial 4.00 x 5.00 en fachada norte"],
          franjas=[
              Franja(12.00, [Sala("VESTIBULO", 18.00),
                             Sala("RECEPCION", 8.00),
                             Sala("SALA DE ESTUDIANTES", 14.00),
                             Sala("BANOS", 12.00),
                             Sala("CUARTO DE MAQUINAS", jugable=False)]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(8.00, [Sala("MATERIALES", 15.00),
                            Sala("PROTOTIPOS", 14.00), Nucleo(9.00),
                            Sala("ELECTRONICA", 14.00),
                            Sala("BODEGA DE TALLER", jugable=False)]),
              Pasillo(3.50, "PASILLO DE TALLERES  3.50 m"),
              Franja(None, [Sala("TALLER PRINCIPAL", 50.00,
                                 nota="doble altura 8.00 m"),
                            Sala("TALLER MECANICO", 25.00),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.50", 4.50,
          notas=["Vacio sobre el taller principal",
                 "Laboratorios de especialidad"],
          franjas=[
              Franja(12.00, [Sala("ELECTRICA", 16.00),
                             Sala("ROBOTICA", 18.00),
                             Sala("LABORATORIO DE CONTROL", 14.00),
                             Sala("BANOS", 12.00),
                             Sala("DEPOSITO", jugable=False)]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(8.00, [Sala("AULA 1", 12.00), Sala("AULA 2", 12.00),
                            Nucleo(9.00), Sala("AULA 3", 12.00),
                            Sala("SALA DE COMPUTO")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("VACIO SOBRE EL TALLER", 50.00,
                                 jugable=False, uso="",
                                 nota="doble altura · sin forjado"),
                            Sala("GRADA TECNICA", 25.00),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +9.00", 9.00,
          notas=["Laboratorios y aulas"],
          franjas=[
              Franja(12.00, [Sala("LAB. DE MATERIALES", 16.00),
                             Sala("LAB. DE FLUIDOS", 16.00),
                             Sala("LAB. DE ESTRUCTURAS", 16.00),
                             Sala("BANOS", 12.00),
                             Sala("DEPOSITO", jugable=False)]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(12.00, [Sala("AULA 4", 12.00), Sala("AULA 5", 12.00),
                             Nucleo(9.00), Sala("AULA 6", 12.00),
                             Sala("AULA 7")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("SALA DE DIBUJO", 20.00),
                            Sala("SALA DE PROYECTOS", 18.00),
                            Sala("SEMINARIO", 14.00),
                            Sala("SALA DE PROFESORES", 14.00),
                            Sala("ARCHIVO TECNICO")]),
          ]),
    Nivel("N3", "PISO 3  ·  Nivel +13.50", 13.50,
          notas=["Direccion, departamentos e investigacion"],
          franjas=[
              Franja(12.00, [Sala("DECANATO", 16.00),
                             Sala("SALA DE JUNTAS", 14.00),
                             Sala("ADMINISTRACION", 14.00),
                             Sala("BANOS", 12.00), Sala("ESPERA")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(12.00, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                             Sala("OFICINA 3", 4.00), Sala("OFICINA 4", 4.00),
                             Sala("OFICINA 5", 4.00), Nucleo(9.00),
                             Sala("OFICINA 6", 4.00), Sala("OFICINA 7", 4.00),
                             Sala("SECRETARIA")]),
              Pasillo(3.50, "PASILLO NORTE  3.50 m"),
              Franja(None, [Sala("CENTRO DE INVESTIGACION", 24.00),
                            Sala("LAB. DE POSGRADO", 18.00),
                            Sala("SALA DE TESIS", 14.00),
                            Sala("BIBLIOTECA TECNICA", 16.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("INGENIERIA")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
