# -*- coding: utf-8 -*-
"""FACULTAD DE EDUCACION - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.3:
    Planta 50 x 35 m · 4 pisos · 15 a 17 m de alto
    Aulas 8 x 9 · Archivo 8 x 12 · Lab. pedagogico 10 x 12
    Pasillo paranormal 2.20 x 15 m en estado normal
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("Educacion", "FACULTAD DE EDUCACION", 50.00, 35.00, h_piso=4.00)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=6.30,
          emergencias=[(2.0, 14.6, "EMERGENCIA"), (48.0, 14.6, "EMERGENCIA")],
          notas=["Aulas 8 x 9 m", "Acceso principal por el sur"],
          franjas=[
              Franja(9.00, [Sala("VESTIBULO", 12.00), Sala("RECEPCION", 6.00),
                            Sala("AULA 1", 8.00), Sala("AULA 2", 8.00),
                            Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(9.00, [Sala("AULA 3", 8.00), Sala("AULA 4", 8.00),
                            Nucleo(8.00),
                            Sala("LABORATORIO PEDAGOGICO", 10.00),
                            Sala("DEPOSITO", jugable=False)]),
              Pasillo(2.20, "PASILLO PARANORMAL  2.20 m"),
              Franja(None, [Sala("ARCHIVO", 8.00), Sala("AULA 5", 8.00),
                            Sala("AULA 6", 8.00),
                            Sala("SALA DE PROFESORES", 10.00),
                            Sala("BODEGA", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.00", 4.00,
          notas=["Planta de aulas"],
          franjas=[
              Franja(9.00, [Sala("AULA 7", 8.00), Sala("AULA 8", 8.00),
                            Sala("AULA 9", 8.00), Sala("AULA 10", 8.00),
                            Sala("SALA DE ESTUDIO")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(9.00, [Sala("AULA 11", 8.00), Sala("AULA 12", 8.00),
                            Nucleo(8.00), Sala("BANOS", 8.00),
                            Sala("AULA 13")]),
              Pasillo(2.20, "PASILLO PARANORMAL  2.20 m"),
              Franja(None, [Sala("AULA 14", 8.00), Sala("AULA 15", 8.00),
                            Sala("AULA 16", 8.00),
                            Sala("TALLER DE DIDACTICA", 10.00),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +8.00", 8.00,
          notas=["Departamentos y seminarios"],
          franjas=[
              Franja(9.00, [Sala("SEMINARIO A", 10.00),
                            Sala("SEMINARIO B", 10.00),
                            Sala("AULA 17", 8.00), Sala("AULA 18", 8.00),
                            Sala("SALA DE REUNIONES")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(9.00, [Sala("DEPARTAMENTO A", 10.00),
                            Sala("DEPARTAMENTO B", 8.00), Nucleo(8.00),
                            Sala("BANOS", 8.00), Sala("SECRETARIA")]),
              Pasillo(2.20, "PASILLO PARANORMAL  2.20 m"),
              Franja(None, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                            Sala("OFICINA 3", 4.00), Sala("OFICINA 4", 4.00),
                            Sala("SALA DE PROFESORES", 10.00),
                            Sala("ARCHIVO DEPARTAMENTAL")]),
          ]),
    Nivel("N3", "PISO 3  ·  Nivel +12.00", 12.00,
          notas=["Direccion y posgrado"],
          franjas=[
              Franja(9.00, [Sala("DECANATO", 12.00),
                            Sala("SALA DE JUNTAS", 10.00),
                            Sala("AULA DE POSGRADO", 10.00),
                            Sala("SALA DE TESIS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(9.00, [Sala("ADMINISTRACION", 12.00),
                            Sala("CONTABILIDAD", 8.00), Nucleo(8.00),
                            Sala("BANOS", 8.00), Sala("ESPERA")]),
              Pasillo(2.20, "PASILLO PARANORMAL  2.20 m"),
              Franja(None, [Sala("BIBLIOTECA DE FACULTAD", 14.00),
                            Sala("SALA DE COMPUTO", 10.00),
                            Sala("AULA 19", 8.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("EDUCACION")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
