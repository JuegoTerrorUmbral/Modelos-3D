# -*- coding: utf-8 -*-
"""FACULTAD DE INFORMATICA - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.9:
    Planta 55 x 40 m · cuatro pisos · sotano tecnico
    Laboratorios 12 x 16 · Servidores 15 x 20 · Monitoreo 12 x 14
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("Informatica", "FACULTAD DE INFORMATICA", 55.00, 40.00,
              h_piso=4.00)

ed.niveles = [
    Nivel("S1", "SOTANO TECNICO  ·  Nivel -4.00", -4.00, w=45.00, h=32.00,
          ventanas=False,
          notas=["Sotano tecnico", "Servidores 15 x 20 m",
                 "Piso tecnico elevado 0.60 m"],
          franjas=[
              Franja(20.00, [Sala("SALA DE SERVIDORES", 15.00,
                                  nota="piso tecnico elevado"),
                             Sala("SALA DE MONITOREO", 12.00),
                             Sala("UPS Y BATERIAS", 8.00, jugable=False),
                             Sala("CLIMATIZACION", jugable=False)]),
              Pasillo(2.20, "PASILLO TECNICO  2.20 m"),
              Franja(None, [Sala("TABLEROS", 10.00, jugable=False),
                            Nucleo(8.00, ascensores=1),
                            Sala("BODEGA DE EQUIPOS", 12.00),
                            Sala("TALLER DE REPARACION")]),
          ]),
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=8.30,
          emergencias=[(2.0, 20.0, "EMERGENCIA"), (53.0, 20.0, "EMERGENCIA")],
          notas=["Laboratorios 12 x 16 m"],
          franjas=[
              Franja(10.00, [Sala("VESTIBULO", 16.00),
                             Sala("RECEPCION", 6.00),
                             Sala("SALA DE ESTUDIANTES", 12.00),
                             Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(16.00, [Sala("LABORATORIO 1", 12.00),
                             Sala("LABORATORIO 2", 12.00), Nucleo(8.00),
                             Sala("LABORATORIO 3", 12.00),
                             Sala("SOPORTE TECNICO")]),
              Pasillo(2.50, "PASILLO NORTE  2.50 m"),
              Franja(None, [Sala("AULA 1", 12.00), Sala("AULA 2", 12.00),
                            Sala("SALA DE PROYECTOS", 14.00),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.00", 4.00,
          notas=["Laboratorios de redes y sistemas"],
          franjas=[
              Franja(10.00, [Sala("LAB. DE REDES", 16.00),
                             Sala("LAB. DE SISTEMAS", 16.00),
                             Sala("BANOS", 10.00),
                             Sala("DEPOSITO", jugable=False)]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(16.00, [Sala("LABORATORIO 4", 12.00),
                             Sala("LABORATORIO 5", 12.00), Nucleo(8.00),
                             Sala("LABORATORIO 6", 12.00),
                             Sala("SALA DE PROFESORES")]),
              Pasillo(2.50, "PASILLO NORTE  2.50 m"),
              Franja(None, [Sala("AULA 3", 12.00), Sala("AULA 4", 12.00),
                            Sala("SALA DE COMPUTO LIBRE", 16.00),
                            Sala("CUARTO DE RACKS", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +8.00", 8.00,
          notas=["Monitoreo 12 x 14 m", "Investigacion y departamentos"],
          franjas=[
              Franja(14.00, [Sala("MONITOREO", 12.00,
                                  nota="muro de monitores"),
                             Sala("SALA DE CONTROL", 12.00),
                             Sala("LAB. DE SEGURIDAD", 14.00),
                             Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(12.00, [Sala("DEPARTAMENTO A", 12.00),
                             Sala("DEPARTAMENTO B", 12.00), Nucleo(8.00),
                             Sala("SECRETARIA", 8.00),
                             Sala("SALA DE REUNIONES")]),
              Pasillo(2.50, "PASILLO NORTE  2.50 m"),
              Franja(None, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                            Sala("OFICINA 3", 4.00), Sala("OFICINA 4", 4.00),
                            Sala("LAB. DE INVESTIGACION", 16.00),
                            Sala("ARCHIVO")]),
          ]),
    Nivel("N3", "PISO 3  ·  Nivel +12.00", 12.00,
          notas=["Direccion y posgrado"],
          franjas=[
              Franja(12.00, [Sala("DIRECCION", 14.00),
                             Sala("SALA DE JUNTAS", 12.00),
                             Sala("ADMINISTRACION", 12.00),
                             Sala("ESPERA")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(12.00, [Sala("AULA DE POSGRADO", 14.00),
                             Sala("SALA DE TESIS", 12.00), Nucleo(8.00),
                             Sala("BANOS", 8.00),
                             Sala("BIBLIOTECA TECNICA")]),
              Pasillo(2.50, "PASILLO NORTE  2.50 m"),
              Franja(None, [Sala("SALA DE SEMINARIOS", 16.00),
                            Sala("LAB. DE POSGRADO", 16.00),
                            Sala("SALA DE PROYECTOS", 12.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("INFORMATICA")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
