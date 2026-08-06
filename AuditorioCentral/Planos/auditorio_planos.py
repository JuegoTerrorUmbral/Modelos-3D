# -*- coding: utf-8 -*-
"""AUDITORIO CENTRAL - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.11:
    Edificio 45 x 40 m · Sala 30 x 32 m · Escenario 18 x 12 m
    Capacidad visual 500 a 700 personas
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

# Volumen unico de gran altura: la Guia seccion 4 admite 8 a 16 m para
# auditorio segun sector. Se toman 14.00 m de sala y un nivel de palco a 6.00.
ed = Edificio("AuditorioCentral", "AUDITORIO CENTRAL", 45.00, 40.00,
              h_piso=7.00)

ed.niveles = [
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=6.30,
          emergencias=[(2.0, 20.0, "EMERGENCIA"), (43.0, 20.0, "EMERGENCIA"),
                       (22.5, 37.5, "SALIDA DE ESCENARIO")],
          notas=["Sala 30 x 32 m · 500 a 700 butacas",
                 "Escenario 18 x 12 m", "Altura de sala 14.00 m"],
          franjas=[
              # la sala se dispone con sus 32 m en el eje X y 30 x 32 no cabe
              # de otro modo en una planta de 45 x 40
              Franja(None, [Sala("VESTIBULO", 12.00),
                            Sala("TAQUILLA", 5.00),
                            Sala("GUARDARROPA", 6.00),
                            Sala("BANOS", 10.00),
                            Sala("CUARTO TECNICO", jugable=False)]),
              Pasillo(4.00, "FOYER  4.00 m"),
              Franja(18.00, [Sala("SALA PRINCIPAL", 32.00,
                                  nota="platea · 500-700 butacas"),
                             Sala("PASILLO LATERAL", 3.00, uso="circulacion"),
                             Nucleo(8.00, ascensores=1, servicio=False)]),
              Pasillo(2.50, "PASILLO TRAS ESCENARIO  2.50 m"),
              Franja(12.00, [Sala("ESCENARIO", 18.00, nota="18 x 12 m"),
                             Sala("CAMERINO 1", 6.00),
                             Sala("CAMERINO 2", 6.00),
                             Sala("UTILERIA", 8.00, jugable=False),
                             Sala("CARGA Y DESCARGA", jugable=False)]),
          ]),
    Nivel("N1", "PALCO  ·  Nivel +7.00", 7.00,
          notas=["Palco alto sobre el vestibulo",
                 "Vacio sobre la sala principal"],
          franjas=[
              Franja(6.00, [Sala("VESTIBULO DE PALCO", 14.00,
                                 uso="circulacion"),
                            Sala("BANOS", 10.00),
                            Sala("BAR", 8.00),
                            Sala("DEPOSITO", jugable=False)]),
              Pasillo(3.50, "PASILLO DE PALCO  3.50 m"),
              Franja(None, [Sala("PALCO", 30.00, nota="graderia inclinada"),
                            Sala("CABINA DE PROYECCION", 6.00),
                            Sala("CABINA DE SONIDO", 6.00),
                            Sala("PARRILLA TECNICA", jugable=False)]),
          ]),
]


def main():
    print("AUDITORIO CENTRAL")
    return generar_todo(ed, AQUI)


if __name__ == "__main__":
    main()
