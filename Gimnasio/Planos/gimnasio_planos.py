# -*- coding: utf-8 -*-
"""GIMNASIO Y PISCINA CUBIERTA - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.15:
    Gimnasio 65 x 45 m · 10 a 14 m de alto
    Cancha 40 x 20 · Graderias 40 x 10 · Vestidores 10 x 12
    Piscina cubierta: edificio 40 x 25 m · piscina 25 x 12.50 m

Son dos volumenes exentos; cada uno tiene sus propias laminas.
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

# ---------------------------------------------------------------- GIMNASIO
gim = Edificio("Gimnasio", "GIMNASIO", 65.00, 45.00, h_piso=12.00)
gim.niveles = [
    Nivel("N0", "PLANTA UNICA  ·  Nivel +0.00", 0.00, acceso=8.30,
          emergencias=[(2.5, 22.5, "EMERGENCIA"), (62.5, 22.5, "EMERGENCIA"),
                       (32.5, 42.5, "SALIDA DE CANCHA")],
          notas=["Nave de 12.00 m de alto",
                 "Cancha 40 x 20 m · graderias 40 x 10 m",
                 "Vestidores 10 x 12 m"],
          franjas=[
              # bandas ajustadas a las medidas oficiales: graderias 10 m de
              # fondo y cancha 20 m; el resto queda en la franja de servicios
              Franja(None, [Sala("VESTIBULO", 12.00),
                            Sala("CONTROL", 5.00),
                            Sala("VESTIDOR MASCULINO", 12.00),
                            Sala("VESTIDOR FEMENINO", 12.00),
                            Sala("ENFERMERIA", 8.00),
                            Sala("BODEGA DEPORTIVA", jugable=False)]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(10.00, [Sala("GRADERIAS", 40.00,
                                  nota="40 x 10 m · aforo 600"),
                             Sala("SALA DE PESAS", 12.00),
                             Sala("DEPOSITO", jugable=False)]),
              Franja(20.00, [Sala("CANCHA", 40.00,
                                  nota="40 x 20 m · multiuso"),
                             Sala("SALA DE ENTRENADORES", 10.00),
                             Sala("CUARTO DE MAQUINAS", jugable=False)]),
          ]),
]

# --------------------------------------------------------- PISCINA CUBIERTA
pis = Edificio("Gimnasio", "PISCINA CUBIERTA", 40.00, 25.00, h_piso=9.00)
pis.niveles = [
    Nivel("P0", "PISCINA  ·  Nivel +0.00", 0.00, acceso=5.30,
          emergencias=[(38.0, 12.5, "EMERGENCIA")],
          notas=["Edificio 40 x 25 m · 9.00 m de alto",
                 "Vaso de 25 x 12.50 m · profundidad 1.20 a 2.00 m",
                 "Anden perimetral 2.50 m"],
          franjas=[
              Franja(None, [Sala("VESTIBULO", 8.00),
                            Sala("VESTIDOR MASCULINO", 8.00),
                            Sala("VESTIDOR FEMENINO", 8.00),
                            Sala("DUCHAS", 6.00),
                            Sala("CUARTO DE FILTROS", jugable=False)]),
              Pasillo(2.50, "ANDEN  2.50 m"),
              Franja(12.50, [Sala("VASO DE PISCINA", 25.00,
                                  nota="25.00 x 12.50 m · 6 carriles"),
                             Sala("SILLA DE SALVAVIDAS", 4.00,
                                  uso="circulacion"),
                             Sala("BODEGA", jugable=False)]),
          ]),
]


def main():
    print("GIMNASIO")
    rutas = generar_todo(gim, AQUI, elev_este=True)
    print("PISCINA CUBIERTA")
    for niv in pis.niveles:
        pis.lamina(niv).guardar(os.path.join(AQUI, "P0_Piscina.svg"))
    pis.elevacion("ELEVACION PISCINA CUBIERTA", 40.00, 1, 9.00).guardar(
        os.path.join(AQUI, "ELE_Piscina.svg"))
    print("   P0_Piscina.svg")
    print("   ELE_Piscina.svg")
    return rutas


if __name__ == "__main__":
    main()
