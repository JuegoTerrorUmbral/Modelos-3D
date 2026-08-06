# -*- coding: utf-8 -*-
"""FACULTAD DE DERECHO Y ADMINISTRACION - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.13:
    Planta 55 x 40 m · cuatro pisos
    Sala de juicio 14 x 18 · Archivo 15 x 20
    Consejo 12 x 16 · Boveda 8 x 12
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("Derecho", "DERECHO Y ADMINISTRACION", 55.00, 40.00, h_piso=4.00)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=9.30,
          emergencias=[(2.0, 20.0, "EMERGENCIA"), (53.0, 20.0, "EMERGENCIA")],
          notas=["Sala de juicio 14 x 18 m", "Boveda 8 x 12 m acorazada"],
          franjas=[
              Franja(10.00, [Sala("VESTIBULO", 18.00),
                             Sala("RECEPCION", 6.00),
                             Sala("SALA DE ESPERA", 12.00),
                             Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(18.00, [Sala("SALA DE JUICIO", 14.00,
                                  nota="estrado y estrados de partes"),
                             Sala("SALA DE TESTIGOS", 8.00), Nucleo(8.00),
                             Sala("SALA DE DELIBERACION", 10.00),
                             Sala("BOVEDA", 8.00,
                                  nota="acorazada · acceso restringido")]),
              Pasillo(2.50, "PASILLO NORTE  2.50 m"),
              Franja(None, [Sala("AULA 1", 12.00), Sala("AULA 2", 12.00),
                            Sala("SALA DE ESTUDIO", 12.00),
                            Sala("CUARTO DE MAQUINAS", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.00", 4.00,
          notas=["Archivo 15 x 20 m"],
          franjas=[
              Franja(20.00, [Sala("ARCHIVO", 15.00,
                                  nota="estanteria compacta"),
                             Sala("SALA DE CONSULTA", 12.00), Nucleo(8.00),
                             Sala("AULA 3", 12.00),
                             Sala("AULA 4")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(None, [Sala("AULA 5", 12.00), Sala("AULA 6", 12.00),
                            Sala("SALA DE PROFESORES", 12.00),
                            Sala("BANOS", 8.00),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +8.00", 8.00,
          notas=["Consejo 12 x 16 m"],
          franjas=[
              Franja(16.00, [Sala("SALA DE CONSEJO", 12.00,
                                  nota="mesa de consejo"),
                             Sala("ANTESALA", 8.00), Nucleo(8.00),
                             Sala("SEMINARIO A", 12.00),
                             Sala("SEMINARIO B")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(None, [Sala("DEPARTAMENTO DE DERECHO", 14.00),
                            Sala("DEPARTAMENTO DE ADMINISTRACION", 14.00),
                            Sala("SECRETARIA", 10.00),
                            Sala("BANOS", 8.00),
                            Sala("ARCHIVO DEPARTAMENTAL")]),
          ]),
    Nivel("N3", "PISO 3  ·  Nivel +12.00", 12.00,
          notas=["Decanato, posgrado y biblioteca juridica"],
          franjas=[
              Franja(12.00, [Sala("DECANATO", 14.00),
                             Sala("SALA DE JUNTAS", 12.00),
                             Sala("ADMINISTRACION", 12.00),
                             Sala("ESPERA")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(12.00, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                             Sala("OFICINA 3", 4.00), Sala("OFICINA 4", 4.00),
                             Nucleo(8.00), Sala("BANOS", 8.00),
                             Sala("SECRETARIA")]),
              Pasillo(2.50, "PASILLO NORTE  2.50 m"),
              Franja(None, [Sala("BIBLIOTECA JURIDICA", 18.00),
                            Sala("AULA DE POSGRADO", 14.00),
                            Sala("SALA DE TESIS", 12.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("DERECHO")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
