# -*- coding: utf-8 -*-
"""Planos arquitectonicos de la BIBLIOTECA CENTRAL - Proyecto Memoria.

Dimensiones oficiales (Guia seccion 17 / Definitivo seccion 10.1):
    Planta 55 x 45 m · 4 pisos · 2 sotanos · altura 18 a 20 m
    Vestibulo 12 x 15 · Vigilancia 5 x 7 · Coleccion restringida 10 x 14
    Sotano 1: 45 x 35 · Sotano 2: 35 x 30
    Recepcion 6 x 8 (Registro Maestro / HANDOFF, ARC-LIB-006)

Todo en metros. 1 m = 1 unidad Blender = 100 uu Unreal.
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "_PlanosLib")))

from planos_lib import (Plano, DXF, JUGABLE, NO_JUGABLE, CIRCULACION, VERTICAL,
                        COTA, ANC_PRINCIPAL, ANC_SECUNDARIA, ASC_ANCHO,
                        ASC_FONDO, OJO, ancho_nucleo, tramos)

PROYECTO = "PROYECTO MEMORIA  ·  Planos de diseno"
EDIFICIO = "BIBLIOTECA CENTRAL"
TINTA_ESC = "#666666"

W, H = 55.00, 45.00          # envolvente exterior
ME, MI = 0.30, 0.15          # espesor de muro exterior / interior
H_PISO = 4.50                # altura de piso a piso (4 x 4.50 = 18.00 m)
H_SOT = 4.00                 # sotanos: 3.50 libre + 0.50 losa
EJES_X = [i * 5.50 for i in range(11)]
EJES_Y = [j * 7.50 for j in range(7)]

# cara interior del muro perimetral
I0, I1 = ME, W - ME          # 0.30 .. 54.70
J0, J1 = ME, H - ME

LEYENDA = [(JUGABLE, "Espacio jugable"),
           (NO_JUGABLE, "Espacio no jugable"),
           (CIRCULACION, "Pasillo / circulacion"),
           (VERTICAL, "Circulacion vertical")]


def marco(nivel, titulo, cota_nivel, notas, w=W, h=H, ejes=True, ox=0.0, oy=0.0):
    p = Plano(titulo, EDIFICIO, W, H, margen_izq=10.0, margen_inf=9.0,
              margen_der=26.0, margen_sup=7.0, edificio=EDIFICIO, nivel=nivel)
    if ejes:
        p.reticula(EJES_X, EJES_Y, 0, W, 0, H)
    p.contorno(ox, oy, w, h, ME)
    # cotas exteriores: cadena de ejes + total
    p.cadena_h(EJES_X, -3.4)
    p.cota_h(0, W, -6.2, texto="%.2f  (total)" % W, size=3.0)
    p.cadena_v(EJES_Y, -3.4)
    p.cota_v(0, H, -6.5, texto="%.2f  (total)" % H, size=3.0)
    p.panel(PROYECTO, EDIFICIO, titulo,
            notas=["Nivel %s" % cota_nivel,
                   "Muro exterior 0.30 · interior 0.15",
                   "Altura de piso 4.50 m",
                   "Retícula 5.50 x 7.50 m"] + list(notas),
            leyenda_items=LEYENDA)
    return p


def nucleo(p, con_servicio=False):
    """Nucleo de circulacion vertical, identico en las 4 plantas sobre rasante.

    Escalera principal de dos tramos de 2.20 m (Guia sec. 5) y dos ascensores
    en fila. Ocupa los ejes 5-6 / C-D.

    Un tramo recto para 4.50 m de altura necesita 7.80 m de desarrollo y el
    nucleo tiene 7.50 m de fondo, de ahi los dos tramos: 13 + 13
    contrahuellas de 0.173 m, huella 0.30 y descanso de 2.20 m.
    La escalera de servicio se retiro: reglamentaria necesitaria 3.20 m mas
    de ancho, que este nucleo no tiene.
    """
    X0, X1 = 23.80, 23.80 + ancho_nucleo(2)       # 23.80 .. 33.60
    Y0, Y1 = 18.80, 26.30
    _, N1, N2, _, FONDO, DESC = tramos(H_PISO, Y1 - Y0 - 0.60)
    EW = 2 * ANC_PRINCIPAL + OJO                  # 4.60
    p.sala(X0, Y0, X1 - X0, Y1 - Y0, "", uso="vertical")
    p.escalera_doble(X0 + 0.30, Y1 - 0.30 - FONDO, EW, FONDO, ANC_PRINCIPAL,
                     DESC, N1, N2, sube="n", etiqueta="ESC. PRINCIPAL 2.20")
    cx = X0 + 0.30 + EW + 0.40
    for i in (1, 2):
        p.ascensor(cx, Y1 - 0.30 - ASC_FONDO, ASC_ANCHO, ASC_FONDO,
                   "ASC %d" % i)
        cx += ASC_ANCHO + OJO
    p.muro_h(X0, X1, Y0, MI)
    p.muro_h(X0, X1, Y1, MI)
    p.muro_v(Y0, Y1, X0, MI)
    p.muro_v(Y0, Y1, X1, MI)
    p.puerta(25.00, Y0, 1.20, "h", "ni")             # a pasillo sur
    p.puerta(31.00, Y0, 1.20, "h", "ni")             # al vestibulo de ascensores
    p.texto("textos", 31.15, Y0 + 2.60, "NUCLEO", size=2.4, weight="700",
            fill="#2b5f8f")
    p.texto("textos", 31.15, Y0 + 1.40, "vestibulo de ascensores", size=1.8,
            fill="#5a5a5a")


def escalera_sotanos(p, sube, etiqueta):
    """Unico tramo que une Sotano 1 y Sotano 2, dibujado igual en las dos
    laminas. Escalera secundaria de 1.50 m (Guia sec. 5) en dos tramos para
    los 4.00 m que hay entre sotanos.

    Se situa dentro de COLECCION SELLADA (S1) y en la huella del Sotano 2,
    que es la franja donde las dos plantas se solapan.
    """
    _, n1, n2, _, fondo, desc = tramos(H_SOT)
    ancho = 2 * ANC_SECUNDARIA + OJO               # 3.20
    p.escalera_doble(41.20, 24.60, ancho, fondo, ANC_SECUNDARIA, desc,
                     n1, n2, sube=sube, etiqueta=etiqueta)


def pasillos(p):
    """Pasillo principal E-O de 3.50 m y ramal N-S de 2.50 m."""
    p.sala(I0, 15.30, I1 - I0, 3.50, "PASILLO PRINCIPAL  3.50 m",
           uso="circulacion", size=2.7, centro=(13.0, 16.55), dim=False)
    p.sala(I0, 26.30, I1 - I0, 3.50, "PASILLO NORTE  3.50 m",
           uso="circulacion", size=2.7, centro=(13.0, 27.55), dim=False)
    p.sala(33.60, 18.80, 2.50, 7.50, "", uso="circulacion")
    p.texto("textos", 34.85, 22.55, "PASILLO 2.50", size=2.2, rot=-90)
    p.muro_h(I0, I1, 15.30, MI)
    p.muro_h(I0, I1, 18.80, MI)
    p.muro_h(I0, I1, 26.30, MI)
    p.muro_h(I0, I1, 29.80, MI)


# ------------------------------------------------------------------ NIVEL 0
def planta_baja():
    p = marco("N0", "PLANTA BAJA  ·  Nivel +0.00", "+0.00",
              ["Acceso principal por el sur",
               "Sotano 1 SOLO por compuerta"])
    pasillos(p)

    # --- franja sur: acceso y atencion ---
    p.sala(21.50, J0, 12.00, 15.00, "VESTIBULO PRINCIPAL", size=3.4)
    p.sala(14.00, J0, 6.00, 8.00, "RECEPCION")
    p.sala(35.00, J0, 5.00, 7.00, "VIGILANCIA")
    p.sala(I0, J0, 8.00, 9.00, "GUARDARROPA")
    p.sala(I0, 9.30, 8.00, 6.00, "SALA DE EXPOSICIONES", size=2.5)
    p.sala(40.00, J0, 8.00, 9.00, "BANOS", size=2.9)
    p.sala(48.30, J0, 6.40, 9.00, "CUARTO DE ASEO", jugable=False, size=2.4)
    p.sala(40.00, 9.30, 14.70, 6.00, "CATALOGO Y CONSULTA", size=2.9)
    p.sala(20.00, 8.30, 1.50, 7.00, "", uso="circulacion")
    p.texto("textos", 20.75, 11.80, "acceso", size=1.9, rot=-90, fill="#7a6a4a")

    # --- franja central norte del pasillo ---
    p.sala(I0, 18.80, 10.00, 11.00, "SALA DE LECTURA GENERAL", size=2.9)
    p.sala(10.60, 18.80, 12.80, 11.00, "HEMEROTECA Y PRENSA", size=2.8)
    nucleo(p)
    p.sala(36.40, 18.80, 8.00, 7.00, "CUARTO DE MAQUINAS", jugable=False, size=2.5)
    p.sala(44.80, 18.80, 9.90, 7.00, "DEPOSITO DE SERVICIO", jugable=False,
           size=2.5)
    p.sala(36.40, 26.30, 18.30, 3.50, "", uso="circulacion")

    # --- franja norte ---
    p.sala(I0, 29.80, 14.00, 14.90, "ACERVO ABIERTO A", size=3.0)
    p.sala(14.60, 29.80, 14.00, 14.90, "ACERVO ABIERTO B", size=3.0)
    p.sala(29.20, 29.80, 15.00, 14.90, "SALA DE PROCESOS TECNICOS", size=2.8)
    p.sala(44.70, 30.70, 10.00, 14.00, "COLECCION RESTRINGIDA", size=2.9,
           centro=(49.70, 40.50))
    p.texto("textos", 49.70, 37.00, "acceso controlado", size=2.2, fill="#8a6d3b")

    # compuerta al sotano 1 (unico acceso). Posicion COMPARTIDA con la lamina
    # S1: la huella del sotano solo llega a x=49.70, asi que la compuerta se
    # situa en la franja donde COLECCION RESTRINGIDA (N0) y COLECCION SELLADA
    # (S1) se solapan.
    p.compuerta(46.00, 33.00, 1.80, 1.80)
    p.rect("simbolos", 46.00, 33.00, 1.80, 1.80, fill="#f3e2c7", stroke="#8a6d3b",
           sw=1.2)
    p.linea("simbolos", 46.00, 33.00, 47.80, 34.80, stroke="#8a6d3b", sw=0.8)
    p.texto("textos", 46.90, 35.80, "COMPUERTA", size=2.2, weight="700",
            fill="#8a6d3b")
    p.texto("textos", 44.90, 32.10, "unico acceso a Sotano 1", size=1.9,
            fill="#8a6d3b", anchor="start")

    # --- muros interiores ---
    for x in (14.00, 20.00, 21.50, 33.50, 35.00, 40.00, 48.30):
        p.muro_v(J0, 15.30, x, MI)
    p.muro_v(J0, 15.30, 8.30, MI)
    p.muro_h(I0, 8.30, 9.30, MI)
    p.muro_h(40.00, I1, 9.30, MI)
    p.muro_h(14.00, 20.00, 8.30, MI)
    p.muro_h(35.00, 40.00, 7.30, MI)
    for x in (10.30, 23.40, 33.60, 36.10, 36.40, 44.80):
        p.muro_v(18.80, 26.30, x, MI)
    for x in (14.30, 28.90, 44.40, 44.70):
        p.muro_v(29.80, J1, x, MI)
    p.muro_h(44.70, I1, 30.70, MI)

    # --- puertas ---
    p.puerta(26.40, J0, 2.20, "h", "ni", doble=True)             # principal
    p.puerta(16.20, 8.30, 1.20, "h", "ni")                        # recepcion
    p.puerta(36.60, 7.30, 1.20, "h", "ni")                        # vigilancia
    p.puerta(3.40, 9.30, 1.20, "h", "ni")                         # exposiciones
    p.puerta(43.60, 9.30, 1.20, "h", "ni")                        # catalogo
    p.puerta(4.20, 15.30, 1.20, "h", "si")
    p.puerta(16.00, 15.30, 1.20, "h", "si")
    p.puerta(44.00, 15.30, 1.20, "h", "si")
    p.puerta(6.00, 29.80, 1.20, "h", "ni")
    p.puerta(20.00, 29.80, 1.20, "h", "ni")
    p.puerta(35.00, 29.80, 1.20, "h", "ni")
    p.puerta(46.80, 30.70, 1.20, "h", "ni")
    p.puerta(38.00, 26.30, 1.20, "h", "si")
    p.puerta(1.60, 15.30, 1.10, "h", "si", emergencia=True)

    # --- ventanas ---
    for x in (2.5, 6.5, 44.0, 48.0, 51.5):
        p.ventana(x, J0, 2.40, "h", ME)
    for x in (3.0, 8.0, 17.0, 22.0, 33.0, 38.0, 47.0, 51.0):
        p.ventana(x, J1, 2.40, "h", ME)
    for y in (3.0, 11.0, 20.0, 33.0, 40.0):
        p.ventana(I0 - ME / 2 + ME / 2, y, 2.40, "v", ME)
        p.ventana(W, y, 2.40, "v", ME)

    # --- salidas ---
    p.salida(27.50, 2.40, "ACCESO PRINCIPAL", dy=1.3)
    p.salida(1.60, 17.05, "EMERGENCIA", dy=1.3, anchor="start")
    p.salida(53.10, 22.55, "SERVICIO", dy=1.3)

    # --- cotas interiores ---
    p.cota_h(21.50, 33.50, 13.60, size=2.4)
    p.cota_v(J0, 15.30, 34.60, texto="15.00", size=2.4)
    p.cota_h(14.00, 20.00, 6.60, size=2.2)
    p.cota_h(35.00, 40.00, 5.60, size=2.2)
    p.cota_h(44.70, 54.70, 45.60, size=2.4)
    p.cota_v(30.70, 44.70, 43.80, texto="14.00", size=2.4)
    return p


# ------------------------------------------------------------------ NIVEL 1
def piso_1():
    p = marco("N1", "PISO 1  ·  Nivel +4.50", "+4.50",
              ["Sala de lectura 14 x 16 m",
               "Salas grupales 5 x 4 m"])
    pasillos(p)
    p.sala(I0, J0, 14.00, 15.00, "SALA DE LECTURA PRINCIPAL", size=3.0)
    p.sala(14.60, J0, 10.00, 8.00, "SALA DE COMPUTADORAS", size=2.7)
    p.sala(14.60, 8.60, 10.00, 6.70, "MEDIATECA", size=2.7)
    for i in range(4):
        x = 25.20 + i * 5.20
        p.sala(x, J0, 5.00, 4.00, "GRUPAL %d" % (i + 1), size=2.3)
        p.sala(x, 4.60, 5.00, 4.00, "GRUPAL %d" % (i + 5), size=2.3)
        p.muro_v(J0, 8.60, x, MI)
    p.sala(25.20, 9.20, 20.80, 6.10, "SALA DE ESTUDIO SILENCIOSO", size=2.7)
    p.sala(46.60, J0, 8.10, 15.00, "ACERVO 1", size=2.8)
    p.sala(I0, 18.80, 23.40, 11.00, "ACERVO 2", size=3.0)
    nucleo(p)
    p.sala(36.40, 18.80, 18.30, 11.00, "ACERVO 3", size=3.0)
    p.sala(I0, 29.80, 12.00, 14.90, "SALA DE INVESTIGADORES", size=2.7)
    p.sala(12.60, 29.80, 10.00, 14.90, "CUBICULOS DE INVESTIGACION", size=2.4,
           centro=(17.60, 43.20))
    for i in range(3):
        p.muro_h(12.60, 22.60, 33.50 + i * 3.60, MI)
    p.texto("textos", 17.60, 31.60, "4 cubiculos de 3.50 x 4.00", size=2.0,
            fill="#5a5a5a")
    p.sala(23.20, 29.80, 12.00, 14.90, "SALA DE REUNIONES", size=2.7)
    p.sala(35.80, 29.80, 8.00, 14.90, "BANOS", size=2.8)
    p.sala(44.40, 29.80, 10.30, 14.90, "ACERVO 4", size=2.8)

    for x in (14.30, 24.90, 46.30):
        p.muro_v(J0, 15.30, x, MI)
    p.muro_h(14.60, 24.60, 8.30, MI)
    p.muro_h(25.20, 46.00, 9.00, MI)
    p.muro_h(25.20, 46.00, 4.30, MI)
    for x in (23.40, 36.10):
        p.muro_v(18.80, 26.30, x, MI)
    for x in (12.30, 22.90, 35.50, 44.10):
        p.muro_v(29.80, J1, x, MI)

    p.puerta(6.00, 15.30, 1.20, "h", "si")
    p.puerta(19.00, 15.30, 1.20, "h", "si")
    p.puerta(30.00, 15.30, 1.20, "h", "si")
    p.puerta(50.00, 15.30, 1.20, "h", "si")
    p.puerta(8.00, 29.80, 1.20, "h", "ni")
    p.puerta(17.00, 29.80, 1.20, "h", "ni")
    p.puerta(28.00, 29.80, 1.20, "h", "ni")
    p.puerta(39.00, 29.80, 1.20, "h", "ni")
    p.puerta(48.00, 29.80, 1.20, "h", "ni")
    p.puerta(6.00, 18.80, 1.20, "h", "ni")
    p.puerta(40.00, 18.80, 1.20, "h", "ni")

    for x in (2.5, 7.0, 11.5, 17.0, 27.0, 32.0, 37.0, 42.0, 48.0, 52.0):
        p.ventana(x, J0, 2.40, "h", ME)
        p.ventana(x, J1, 2.40, "h", ME)
    for y in (3.0, 8.0, 20.0, 25.0, 33.0, 40.0):
        p.ventana(0.0, y, 2.40, "v", ME)
        p.ventana(W, y, 2.40, "v", ME)

    p.cota_h(I0, 14.30, 16.20, texto="14.00", size=2.4)
    p.cota_v(J0, 15.30, 16.10, texto="15.00", size=2.3)
    p.cota_h(25.20, 30.20, 9.60, texto="5.00 (sala grupal)", size=2.1)
    return p


# ------------------------------------------------------------------ NIVEL 2
def piso_2():
    p = marco("N2", "PISO 2  ·  Nivel +9.00", "+9.00",
              ["Planta de acervo y trabajo tecnico"])
    pasillos(p)
    p.sala(I0, J0, 16.00, 15.00, "ACERVO CERRADO A", size=3.0)
    p.sala(16.60, J0, 16.00, 15.00, "ACERVO CERRADO B", size=3.0)
    p.sala(33.20, J0, 12.00, 15.00, "LABORATORIO DE RESTAURACION", size=2.6)
    p.sala(45.80, J0, 8.90, 15.00, "DEPOSITO CLIMATIZADO", jugable=False,
           size=2.5)
    p.sala(I0, 18.80, 23.40, 11.00, "ACERVO CERRADO C", size=3.0)
    nucleo(p)
    p.sala(36.40, 18.80, 18.30, 11.00, "SALA DE CATALOGACION", size=2.8)
    p.sala(I0, 29.80, 10.00, 14.90, "OFICINA COMPARTIDA 6 x 8", size=2.4)
    p.sala(10.60, 29.80, 8.00, 14.90, "SALA DE PROFESORES", size=2.6)
    p.sala(19.20, 29.80, 7.00, 14.90, "OFICINAS 3.50 x 4.00", size=2.4)
    for i in range(3):
        p.muro_h(19.20, 26.20, 33.50 + i * 3.60, MI)
    p.sala(26.80, 29.80, 9.00, 14.90, "ARCHIVO HISTORICO", size=2.6)
    p.sala(36.40, 29.80, 8.00, 14.90, "BANOS", size=2.8)
    p.sala(45.00, 29.80, 9.70, 14.90, "DEPOSITO TECNICO", jugable=False,
           size=2.4)

    for x in (16.30, 32.90, 45.50):
        p.muro_v(J0, 15.30, x, MI)
    p.muro_v(18.80, 26.30, 23.40, MI)
    p.muro_v(18.80, 26.30, 36.10, MI)
    for x in (10.30, 18.90, 26.50, 36.10, 44.70):
        p.muro_v(29.80, J1, x, MI)

    for x in (6.0, 22.0, 38.0, 50.0):
        p.puerta(x, 15.30, 1.20, "h", "si")
    for x in (5.0, 14.0, 22.0, 31.0, 40.0, 49.0):
        p.puerta(x, 29.80, 1.20, "h", "ni")
    p.puerta(8.00, 18.80, 1.20, "h", "ni")
    p.puerta(44.00, 18.80, 1.20, "h", "ni")

    for x in (3.0, 9.0, 15.0, 21.0, 28.0, 35.0, 41.0, 48.0, 52.0):
        p.ventana(x, J0, 2.40, "h", ME)
        p.ventana(x, J1, 2.40, "h", ME)
    for y in (4.0, 11.0, 22.0, 34.0, 41.0):
        p.ventana(0.0, y, 2.40, "v", ME)
        p.ventana(W, y, 2.40, "v", ME)

    p.cota_h(I0, 16.30, 13.60, size=2.3)
    p.cota_h(19.20, 26.20, 28.60, texto="7.00", size=2.2)
    return p


# ------------------------------------------------------------------ NIVEL 3
def piso_3():
    p = marco("N3", "PISO 3  ·  Nivel +13.50", "+13.50",
              ["Direccion, administracion y sala de juntas"])
    pasillos(p)
    p.sala(I0, J0, 12.00, 15.00, "DIRECCION", size=3.0)
    p.sala(12.60, J0, 10.00, 15.00, "SALA DE JUNTAS 10 x 14", size=2.6)
    p.sala(23.20, J0, 7.00, 15.00, "SECRETARIA", size=2.7)
    p.sala(30.80, J0, 3.90, 15.00, "ESPERA", size=2.5)
    p.sala(35.30, J0, 19.40, 15.00, "SALA DE CONFERENCIAS", size=3.0)
    p.sala(I0, 18.80, 23.40, 11.00, "ADMINISTRACION", size=3.0)
    nucleo(p)
    p.sala(36.40, 18.80, 18.30, 11.00, "CONTABILIDAD Y RRHH", size=2.7)
    p.sala(I0, 29.80, 24.00, 14.90, "SALA DE DONACIONES Y LEGADOS", size=2.8)
    p.sala(24.60, 29.80, 11.00, 14.90, "SALA DE MAPAS", size=2.8)
    p.sala(36.20, 29.80, 8.00, 14.90, "BANOS", size=2.8)
    p.sala(44.80, 29.80, 9.90, 14.90, "CUARTO DE EQUIPOS", jugable=False,
           size=2.4)

    for x in (12.30, 22.90, 30.50, 34.70):
        p.muro_v(J0, 15.30, x, MI)
    p.muro_v(18.80, 26.30, 23.40, MI)
    p.muro_v(18.80, 26.30, 36.10, MI)
    for x in (24.30, 35.90, 44.50):
        p.muro_v(29.80, J1, x, MI)

    for x in (5.0, 16.0, 26.0, 32.0, 44.0):
        p.puerta(x, 15.30, 1.20, "h", "si")
    for x in (11.0, 29.0, 40.0, 49.0):
        p.puerta(x, 29.80, 1.20, "h", "ni")
    p.puerta(8.00, 18.80, 1.20, "h", "ni")
    p.puerta(45.00, 18.80, 1.20, "h", "ni")

    for x in (3.0, 8.0, 15.0, 20.0, 27.0, 33.0, 40.0, 47.0, 52.0):
        p.ventana(x, J0, 2.40, "h", ME)
        p.ventana(x, J1, 2.40, "h", ME)
    for y in (4.0, 11.0, 22.0, 34.0, 41.0):
        p.ventana(0.0, y, 2.40, "v", ME)
        p.ventana(W, y, 2.40, "v", ME)

    p.cota_h(12.60, 22.60, 13.60, texto="10.00", size=2.3)
    p.cota_h(35.30, 54.70, 13.60, texto="19.40", size=2.3)
    return p


# ----------------------------------------------------------------- SOTANOS
def sotano_1():
    """45 x 35 m, centrado bajo la huella. Unico acceso: la compuerta."""
    w, h = 45.00, 35.00
    ox, oy = (W - w) / 2.0, (H - h) / 2.0
    p = marco("S1", "SOTANO 1  ·  Nivel -4.00", "-4.00",
              ["45 x 35 m · altura libre 3.50 m",
               "Sin escalera desde planta baja"],
              w=w, h=h, ejes=False, ox=ox, oy=oy)
    p.rect("fondo", 0, 0, W, H, fill="#f4f4f4")
    p.linea("ejes", 0, 0, W, 0, stroke="#bbb", sw=0.6)
    p.texto("textos", 27.5, H + 1.2, "huella de la planta baja (55.00 x 45.00)",
            size=2.3, fill="#888")
    p.rect("ejes", 0, 0, W, H, fill="none", stroke="#c9c9c9", sw=0.8)

    a, b = ox + ME, ox + w - ME          # 5.30 .. 49.70
    c, d = oy + ME, oy + h - ME          # 5.30 .. 39.70
    y_pas0, y_pas1 = c + 15.00, c + 17.50    # pasillo 2.50 m
    alto_n = d - y_pas1                       # franja norte hasta el muro

    p.sala(a, c, 18.00, 15.00, "DEPOSITO GENERAL 1", size=2.9)
    p.sala(a + 18.15, c, 12.00, 15.00, "DEPOSITO GENERAL 2", size=2.9)
    p.sala(a + 30.30, c, 14.10, 15.00, "ARCHIVO MUERTO", size=2.8)
    p.sala(a, y_pas0, 44.40, 2.50, "", uso="circulacion")
    p.texto("textos", 27.5, y_pas0 + 1.05, "PASILLO DE SERVICIO  2.50 m",
            size=2.4)
    p.sala(a, y_pas1, 14.00, alto_n, "SALA DE MAQUINAS", jugable=False,
           size=2.6)
    p.sala(a + 14.15, y_pas1, 12.00, alto_n, "TABLEROS Y BOMBEO",
           jugable=False, size=2.5)
    p.sala(a + 26.30, y_pas1, 18.10, alto_n, "COLECCION SELLADA", size=2.8,
           centro=(41.00, 33.50))

    # misma caja que la escalera dibujada en el Sotano 2: es el mismo tramo
    escalera_sotanos(p, sube="s", etiqueta="A SOTANO 2")
    # la misma compuerta de la planta baja, vista desde abajo: mismas
    # coordenadas que en planta_baja(). propia=False porque el hueco esta en
    # la losa de la planta baja, no en la de este nivel.
    p.compuerta(46.00, 33.00, 1.80, 1.80, propia=False)
    p.rect("simbolos", 46.00, 33.00, 1.80, 1.80, fill="#f3e2c7",
           stroke="#8a6d3b", sw=1.2)
    p.linea("simbolos", 46.00, 33.00, 47.80, 34.80, stroke="#8a6d3b", sw=0.8)
    p.texto("textos", 46.90, 35.60, "COMPUERTA", size=2.1, weight="700",
            fill="#8a6d3b")
    p.texto("textos", 44.90, 32.10, "desde coleccion restringida", size=1.8,
            fill="#8a6d3b", anchor="start")

    for x in (a + 18.15, a + 30.30):
        p.muro_v(c, y_pas0, x, MI)
    p.muro_h(a, b, y_pas0, MI)
    p.muro_h(a, b, y_pas1, MI)
    for x in (a + 14.15, a + 26.30):
        p.muro_v(y_pas1, d, x, MI)
    for x in (12.00, 26.00, 40.00):
        p.puerta(x, y_pas0, 1.20, "h", "si")
    for x in (11.00, 25.00, 42.00):
        p.puerta(x, y_pas1, 1.20, "h", "ni")

    p.cota_h(ox, ox + w, oy - 3.2, texto="45.00", size=3.0)
    p.cota_v(oy, oy + h, ox - 3.2, texto="35.00", size=3.0)
    return p


def sotano_2():
    w, h = 35.00, 30.00
    ox, oy = (W - w) / 2.0, (H - h) / 2.0
    p = marco("S2", "SOTANO 2  ·  Nivel -8.00", "-8.00",
              ["35 x 30 m · altura libre 3.50 m",
               "Acceso unico desde Sotano 1"],
              w=w, h=h, ejes=False, ox=ox, oy=oy)
    p.rect("ejes", 0, 0, W, H, fill="none", stroke="#dcdcdc", sw=0.7)
    p.rect("ejes", 5, 5, 45, 35, fill="none", stroke="#c9c9c9", sw=0.8)
    p.texto("textos", 27.5, H + 1.2, "huella S1 (45 x 35) y planta baja (55 x 45)",
            size=2.2, fill="#888")

    a, b = ox + ME, ox + w - ME          # 10.30 .. 44.70
    c, d = oy + ME, oy + h - ME          # 7.80 .. 37.20
    y_pas0, y_pas1 = c + 12.00, c + 14.20     # pasillo 2.20 m
    alto_n = d - y_pas1

    p.sala(a, c, 16.00, 12.00, "BOVEDA 1", size=2.9)
    p.sala(a + 16.15, c, 18.25, 12.00, "BOVEDA 2", size=2.9)
    p.sala(a, y_pas0, 34.40, 2.20, "", uso="circulacion")
    p.texto("textos", 27.5, y_pas0 + 0.90, "PASILLO  2.20 m", size=2.3)
    p.sala(a, y_pas1, 12.00, alto_n, "SALA DE CONSULTA RESERVADA", size=2.4)
    p.sala(a + 12.15, y_pas1, 10.00, alto_n, "CAMARA FRIA", jugable=False,
           size=2.5)
    p.sala(a + 22.30, y_pas1, 12.10, alto_n, "GALERIA SELLADA", size=2.6,
           centro=(38.60, 31.00))
    escalera_sotanos(p, sube="n", etiqueta="A SOTANO 1")

    p.muro_v(c, y_pas0, a + 16.15, MI)
    p.muro_h(a, b, y_pas0, MI)
    p.muro_h(a, b, y_pas1, MI)
    for x in (a + 12.15, a + 22.30):
        p.muro_v(y_pas1, d, x, MI)
    for x in (16.00, 34.00):
        p.puerta(x, y_pas0, 1.20, "h", "si")
    for x in (15.00, 27.00, 38.00):
        p.puerta(x, y_pas1, 1.20, "h", "ni")

    p.cota_h(ox, ox + w, oy - 3.2, texto="35.00", size=3.0)
    p.cota_v(oy, oy + h, ox - 3.2, texto="30.00", size=3.0)
    return p


# ------------------------------------------------------------------- TECHO
def techo():
    p = marco("NT", "PLANO DE TECHO  ·  Nivel +18.00", "+18.00",
              ["Cubierta plana con pendiente 2 %",
               "Casa de maquinas de ascensores"])
    p.sala(I0, J0, I1 - I0, J1 - J0, "", uso="circulacion")
    p.texto("textos", 27.5, 40.0, "CUBIERTA TRANSITABLE SOLO PARA MANTENIMIENTO",
            size=2.8, weight="700", fill="#8a6d3b")
    p.texto("textos", 27.5, 38.2, "espacio no jugable", size=2.4, fill="#8a6d3b")
    for i, x in enumerate(EJES_X[:-1]):
        p.linea("simbolos", x + 2.75, J0, x + 2.75, J1, stroke="#c8c8c8", sw=0.6)
    for y in EJES_Y[1:-1]:
        p.linea("simbolos", I0, y, I1, y, stroke="#c8c8c8", sw=0.6)
    for x, y in ((6.0, 6.0), (27.5, 6.0), (49.0, 6.0), (6.0, 38.0),
                 (27.5, 38.0), (49.0, 38.0)):
        p.add("simbolos", '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#cfe0f0" '
                          'stroke="#333" stroke-width="0.8"/>'
              % (p.px(x), p.py(y), 0.55 * 22.0))
        p.texto("textos", x, y - 1.5, "sumidero", size=1.9, fill="#555")
    ancho = ancho_nucleo(2)
    fondo = tramos(H_PISO, 7.50 - 0.60)[4]
    p.sala(23.80, 18.80, ancho, 7.50, "CASA DE MAQUINAS", jugable=False,
           size=2.6)
    p.rect("simbolos", 24.10, 26.00 - fondo, 2 * ANC_PRINCIPAL + OJO, fondo,
           fill="none", stroke=TINTA_ESC, sw=0.9,
           extra='stroke-dasharray="6,4"')
    p.texto("textos", 26.40, 19.90, "llegada de la escalera", size=1.9,
            fill="#5a5a5a")
    p.texto("textos", 14.0, 22.0, "pendiente 2 % ->", size=2.3, fill="#666")
    p.texto("textos", 42.0, 22.0, "<- pendiente 2 %", size=2.3, fill="#666")
    return p


# ---------------------------------------------------------------- SECCION
def seccion():
    niveles = [("-8.00", -8.00, "SOTANO 2"), ("-4.00", -4.00, "SOTANO 1"),
               ("+0.00", 0.00, "PLANTA BAJA"), ("+4.50", 4.50, "PISO 1"),
               ("+9.00", 9.00, "PISO 2"), ("+13.50", 13.50, "PISO 3"),
               ("+18.00", 18.00, "CUBIERTA")]
    p = Plano("SECCION A-A", EDIFICIO, W, 30.0, margen_izq=17.0,
              margen_inf=13.0, margen_der=26.0, margen_sup=6.0)
    base = 10.0                      # -8.00 se dibuja en y=2.00
    def Y(z):
        return base + z

    p.rect("fondo", 0, Y(0.0), W, 18.0, fill="#f7f9fc")
    p.rect("fondo", 5.0, Y(-4.0), 45.0, 4.0, fill="#eef0f2")
    p.rect("fondo", 10.0, Y(-8.0), 35.0, 4.0, fill="#e8eaec")
    for etq, z, nom in niveles:
        p.linea("simbolos", -1.5, Y(z), W + 1.5, Y(z), stroke="#555", sw=1.0)
        p.texto("textos", -2.2, Y(z) + 0.35, etq, size=2.5, anchor="end",
                weight="600")
        if nom != "CUBIERTA":
            p.texto("textos", W + 2.5, Y(z) + 1.8, nom, size=2.3, anchor="start",
                    fill="#555")
    p.muro_v(Y(-8.0), Y(18.0), 0.0, ME, ext=True)
    p.muro_v(Y(-8.0), Y(18.0), W, ME, ext=True)
    for z in (0.0, 4.5, 9.0, 13.5, 18.0):
        p.rect("muros", 0.0, Y(z) - 0.15, W, 0.30, fill="#1b1b1b")
    for z in (-4.0, -8.0):
        ancho = 45.0 if z == -4.0 else 35.0
        p.rect("muros", (W - ancho) / 2.0, Y(z) - 0.15, ancho, 0.30,
               fill="#1b1b1b")
        p.muro_v(Y(z), Y(z + 4.0), (W - ancho) / 2.0, ME, ext=True)
        p.muro_v(Y(z), Y(z + 4.0), (W + ancho) / 2.0, ME, ext=True)

    # nucleo de escaleras seccionado
    for z in (0.0, 4.5, 9.0, 13.5):
        p.rect("simbolos", 24.1, Y(z), 4.6, H_PISO - 0.3, fill="#dfe8f2",
               stroke="#666", sw=0.7)
        n = int((H_PISO - 0.3) / 0.17)
        for i in range(1, n, 2):
            yy = Y(z) + i * 0.17
            p.linea("simbolos", 24.1 + (i / float(n)) * 4.6, yy,
                    24.1 + ((i + 1) / float(n)) * 4.6, yy, stroke="#777", sw=0.5)
        p.rect("simbolos", 29.1, Y(z), 4.2, H_PISO - 0.3, fill="#eef4fb",
               stroke="#666", sw=0.7)
    p.texto("textos", 26.4, Y(19.2), "nucleo", size=2.2, fill="#555")

    for etq, z, nom in niveles[:-1]:
        alto = H_SOT if z < 0 else H_PISO
        p.cota_v(Y(z), Y(z + alto), -6.5, texto="%.2f" % alto, size=2.4)
    p.cota_v(Y(0.0), Y(18.0), -9.5, texto="18.00  (4 pisos)", size=2.8)
    p.cota_v(Y(-8.0), Y(18.0), -12.5, texto="26.00  (total)", size=2.8)
    p.cota_h(0, W, Y(-9.5), texto="55.00", size=3.0)

    p.texto("textos", 27.5, Y(20.5), "SECCION A-A  ·  corte por el nucleo",
            size=3.6, weight="700")
    p.panel(PROYECTO, EDIFICIO, "SECCION A-A",
            notas=["Corte transversal por el nucleo",
                   "Altura de piso 4.50 m",
                   "Sotanos 4.00 m (3.50 libre)",
                   "Sobre rasante 18.00 m",
                   "Total con sotanos 26.00 m",
                   "S1 sin escalera desde N0"],
            leyenda_items=LEYENDA)
    return p


# -------------------------------------------------------------- ELEVACIONES
def elevacion(nombre, largo, titulo, ventanas_por_piso, acceso=True):
    p = Plano(titulo, EDIFICIO, largo, 26.0, margen_izq=11.0, margen_inf=11.0,
              margen_der=26.0, margen_sup=6.0)
    base = 4.0
    def Y(z):
        return base + z
    p.rect("fondo", 0, Y(0), largo, 18.0, fill="#f2f5f9")
    p.rect("muros", 0, Y(18.0), largo, 0.45, fill="#1b1b1b")
    p.linea("simbolos", -2.0, Y(0), largo + 2.0, Y(0), stroke="#333", sw=1.6)
    p.rect("fondo", -2.0, Y(-1.2), largo + 4.0, 1.2, fill="#e4e0d8")
    p.texto("textos", largo / 2.0, Y(-0.9), "terreno", size=2.2, fill="#666")

    for i in range(4):
        z = i * H_PISO
        p.linea("simbolos", 0, Y(z), largo, Y(z), stroke="#999", sw=0.7,
                extra='stroke-dasharray="6,4"')
        p.texto("textos", -1.2, Y(z) + 0.3, "+%.2f" % z, size=2.2, anchor="end",
                fill="#555")
        for x in ventanas_por_piso:
            p.rect("simbolos", x, Y(z) + 1.10, 2.40, 1.80, fill="#cfe0f0",
                   stroke="#333", sw=0.8)
    p.texto("textos", -1.2, Y(18.0) + 0.3, "+18.00", size=2.2, anchor="end",
            fill="#555")

    if acceso:
        cx = largo / 2.0
        p.rect("simbolos", cx - 1.10, Y(0), 2.20, 2.80, fill="#fff",
               stroke="#1b1b1b", sw=1.4)
        p.texto("textos", cx, Y(1.2), "ACCESO", size=2.3, weight="600")
        p.rect("simbolos", cx - 4.0, Y(2.9), 8.0, 0.5, fill="#b9c6d4",
               stroke="#333", sw=0.7)
        p.texto("textos", cx, Y(3.9), "marquesina", size=2.0, fill="#555")

    p.cota_v(Y(0), Y(18.0), -4.2, texto="18.00", size=2.8)
    for i in range(4):
        p.cota_v(Y(i * H_PISO), Y((i + 1) * H_PISO), -2.2, texto="4.50",
                 size=2.2)
    p.cota_h(0, largo, Y(-3.2), texto="%.2f" % largo, size=3.0)
    p.texto("textos", largo / 2.0, Y(20.0), titulo, size=3.6, weight="700")
    p.panel(PROYECTO, EDIFICIO, titulo,
            notas=["Altura sobre rasante 18.00 m",
                   "4 pisos de 4.50 m",
                   "Ventana 2.40 x 1.80",
                   "Antepecho 1.10 m",
                   "Puerta doble de acceso 2.20 m"],
            leyenda_items=())
    return p


# ----------------------------------------------------------------- SALIDA
def dxf_planta_baja(ruta):
    d = DXF()
    d.rect(0, 0, W, H, "MURO_EXT")
    d.rect(ME, ME, W - 2 * ME, H - 2 * ME, "MURO_EXT")
    for x in EJES_X:
        d.linea(x, -2, x, H + 2, "EJES")
    for y in EJES_Y:
        d.linea(-2, y, W + 2, y, "EJES")
    salas = [(21.50, ME, 12.00, 15.00, "VESTIBULO"),
             (14.00, ME, 6.00, 8.00, "RECEPCION"),
             (35.00, ME, 5.00, 7.00, "VIGILANCIA"),
             (44.70, 30.70, 10.00, 14.00, "COLECCION RESTRINGIDA"),
             (23.80, 18.80, ancho_nucleo(2), 7.50, "NUCLEO"),
             (ME, 15.30, W - 2 * ME, 3.50, "PASILLO PRINCIPAL")]
    for x, y, w, h, n in salas:
        d.rect(x, y, w, h, "MUROS")
        d.texto(x + 0.4, y + h - 1.0, n, 0.7, "TEXTOS")
        d.texto(x + 0.4, y + h - 2.0, "%.2f x %.2f" % (w, h), 0.5, "COTAS")
    d.texto(0, H + 3.0, "BIBLIOTECA CENTRAL - PLANTA BAJA - metros", 1.0, "TEXTOS")
    return d.guardar(ruta)


LAMINAS = [("S2_Sotano2", sotano_2), ("S1_Sotano1", sotano_1),
           ("N0_PlantaBaja", planta_baja), ("N1_Piso1", piso_1),
           ("N2_Piso2", piso_2), ("N3_Piso3", piso_3),
           ("NT_Techo", techo), ("SEC_A-A", seccion),
           ("ELE_Sur_Principal",
            lambda: elevacion("sur", W, "ELEVACION SUR (PRINCIPAL)",
                              [3.0, 8.0, 13.0, 18.0, 37.0, 42.0, 47.0, 52.0])),
           ("ELE_Este_Lateral",
            lambda: elevacion("este", H, "ELEVACION ESTE (LATERAL)",
                              [3.0, 8.0, 14.0, 20.0, 26.0, 32.0, 38.0],
                              acceso=False))]


def main():
    creados = []
    for nombre, fn in LAMINAS:
        ruta = os.path.join(AQUI, "%s.svg" % nombre)
        fn().guardar(ruta)
        creados.append(ruta)
        print("  SVG  %s" % os.path.basename(ruta))
    creados.append(dxf_planta_baja(os.path.join(AQUI, "N0_PlantaBaja.dxf")))
    print("  DXF  N0_PlantaBaja.dxf")
    print("\n%d archivos generados en %s" % (len(creados), AQUI))
    return creados


if __name__ == "__main__":
    main()
