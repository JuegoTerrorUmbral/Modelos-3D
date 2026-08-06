# -*- coding: utf-8 -*-
"""FACULTAD DE PSICOLOGIA - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.8:
    Planta 45 x 35 m · tres pisos
    Entrevistas 4 x 5 · Camara de Gesell 7 x 9 · Percepcion 10 x 14
    Archivo 8 x 10
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("Psicologia", "FACULTAD DE PSICOLOGIA", 45.00, 35.00, h_piso=4.00)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=7.30,
          emergencias=[(2.0, 17.5, "EMERGENCIA"), (43.0, 17.5, "EMERGENCIA")],
          notas=["Camara de Gesell 7 x 9 m con espejo unidireccional",
                 "Entrevistas 4 x 5 m"],
          franjas=[
              Franja(9.00, [Sala("VESTIBULO", 14.00),
                            Sala("RECEPCION", 6.00),
                            Sala("SALA DE ESPERA", 10.00),
                            Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(9.00, [Sala("ENTREVISTAS 1", 5.00),
                            Sala("ENTREVISTAS 2", 5.00),
                            Sala("ENTREVISTAS 3", 5.00), Nucleo(8.00),
                            Sala("CAMARA DE GESELL", 9.00,
                                 nota="espejo unidireccional"),
                            Sala("SALA DE OBSERVACION")]),
              Pasillo(2.50, "PASILLO SECUNDARIO  2.50 m"),
              Franja(None, [Sala("PERCEPCION", 14.00),
                            Sala("ARCHIVO", 10.00),
                            Sala("SALA DE PRUEBAS", 10.00),
                            Sala("CUARTO TECNICO", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.00", 4.00,
          notas=["Aulas y laboratorios de conducta"],
          franjas=[
              Franja(9.00, [Sala("AULA 1", 10.00), Sala("AULA 2", 10.00),
                            Sala("AULA 3", 10.00),
                            Sala("SALA DE ESTUDIO")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(9.00, [Sala("LAB. DE CONDUCTA", 12.00),
                            Sala("LAB. DE COGNICION", 12.00), Nucleo(8.00),
                            Sala("BANOS", 8.00),
                            Sala("DEPOSITO", jugable=False)]),
              Pasillo(2.50, "PASILLO SECUNDARIO  2.50 m"),
              Franja(None, [Sala("SALA DE GRUPOS", 12.00),
                            Sala("SALA DE TERAPIA 1", 8.00),
                            Sala("SALA DE TERAPIA 2", 8.00),
                            Sala("SALA DE PROFESORES")]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +8.00", 8.00,
          notas=["Direccion, departamentos y archivo clinico"],
          franjas=[
              Franja(9.00, [Sala("DIRECCION", 12.00),
                            Sala("SALA DE JUNTAS", 10.00),
                            Sala("ADMINISTRACION", 10.00),
                            Sala("ESPERA")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(9.00, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                            Sala("OFICINA 3", 4.00), Nucleo(8.00),
                            Sala("BANOS", 8.00),
                            Sala("SECRETARIA")]),
              Pasillo(2.50, "PASILLO SECUNDARIO  2.50 m"),
              Franja(None, [Sala("ARCHIVO CLINICO", 12.00, jugable=False),
                            Sala("SALA DE TESIS", 10.00),
                            Sala("BIBLIOTECA DE FACULTAD", 12.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("PSICOLOGIA")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
