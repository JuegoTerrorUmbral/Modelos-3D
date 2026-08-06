# -*- coding: utf-8 -*-
"""RECTORIA - planos de diseno.

Guia seccion 17 / Definitivo seccion 10.17:
    Planta 50 x 40 m · cuatro pisos · dos sotanos
    Torre de 40 m · Nucleo 35 x 35 m y 10 m de altura
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from edificio import Edificio, Nivel, Franja, Pasillo, Sala, Nucleo, generar_todo

ed = Edificio("Rectoria", "RECTORIA", 50.00, 40.00, h_piso=4.50)

ed.niveles = [
    Nivel("S2", "SOTANO 2  ·  Nivel -9.00", -9.00, w=30.00, h=24.00,
          ventanas=False,
          notas=["Boveda documental", "Acceso unico desde Sotano 1"],
          franjas=[
              Franja(10.00, [Sala("BOVEDA DOCUMENTAL", 16.00),
                             Sala("CAMARA ACORAZADA", 8.00, jugable=False)]),
              Pasillo(2.20, "PASILLO  2.20 m"),
              Franja(None, [Sala("SALA DE CONSULTA RESERVADA", 12.00),
                            Nucleo(7.00, ascensores=0, servicio=False)]),
          ]),
    Nivel("S1", "SOTANO 1  ·  Nivel -4.50", -4.50, w=40.00, h=32.00,
          ventanas=False,
          notas=["Archivo institucional y servicios"],
          franjas=[
              Franja(12.00, [Sala("ARCHIVO INSTITUCIONAL", 16.00),
                             Sala("SALA DE MAQUINAS", 10.00, jugable=False),
                             Sala("TABLEROS", 8.00, jugable=False)]),
              Pasillo(2.50, "PASILLO DE SERVICIO  2.50 m"),
              Franja(None, [Sala("BODEGA GENERAL", 12.00),
                            Sala("DEPOSITO", 8.00, jugable=False),
                            Nucleo(8.00, ascensores=1)]),
          ]),
    Nivel("N0", "PLANTA BAJA  ·  Nivel +0.00", 0.00, acceso=9.30,
          emergencias=[(2.0, 20.0, "EMERGENCIA"), (48.0, 20.0, "EMERGENCIA")],
          notas=["Nucleo institucional 35 x 35 m, 10 m de altura",
                 "Arranque de la torre de 40 m"],
          franjas=[
              Franja(10.00, [Sala("VESTIBULO DE HONOR", 18.00),
                             Sala("RECEPCION", 6.00),
                             Sala("SALA DE ESPERA", 10.00),
                             Sala("BANOS")]),
              Pasillo(4.00, "PASILLO PRINCIPAL  4.00 m"),
              Franja(None, [Sala("SALON DE ACTOS", 20.00,
                                 nota="doble altura 10.00 m"),
                            Sala("SALA DE PROTOCOLO", 10.00),
                            Nucleo(8.00),
                            Sala("CUARTO TECNICO", jugable=False)]),
          ]),
    Nivel("N1", "PISO 1  ·  Nivel +4.50", 4.50,
          notas=["Administracion central"],
          franjas=[
              Franja(12.00, [Sala("REGISTRO", 14.00),
                             Sala("TESORERIA", 12.00),
                             Sala("RECURSOS HUMANOS", 12.00),
                             Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(None, [Sala("VACIO SOBRE EL SALON", 20.00,
                                 jugable=False, nota="sin forjado"),
                            Sala("CONTABILIDAD", 12.00), Nucleo(8.00),
                            Sala("ARCHIVO", jugable=False)]),
          ]),
    Nivel("N2", "PISO 2  ·  Nivel +9.00", 9.00,
          notas=["Vicerrectorias"],
          franjas=[
              Franja(12.00, [Sala("VICERRECTORIA ACADEMICA", 14.00),
                             Sala("VICERRECTORIA DE INVESTIGACION", 14.00),
                             Sala("SECRETARIA", 10.00),
                             Sala("BANOS")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(None, [Sala("SALA DE CONSEJO UNIVERSITARIO", 20.00),
                            Sala("ANTESALA", 8.00), Nucleo(8.00),
                            Sala("ARCHIVO DE CONSEJO", jugable=False)]),
          ]),
    Nivel("N3", "PISO 3  ·  Nivel +13.50", 13.50,
          notas=["Rectoria y acceso a la torre"],
          franjas=[
              Franja(12.00, [Sala("DESPACHO DEL RECTOR", 16.00),
                             Sala("SALA DE JUNTAS", 14.00),
                             Sala("SECRETARIA GENERAL", 10.00),
                             Sala("ESPERA")]),
              Pasillo(3.50, "PASILLO PRINCIPAL  3.50 m"),
              Franja(None, [Sala("SALA DE PROTECCION", 14.00,
                                 nota="acceso a la torre"),
                            Sala("SALA DE CONTROL", 12.00), Nucleo(8.00),
                            Sala("CUARTO DE EQUIPOS", jugable=False)]),
          ]),
]


def torre(p, Y):
    """Dibuja la torre de 40 m sobre la seccion."""
    x0, x1 = 21.0, 31.0
    p.rect("fondo", x0, Y(18.0), x1 - x0, 22.0, fill="#eef4fb")
    p.muro_v(Y(18.0), Y(40.0), x0, 0.30, ext=True)
    p.muro_v(Y(18.0), Y(40.0), x1, 0.30, ext=True)
    p.rect("muros", x0, Y(40.0), x1 - x0, 0.35, fill="#1b1b1b")
    for z in range(22, 41, 4):
        p.linea("simbolos", x0, Y(z), x1, Y(z), stroke="#999", sw=0.6,
                extra='stroke-dasharray="5,4"')
    p.texto("textos", (x0 + x1) / 2.0, Y(41.5), "TORRE", size=2.8,
            weight="700")
    p.cota_v(Y(0.0), Y(40.0), -12.5, texto="40.00  (torre)", size=2.7)


def main():
    print("RECTORIA")
    import os as _os
    rutas = generar_todo(ed, AQUI)
    # seccion propia con la torre
    niveles_z = [("%+.2f" % n.cota, n.cota, n.titulo.split("·")[0].strip())
                 for n in sorted(ed.niveles, key=lambda n: n.cota)]
    niveles_z.append(("+18.00", 18.00, "CUBIERTA"))
    sot = [(30.00, -9.00, -4.50), (40.00, -4.50, 0.00)]
    ed.seccion(niveles_z, 18.00, sotanos=sot, extra=torre).guardar(
        _os.path.join(AQUI, "SEC_A-A.svg"))
    print("   SEC_A-A.svg  (con torre de 40 m)")
    return rutas


if __name__ == "__main__":
    main()
