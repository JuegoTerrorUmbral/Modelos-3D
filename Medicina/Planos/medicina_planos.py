# -*- coding: utf-8 -*-
"""FACULTAD DE MEDICINA - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.7:
    Planta 75 x 50 m · cinco pisos · un sotano · 22 a 25 m
    Biblioteca 22 x 25 · Laboratorios 12 x 16 · Simulacion 10 x 12
    Auditorio 18 x 22
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

# 5 pisos de 4.60 = 23.00 m, dentro del rango 22-25 de la Guia seccion 17.
ed = Edificio("Medicina", "FACULTAD DE MEDICINA", 75.00, 50.00, h_piso=4.60)

ed.niveles = [
    Nivel("S1", "SOTANO  ·  Nivel -4.60", -4.60, w=65.00, h=42.00,
          ventanas=False,
          notas=["Anfiteatro y servicios", "Camara fria, no jugable"],
          franjas=[
              Franja(14.00, [Sala("ANFITEATRO", 22.00),
                             Sala("SALA DE PREPARACION", 12.00),
                             Sala("CAMARA FRIA", 10.00, jugable=False),
                             Sala("VESTIDORES", 10.00),
                             Sala("DEPOSITO", jugable=False)]),
              Pasillo(2.50, "PASILLO DE SERVICIO  2.50 m"),
              Franja(None, [Sala("SALA DE MAQUINAS", 14.00, jugable=False),
                            Sala("TABLEROS", 10.00, jugable=False),
                            Nucleo(9.00, ascensores=1),
                            Sala("ARCHIVO CLINICO", 14.00),
                            Sala("BODEGA GENERAL")]),
          ]),
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=10.30,
          emergencias=[(2.5, 25.0, "EMERGENCIA"), (72.5, 25.0, "EMERGENCIA")],
          notas=["Auditorio 18 x 22 m", "Acceso principal por el sur"],
          franjas=[
              Franja(12.00, [Sala("VESTIBULO", 20.00),
                             Sala("RECEPCION", 8.00),
                             Sala("SALA DE ESPERA", 14.00),
                             Sala("BANOS", 12.00),
                             Sala("CUARTO DE MAQUINAS", jugable=False)]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(None, [Sala("AUDITORIO", 22.00,
                                 nota="capacidad 250 personas"),
                            Sala("VESTIBULO DE AUDITORIO", 10.00,
                                 uso="circulacion"),
                            Nucleo(9.00),
                            Sala("SALA DE CONFERENCIAS", 16.00),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.60", 4.60,
          notas=["Laboratorios 12 x 16 m"],
          franjas=[
              Franja(16.00, [Sala("LABORATORIO 1", 12.00),
                             Sala("LABORATORIO 2", 12.00),
                             Sala("LABORATORIO 3", 12.00),
                             Sala("LABORATORIO 4", 12.00),
                             Sala("PREPARACION")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(None, [Sala("AULA 1", 14.00), Sala("AULA 2", 14.00),
                            Nucleo(9.00), Sala("BANOS", 12.00),
                            Sala("SALA DE ESTUDIO")]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +9.20", 9.20,
          notas=["Simulacion clinica 10 x 12 m"],
          franjas=[
              Franja(12.00, [Sala("SIMULACION 1", 10.00),
                             Sala("SIMULACION 2", 10.00),
                             Sala("SIMULACION 3", 10.00),
                             Sala("SALA DE CONTROL", 12.00),
                             Sala("BANOS", 12.00),
                             Sala("DEPOSITO", jugable=False)]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(None, [Sala("SALA DE HABILIDADES", 20.00),
                            Sala("SALA DE DEBRIEFING", 14.00),
                            Nucleo(9.00),
                            Sala("ALMACEN CLINICO", 12.00, jugable=False),
                            Sala("SALA DE PROFESORES")]),
          ]),
    Nivel("N3", "PISO 3  ·  Nivel +13.80", 13.80,
          notas=["Biblioteca de facultad 22 x 25 m"],
          franjas=[
              Franja(25.00, [Sala("BIBLIOTECA DE FACULTAD", 22.00),
                             Sala("HEMEROTECA MEDICA", 14.00),
                             Nucleo(9.00),
                             Sala("SALA DE LECTURA", 16.00),
                             Sala("BANOS")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(None, [Sala("SALA DE COMPUTO", 16.00),
                            Sala("CUBICULOS DE ESTUDIO", 16.00),
                            Sala("SALA DE REUNIONES", 14.00),
                            Sala("DEPOSITO DE LIBROS", jugable=False)]),
          ]),
    Nivel("N4", "PISO 4  ·  Nivel +18.40", 18.40,
          notas=["Direccion, departamentos e investigacion"],
          franjas=[
              Franja(12.00, [Sala("DECANATO", 16.00),
                             Sala("SALA DE JUNTAS", 14.00),
                             Sala("ADMINISTRACION", 14.00),
                             Sala("BANOS", 12.00), Sala("ESPERA")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(None, [Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                            Sala("OFICINA 3", 4.00), Sala("OFICINA 4", 4.00),
                            Nucleo(9.00),
                            Sala("LAB. DE INVESTIGACION", 18.00),
                            Sala("SALA DE TESIS", 14.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def main():
    print("MEDICINA")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
