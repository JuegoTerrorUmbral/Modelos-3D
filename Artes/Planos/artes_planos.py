# -*- coding: utf-8 -*-
"""FACULTAD DE ARTES - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.10:
    Planta 60 x 45 m · tres pisos
    Teatro experimental 30 x 35 · Escenario 18 x 12
    Galeria 15 x 20 · Escultura 15 x 18
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

# 3 pisos de 5.00 = 15.00 m. El teatro es de triple altura y ocupa N0 a N2.
ed = Edificio("Artes", "FACULTAD DE ARTES", 60.00, 45.00, h_piso=5.00)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=8.30,
          emergencias=[(2.5, 22.5, "EMERGENCIA"), (57.5, 22.5, "EMERGENCIA"),
                       (30.0, 42.5, "SALIDA DE TEATRO")],
          notas=["Teatro experimental 30 x 35 m, triple altura",
                 "Escenario 18 x 12 m"],
          franjas=[
              # el teatro se dispone con sus 35 m en el eje X y 30 m de fondo,
              # unica forma de que 30 x 35 quepa en una planta de 60 x 45
              Franja(None, [Sala("VESTIBULO", 14.00),
                            Sala("TAQUILLA", 6.00),
                            Sala("GALERIA", 15.00),
                            Sala("BANOS", 10.00),
                            Sala("CUARTO TECNICO", jugable=False)]),
              Pasillo(4.00, "FOYER  4.00 m"),
              Franja(18.00, [Sala("TEATRO EXPERIMENTAL", 35.00,
                                  nota="platea 35 x 18 · triple altura"),
                             Sala("CAMERINO 1", 6.00),
                             Sala("CAMERINO 2", 6.00),
                             Sala("UTILERIA", jugable=False)]),
              Pasillo(2.50, "PASILLO TRAS ESCENARIO  2.50 m"),
              Franja(12.00, [Sala("ESCENARIO", 18.00, nota="18 x 12 m"),
                             Sala("HOMBROS DE ESCENARIO", 8.00,
                                  uso="circulacion"),
                             Sala("CARGA Y DESCARGA", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +5.00", 5.00,
          notas=["Talleres de artes plasticas",
                 "Vacio sobre el teatro"],
          franjas=[
              Franja(18.00, [Sala("ESCULTURA", 15.00),
                             Sala("PINTURA", 14.00), Nucleo(8.00),
                             Sala("GRABADO", 12.00),
                             Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(None, [Sala("VACIO SOBRE EL TEATRO", 30.00,
                                 jugable=False,
                                 nota="sin forjado"),
                            Sala("CABINA DE ILUMINACION", 10.00),
                            Sala("PARRILLA TECNICA", 8.00, jugable=False),
                            Sala("DEPOSITO", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +10.00", 10.00,
          notas=["Aulas, direccion y sala de exposiciones"],
          franjas=[
              Franja(14.00, [Sala("SALA DE EXPOSICIONES", 20.00),
                             Sala("AULA DE HISTORIA DEL ARTE", 12.00),
                             Nucleo(8.00), Sala("AULA DE DIBUJO", 12.00),
                             Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(None, [Sala("DIRECCION", 12.00),
                            Sala("SALA DE JUNTAS", 10.00),
                            Sala("OFICINA 1", 4.00), Sala("OFICINA 2", 4.00),
                            Sala("SALA DE PROFESORES", 12.00),
                            Sala("ARCHIVO DE OBRA", jugable=False)]),
          ]),
]


def main():
    print("ARTES")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
