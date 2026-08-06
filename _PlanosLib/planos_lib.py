# -*- coding: utf-8 -*-
"""Libreria de dibujo de planos arquitectonicos para Proyecto Memoria.

Todo se modela en METROS, con el eje Y hacia el norte (arriba en el plano),
igual que en Blender: 1 unidad = 1 metro. En Unreal, 1 m = 100 uu.

El SVG se genera a una escala fija de pixeles por metro; la escala real la da
la barra grafica, que se dibuja con la misma constante, asi que el plano sigue
siendo acotado y medible aunque se reescale la imagen.

Convenios de dibujo
-------------------
- Los muros se dibujan macizos y despues se "perforan" con los huecos, que se
  pintan del color del papel. Por eso el orden de dibujo importa:
  muros -> huecos -> simbolos (puertas, ventanas) -> textos y cotas.
- Las cotas se escriben en metros con dos decimales.

Esta libreria es comun a todos los edificios; la DISTRIBUCION de cada uno vive
en su propio archivo <Edificio>/Planos/*.py. No hay plantas genericas.
"""

import math
import os

MPP = 22.0          # pixeles por metro en el SVG

# Escaleras (Guia seccion 5). Con estos valores se dimensiona el cajon:
# ancho = 2 * ANC + OJO ; fondo = ceil(n/2) * HUELLA + DESCANSO
HUELLA, CONTRAHUELLA = 0.30, 0.17
OJO, DESCANSO, DESCANSO_MIN = 0.20, 2.20, 2.00
ANC_PRINCIPAL, ANC_SECUNDARIA = 2.20, 1.50

# Nucleo tipo: escalera de dos tramos de 2.20 (4.60 de cajon) + dos ascensores
# de 2.00 x 2.80 en fila, con su vestibulo delante.
ASC_ANCHO, ASC_FONDO = 2.00, 2.80


def ancho_nucleo(ascensores=2):
    """Ancho minimo de un nucleo: escalera de dos tramos + fila de ascensores."""
    w = 0.30 + (2 * ANC_PRINCIPAL + OJO) + 0.30
    if ascensores:
        w += 0.40 + ascensores * ASC_ANCHO + (ascensores - 1) * OJO
    return w


ANCHO_NUCLEO = ancho_nucleo(2)          # 9.80


def tramos(altura, fondo_max=None, huella=HUELLA):
    """Reparte una altura de piso en dos tramos con descanso.

    Devuelve (n, n1, n2, contrahuella, fondo del cajon, descanso). Si se da
    `fondo_max`, el descanso se recorta hasta el minimo de la Guia (2.00)
    para intentar caber; si aun asi no cabe, se devuelve el fondo posible y
    quien lo use vera que la huella no sale.
    """
    n = max(2, int(round(altura / CONTRAHUELLA)))
    while altura / n > 0.18:
        n += 1
    while n > 2 and altura / n < 0.16:
        n -= 1
    n1, n2 = (n + 1) // 2, n - (n + 1) // 2
    for desc in (DESCANSO, DESCANSO_MIN):
        fondo = n1 * huella + desc
        if fondo_max is None or fondo <= fondo_max + 1e-9:
            return n, n1, n2, altura / n, fondo, desc
    return n, n1, n2, altura / n, fondo_max, fondo_max - n1 * huella
PAPEL = "#ffffff"
TINTA = "#1b1b1b"
MURO_EXT = "#1b1b1b"
MURO_INT = "#3d3d3d"
COTA = "#b03030"
EJE = "#7a9ec4"
TEXTO = "#1b1b1b"
JUGABLE = "#eef4fb"
NO_JUGABLE = "#e6e2da"
CIRCULACION = "#f6f1e3"
VERTICAL = "#dfe8f2"


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


class Plano(object):
    """Una lamina: dibujo en metros + cajetin."""

    def __init__(self, titulo, subtitulo, ancho_m, alto_m,
                 margen_izq=9.0, margen_inf=7.0, margen_der=17.0, margen_sup=6.5,
                 edificio="", nivel="", escala="1:200"):
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.edificio = edificio
        self.nivel = nivel
        self.escala_txt = escala
        self.W = ancho_m
        self.H = alto_m
        self.mi, self.mb = margen_izq, margen_inf
        self.md, self.ms = margen_der, margen_sup
        self.total_w = ancho_m + margen_izq + margen_der
        self.total_h = alto_m + margen_inf + margen_sup
        self.capas = {"fondo": [], "muros": [], "huecos": [], "simbolos": [],
                      "textos": [], "cotas": [], "ejes": [], "cajetin": []}
        # Registro metrico de la lamina: cada elemento arquitectonico anota
        # aqui sus medidas reales en metros, ademas de dibujarse. El modelo 3D
        # se construye leyendo esto, asi que el .blend no puede desviarse del
        # plano: son la misma llamada.
        self.reg = []

    def anotar(self, tipo, **kw):
        kw["tipo"] = tipo
        self.reg.append(kw)

    # ---------- transformacion metros -> pixeles ----------
    def px(self, x):
        return (x + self.mi) * MPP

    def py(self, y):
        return (self.total_h - (y + self.mb)) * MPP

    def add(self, capa, svg):
        self.capas[capa].append(svg)

    # ---------- primitivas ----------
    def rect(self, capa, x, y, w, h, fill="none", stroke="none", sw=0.0,
             extra=""):
        self.add(capa, '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" '
                       'fill="%s" stroke="%s" stroke-width="%.2f" %s/>'
                 % (self.px(x), self.py(y + h), w * MPP, h * MPP,
                    fill, stroke, sw, extra))

    def linea(self, capa, x1, y1, x2, y2, stroke=TINTA, sw=1.0, extra=""):
        self.add(capa, '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" '
                       'stroke="%s" stroke-width="%.2f" %s/>'
                 % (self.px(x1), self.py(y1), self.px(x2), self.py(y2),
                    stroke, sw, extra))

    def texto(self, capa, x, y, s, size=3.4, anchor="middle", fill=TEXTO,
              weight="normal", rot=0, family="Segoe UI, Arial, sans-serif"):
        tr = ""
        if rot:
            tr = ' transform="rotate(%d %.2f %.2f)"' % (rot, self.px(x), self.py(y))
        self.add(capa, '<text x="%.2f" y="%.2f" font-size="%.2f" fill="%s" '
                       'text-anchor="%s" font-weight="%s" '
                       'font-family="%s"%s>%s</text>'
                 % (self.px(x), self.py(y), size * MPP / 3.4 * 0.9, fill,
                    anchor, weight, family, tr, esc(s)))

    def poli(self, capa, pts, fill="none", stroke="none", sw=0.0):
        d = " ".join("%.2f,%.2f" % (self.px(p[0]), self.py(p[1])) for p in pts)
        self.add(capa, '<polygon points="%s" fill="%s" stroke="%s" '
                       'stroke-width="%.2f"/>' % (d, fill, stroke, sw))

    # ---------- elementos arquitectonicos ----------
    def muro_h(self, x1, x2, y, t, ext=False):
        """Muro horizontal centrado en y."""
        self.anotar("muro", orient="h", a=min(x1, x2), b=max(x1, x2), c=y,
                    t=t, ext=ext)
        self.rect("muros", min(x1, x2), y - t / 2.0, abs(x2 - x1), t,
                  fill=MURO_EXT if ext else MURO_INT)

    def muro_v(self, y1, y2, x, t, ext=False):
        self.anotar("muro", orient="v", a=min(y1, y2), b=max(y1, y2), c=x,
                    t=t, ext=ext)
        self.rect("muros", x - t / 2.0, min(y1, y2), t, abs(y2 - y1),
                  fill=MURO_EXT if ext else MURO_INT)

    def contorno(self, x, y, w, h, t=0.30):
        """Muro perimetral macizo."""
        self.muro_h(x, x + w, y, t, ext=True)
        self.muro_h(x, x + w, y + h, t, ext=True)
        self.muro_v(y, y + h, x, t, ext=True)
        self.muro_v(y, y + h, x + w, t, ext=True)

    def sala(self, x, y, w, h, nombre, uso="", jugable=True, size=3.1,
             centro=None, dim=True):
        self.anotar("sala", x=x, y=y, w=w, h=h, nombre=nombre, uso=uso,
                    jugable=jugable)
        color = JUGABLE if jugable else NO_JUGABLE
        if uso == "circulacion":
            color = CIRCULACION
        elif uso == "vertical":
            color = VERTICAL
        self.rect("fondo", x, y, w, h, fill=color)
        if not nombre:
            return                      # relleno sin rotular
        cx, cy = (x + w / 2.0, y + h / 2.0) if centro is None else centro
        self.texto("textos", cx, cy + 0.55, nombre, size=size, weight="600")
        if dim:
            self.texto("textos", cx, cy - 1.0, "%.2f x %.2f m" % (w, h),
                       size=size * 0.78, fill="#5a5a5a")
        if not jugable:
            self.texto("textos", cx, cy - 2.3, "no jugable", size=size * 0.72,
                       fill="#8a6d3b")

    def hueco(self, x, y, w, h):
        """Perfora el muro (se pinta del color del papel)."""
        self.rect("huecos", x, y, w, h, fill=PAPEL)

    def puerta(self, x, y, ancho, orient="h", giro="ni", t=0.15, doble=False,
               emergencia=False):
        """Puerta con hoja y arco de barrido.

        orient: 'h' muro horizontal, 'v' muro vertical.
        giro:   'ni','nd','si','sd' (norte/sur + izquierda/derecha) para 'h';
                'ei','ed','oi','od' para 'v'.
        (x, y) es el extremo inicial del hueco.
        """
        self.anotar("puerta", x=x, y=y, ancho=ancho, orient=orient, t=t,
                    doble=doble, emergencia=emergencia)
        col = "#a33" if emergencia else TINTA
        if orient == "h":
            self.hueco(x, y - t / 2.0 - 0.02, ancho, t + 0.04)
            hojas = [(x, ancho / 2.0 if doble else ancho, 1)]
            if doble:
                hojas.append((x + ancho, ancho / 2.0, -1))
            arriba = 1 if giro[0] == "n" else -1
            for bx, la, sg in hojas:
                ex = bx + sg * la
                self.linea("simbolos", bx, y, ex, y + arriba * la * 0.0,
                           stroke=col, sw=1.0)
                self.linea("simbolos", bx, y, bx, y + arriba * la,
                           stroke=col, sw=1.6)
                self.add("simbolos",
                         '<path d="M %.2f %.2f A %.2f %.2f 0 0 %d %.2f %.2f" '
                         'fill="none" stroke="%s" stroke-width="0.8" '
                         'stroke-dasharray="3,3"/>'
                         % (self.px(bx), self.py(y + arriba * la),
                            la * MPP, la * MPP,
                            1 if (sg * arriba) > 0 else 0,
                            self.px(ex), self.py(y), col))
        else:
            self.hueco(x - t / 2.0 - 0.02, y, t + 0.04, ancho)
            hojas = [(y, ancho / 2.0 if doble else ancho, 1)]
            if doble:
                hojas.append((y + ancho, ancho / 2.0, -1))
            der = 1 if giro[0] == "e" else -1
            for by, la, sg in hojas:
                ey = by + sg * la
                self.linea("simbolos", x, by, x + der * la, by,
                           stroke=col, sw=1.6)
                self.add("simbolos",
                         '<path d="M %.2f %.2f A %.2f %.2f 0 0 %d %.2f %.2f" '
                         'fill="none" stroke="%s" stroke-width="0.8" '
                         'stroke-dasharray="3,3"/>'
                         % (self.px(x + der * la), self.py(by),
                            la * MPP, la * MPP,
                            0 if (sg * der) > 0 else 1,
                            self.px(x), self.py(ey), col))

    def ventana(self, x, y, largo, orient="h", t=0.30):
        self.anotar("ventana", x=x, y=y, largo=largo, orient=orient, t=t)
        if orient == "h":
            self.hueco(x, y - t / 2.0 - 0.02, largo, t + 0.04)
            self.rect("simbolos", x, y - t / 2.0, largo, t, fill="#dbe9f6",
                      stroke=TINTA, sw=0.7)
            self.linea("simbolos", x, y, x + largo, y, stroke=TINTA, sw=0.7)
        else:
            self.hueco(x - t / 2.0 - 0.02, y, t + 0.04, largo)
            self.rect("simbolos", x - t / 2.0, y, t, largo, fill="#dbe9f6",
                      stroke=TINTA, sw=0.7)
            self.linea("simbolos", x, y, x, y + largo, stroke=TINTA, sw=0.7)

    def escalera(self, x, y, w, h, n=None, sube="n", etiqueta="ESCALERA"):
        """Escalera recta con peldanos y flecha de subida."""
        self.anotar("escalera", x=x, y=y, w=w, h=h,
                    n=n or max(2, int(h / 0.30)), sube=sube,
                    etiqueta=etiqueta)
        self.rect("fondo", x, y, w, h, fill=VERTICAL)
        self.rect("simbolos", x, y, w, h, fill="none", stroke=TINTA, sw=1.0)
        huella = 0.30
        n = n or max(2, int(h / huella))
        for i in range(1, n):
            yy = y + i * (h / float(n))
            self.linea("simbolos", x, yy, x + w, yy, stroke="#666", sw=0.6)
        cx = x + w / 2.0
        y0, y1 = (y + 0.5, y + h - 0.5) if sube == "n" else (y + h - 0.5, y + 0.5)
        self.linea("simbolos", cx, y0, cx, y1, stroke=COTA, sw=1.4)
        d = 0.45 if sube == "n" else -0.45
        self.poli("simbolos", [(cx, y1), (cx - 0.28, y1 - d), (cx + 0.28, y1 - d)],
                  fill=COTA)
        self.texto("textos", cx, y + h / 2.0, etiqueta, size=2.5, rot=-90,
                   weight="600")

    def escalera_doble(self, x, y, w, h, anc, descanso, n1, n2, sube="n",
                       etiqueta="ESCALERA", ojo=OJO):
        """Escalera de dos tramos con descanso al fondo.

        (x, y, w, h) es el cajon completo, con w = 2*anc + ojo y
        h = n1 * huella + descanso. El tramo de subida ocupa la mitad del
        ancho proxima al arranque; el de vuelta, la otra mitad. El descanso
        cruza todo el ancho al fondo del cajon.

        Es la unica forma de meter una escalera de 0.30 de huella y 0.17 de
        contrahuella en un nucleo de 7.50 m de fondo: un tramo recto para
        4.50 m de altura necesitaria 7.80 m de desarrollo.
        """
        self.anotar("escalera2", x=x, y=y, w=w, h=h, anc=anc, ojo=ojo,
                    descanso=descanso, n1=n1, n2=n2, sube=sube,
                    etiqueta=etiqueta)
        run = h - descanso
        hu = run / float(n1)
        V = (lambda v: y + v) if sube == "n" else (lambda v: y + h - v)

        self.rect("fondo", x, y, w, h, fill=VERTICAL)
        self.rect("simbolos", x, y, w, h, fill="none", stroke=TINTA, sw=1.0)
        for i in range(1, n1):
            v = V(i * hu)
            self.linea("simbolos", x, v, x + anc, v, stroke="#666", sw=0.6)
        for i in range(1, n2):
            v = V(run - i * hu)
            self.linea("simbolos", x + anc + ojo, v, x + w, v, stroke="#666",
                       sw=0.6)
        a, b = sorted((V(0.0), V(run)))
        self.rect("huecos", x + anc, a, ojo, b - a, fill=PAPEL)
        self.rect("simbolos", x + anc, a, ojo, b - a, fill="none",
                  stroke="#888", sw=0.6)
        self.linea("simbolos", x, V(run), x + w, V(run), stroke=TINTA, sw=1.0)

        self._flecha(x + anc / 2.0, V(0.5), V(run - 0.4))
        self._flecha(x + anc + ojo + anc / 2.0, V(run - 0.4), V(0.5))
        self.texto("textos", x + w / 2.0, V(run / 2.0), etiqueta, size=2.4,
                   rot=-90, weight="600")

    def _flecha(self, cx, y0, y1):
        self.linea("simbolos", cx, y0, cx, y1, stroke=COTA, sw=1.4)
        d = 0.42 if y1 > y0 else -0.42
        self.poli("simbolos", [(cx, y1), (cx - 0.26, y1 - d),
                               (cx + 0.26, y1 - d)], fill=COTA)

    def ascensor(self, x, y, w, h, etiqueta="ASCENSOR"):
        self.anotar("ascensor", x=x, y=y, w=w, h=h, etiqueta=etiqueta)
        self.rect("fondo", x, y, w, h, fill=VERTICAL)
        self.rect("simbolos", x, y, w, h, fill="none", stroke=TINTA, sw=1.0)
        self.linea("simbolos", x, y, x + w, y + h, stroke="#888", sw=0.7)
        self.linea("simbolos", x + w, y, x, y + h, stroke="#888", sw=0.7)
        self.texto("textos", x + w / 2.0, y + h / 2.0 - 0.3, etiqueta, size=2.2,
                   weight="600")

    def compuerta(self, x, y, w, h, propia=True):
        """Anota una compuerta en el forjado. No dibuja: el simbolo lo pone
        cada lamina con su propia rotulacion. Sirve para que el modelo 3D
        perfore la losa en el sitio exacto.

        propia=False cuando la lamina la dibuja solo como referencia porque el
        hueco esta en la losa del nivel de arriba."""
        self.anotar("compuerta", x=x, y=y, w=w, h=h, propia=propia)

    def salida(self, x, y, texto="SALIDA", dy=-1.9, anchor="middle"):
        self.anotar("salida", x=x, y=y, texto=texto)
        self.add("simbolos", '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#1f7a34" '
                             'opacity="0.9"/>'
                 % (self.px(x), self.py(y), 0.62 * MPP))
        self.texto("textos", x, y - 0.28, "S", size=3.0, fill="#fff", weight="700")
        self.texto("textos", x + (1.0 if anchor == "start" else 0.0), y + dy,
                   texto, size=2.1, fill="#1f7a34", weight="600", anchor=anchor)

    # ---------- cotas ----------
    def cota_h(self, x1, x2, y, texto=None, ext=0.0, size=2.5):
        self.linea("cotas", x1, y, x2, y, stroke=COTA, sw=0.9)
        for xx in (x1, x2):
            self.linea("cotas", xx, y - 0.42, xx, y + 0.42, stroke=COTA, sw=0.9)
            if ext:
                self.linea("cotas", xx, y, xx, y + ext, stroke=COTA, sw=0.4,
                           extra='stroke-dasharray="4,3"')
        t = texto if texto is not None else "%.2f" % abs(x2 - x1)
        self.texto("cotas", (x1 + x2) / 2.0, y + 0.45, t, size=size, fill=COTA,
                   weight="600")

    def cota_v(self, y1, y2, x, texto=None, ext=0.0, size=2.5):
        self.linea("cotas", x, y1, x, y2, stroke=COTA, sw=0.9)
        for yy in (y1, y2):
            self.linea("cotas", x - 0.42, yy, x + 0.42, yy, stroke=COTA, sw=0.9)
            if ext:
                self.linea("cotas", x, yy, x + ext, yy, stroke=COTA, sw=0.4,
                           extra='stroke-dasharray="4,3"')
        t = texto if texto is not None else "%.2f" % abs(y2 - y1)
        self.texto("cotas", x - 0.5, (y1 + y2) / 2.0, t, size=size, fill=COTA,
                   weight="600", rot=-90)

    def cadena_h(self, xs, y, ext=0.0):
        for a, b in zip(xs[:-1], xs[1:]):
            self.cota_h(a, b, y, ext=ext, size=2.2)

    def cadena_v(self, ys, x, ext=0.0):
        for a, b in zip(ys[:-1], ys[1:]):
            self.cota_v(a, b, x, ext=ext, size=2.2)

    # ---------- reticula estructural ----------
    def reticula(self, xs, ys, x0, x1, y0, y1, ambos=False):
        """Retícula estructural. Por defecto las burbujas van solo arriba y a
        la izquierda, para no chocar con las cotas parciales del otro lado."""
        for i, x in enumerate(xs):
            self.linea("ejes", x, y0 - 1.6, x, y1 + 1.6, stroke=EJE, sw=0.5,
                       extra='stroke-dasharray="10,4,2,4"')
            for yy in ((y1 + 2.6, y0 - 2.6) if ambos else (y1 + 2.6,)):
                self.add("ejes", '<circle cx="%.2f" cy="%.2f" r="%.2f" '
                                 'fill="#fff" stroke="%s" stroke-width="0.9"/>'
                         % (self.px(x), self.py(yy), 0.72 * MPP, EJE))
                self.texto("ejes", x, yy - 0.32, str(i + 1), size=2.3,
                           fill="#2b5f8f", weight="700")
        for j, y in enumerate(ys):
            self.linea("ejes", x0 - 1.6, y, x1 + 1.6, y, stroke=EJE, sw=0.5,
                       extra='stroke-dasharray="10,4,2,4"')
            for xx in ((x0 - 2.6, x1 + 2.6) if ambos else (x0 - 2.6,)):
                self.add("ejes", '<circle cx="%.2f" cy="%.2f" r="%.2f" '
                                 'fill="#fff" stroke="%s" stroke-width="0.9"/>'
                         % (self.px(xx), self.py(y), 0.72 * MPP, EJE))
                self.texto("ejes", xx, y - 0.32, chr(65 + j), size=2.3,
                           fill="#2b5f8f", weight="700")

    # ---------- rotulacion de lamina ----------
    def norte(self, x, y, r=2.2):
        self.add("cajetin", '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" '
                            'stroke="%s" stroke-width="1.1"/>'
                 % (self.px(x), self.py(y), r * MPP, TINTA))
        self.poli("cajetin", [(x, y + r * 0.92), (x - r * 0.34, y - r * 0.35),
                              (x, y - r * 0.12)], fill=TINTA)
        self.poli("cajetin", [(x, y + r * 0.92), (x + r * 0.34, y - r * 0.35),
                              (x, y - r * 0.12)], fill="#fff", stroke=TINTA, sw=0.9)
        self.texto("cajetin", x, y + r * 1.25, "N", size=3.0, weight="700")

    def barra_escala(self, x, y, metros=10, paso=2):
        alto = 0.5
        for i in range(0, metros, paso):
            self.rect("cajetin", x + i, y, paso, alto,
                      fill=TINTA if (i // paso) % 2 == 0 else "#fff",
                      stroke=TINTA, sw=0.7)
            self.texto("cajetin", x + i, y - 1.05, str(i), size=2.2)
        self.texto("cajetin", x + metros, y - 1.05, str(metros), size=2.2)
        self.texto("cajetin", x + metros / 2.0, y + 1.05,
                   "escala grafica  ·  metros", size=2.2, fill="#555")

    def leyenda(self, x, y, items):
        self.texto("cajetin", x, y, "LEYENDA", size=2.8, anchor="start",
                   weight="700")
        yy = y - 1.7
        for color, txt in items:
            self.rect("cajetin", x, yy - 0.55, 1.5, 1.0, fill=color,
                      stroke="#999", sw=0.6)
            self.texto("cajetin", x + 2.0, yy - 0.35, txt, size=2.3,
                       anchor="start")
            yy -= 1.9

    def panel(self, proyecto, edificio, lamina, notas=(), leyenda_items=(),
              escala_m=10, escala_paso=2):
        """Columna derecha completa: cajetin, notas, norte, leyenda y escala.

        Se dibuja como una sola unidad para que nada se solape: antes el norte
        y la leyenda quedaban debajo del recuadro del cajetin.
        """
        x = self.W + 2.0
        anchoc = self.md - 4.0
        # el recuadro se dibuja al final, cuando ya se sabe hasta donde llega
        # el contenido, y se inserta debajo de el
        marca = len(self.capas["cajetin"])

        y = self.H - 2.0
        self.texto("cajetin", x + 0.8, y, proyecto, size=2.5, anchor="start",
                   weight="700")
        y -= 2.0
        self.texto("cajetin", x + 0.8, y, edificio, size=2.9, anchor="start",
                   weight="700", fill="#2b5f8f")
        y -= 1.2
        self.linea("cajetin", x + 0.6, y, x + anchoc - 0.6, y, stroke="#bbb",
                   sw=0.9)
        y -= 2.2
        self.texto("cajetin", x + 0.8, y, lamina, size=2.7, anchor="start",
                   weight="600")
        y -= 2.2
        for n in notas:
            self.texto("cajetin", x + 0.8, y, n, size=2.05, anchor="start",
                       fill="#444")
            y -= 1.55
        y -= 0.8
        self.linea("cajetin", x + 0.6, y, x + anchoc - 0.6, y, stroke="#e0e0e0",
                   sw=0.7)

        # --- norte ---
        y -= 4.2
        self.norte(x + anchoc / 2.0, y, r=2.0)
        y -= 4.0
        self.linea("cajetin", x + 0.6, y, x + anchoc - 0.6, y, stroke="#e0e0e0",
                   sw=0.7)

        # --- leyenda ---
        if leyenda_items:
            y -= 1.8
            self.leyenda(x + 0.8, y, leyenda_items)
            y -= 1.9 * len(leyenda_items) + 1.6
            self.linea("cajetin", x + 0.6, y, x + anchoc - 0.6, y,
                       stroke="#e0e0e0", sw=0.7)

        # --- escala grafica ---
        y -= 3.0
        self.barra_escala(x + 0.8, y, metros=escala_m, paso=escala_paso)
        y -= 2.8
        self.texto("cajetin", x + 0.8, y, "Cotas en metros", size=2.1,
                   anchor="start", fill="#666")
        y -= 1.5
        self.texto("cajetin", x + 0.8, y, "1 m = 1 u Blender = 100 uu Unreal",
                   size=2.1, anchor="start", fill="#666")

        base = y - 1.8
        caja = ('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" '
                'fill="#fbfbfb" stroke="%s" stroke-width="1.1"/>'
                % (self.px(x), self.py(self.H), anchoc * MPP,
                   (self.H - base) * MPP, TINTA))
        self.capas["cajetin"].insert(marca, caja)
        return x + 0.8, y

    # ---------- salida ----------
    def svg(self):
        w = self.total_w * MPP
        h = self.total_h * MPP
        partes = ['<svg xmlns="http://www.w3.org/2000/svg" '
                  'width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f">' % (w, h, w, h),
                  '<rect width="100%%" height="100%%" fill="%s"/>' % PAPEL]
        for capa in ("fondo", "ejes", "muros", "huecos", "simbolos", "cotas",
                     "textos", "cajetin"):
            partes.append("<g id='%s'>" % capa)
            partes.extend(self.capas[capa])
            partes.append("</g>")
        partes.append("</svg>")
        return "\n".join(partes)

    def guardar(self, ruta):
        d = os.path.dirname(ruta)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        with open(ruta, "w", encoding="utf-8") as fh:
            fh.write(self.svg())
        return ruta


# ---------------------------------------------------------------- DXF ------
class DXF(object):
    """Escritor DXF R12 minimo: lineas, textos y polilineas en metros."""

    def __init__(self):
        self.ent = []

    def linea(self, x1, y1, x2, y2, capa="MUROS"):
        self.ent.append("0\nLINE\n8\n%s\n10\n%.4f\n20\n%.4f\n11\n%.4f\n21\n%.4f"
                        % (capa, x1, y1, x2, y2))

    def rect(self, x, y, w, h, capa="MUROS"):
        self.linea(x, y, x + w, y, capa)
        self.linea(x + w, y, x + w, y + h, capa)
        self.linea(x + w, y + h, x, y + h, capa)
        self.linea(x, y + h, x, y, capa)

    def texto(self, x, y, s, alto=0.6, capa="TEXTOS"):
        s = "".join(c for c in s if ord(c) < 128)
        self.ent.append("0\nTEXT\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.3f\n1\n%s"
                        % (capa, x, y, alto, s))

    def guardar(self, ruta):
        cab = ("0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n6\n0\nENDSEC\n"
               "0\nSECTION\n2\nENTITIES\n")
        pie = "\n0\nENDSEC\n0\nEOF\n"
        d = os.path.dirname(ruta)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        with open(ruta, "w", encoding="ascii", errors="ignore") as fh:
            fh.write(cab + "\n".join(self.ent) + pie)
        return ruta
