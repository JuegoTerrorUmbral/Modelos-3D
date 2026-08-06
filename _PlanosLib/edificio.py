# -*- coding: utf-8 -*-
"""Motor declarativo de plantas para los planos del campus.

Cada edificio declara SU programa (bandas y salas, con las medidas oficiales de
la documentacion) y este modulo resuelve el dibujo: muros, puertas hacia el
pasillo, ventanas en fachada, cotas, reticula y cajetin.

No hay plantas genericas: lo que se comparte es el trazado, no la distribucion.

Modelo
------
Nivel  -> lista de Franja, de sur a norte.
Franja -> banda horizontal de alto fijo (o None = el resto) con salas en fila.
Sala   -> nombre + ancho (o None = reparte el resto).
Pasillo-> franja de circulacion; las salas vecinas abren su puerta hacia ella.
"""

import math

from planos_lib import (Plano, DXF, JUGABLE, NO_JUGABLE, CIRCULACION, VERTICAL,
                        ANC_PRINCIPAL, ASC_ANCHO, ASC_FONDO, OJO,
                        ancho_nucleo, tramos)

ME_DEF = 0.30
MI_DEF = 0.15

LEYENDA = [(JUGABLE, "Espacio jugable"),
           (NO_JUGABLE, "Espacio no jugable"),
           (CIRCULACION, "Pasillo / circulacion"),
           (VERTICAL, "Circulacion vertical")]


class Sala(object):
    def __init__(self, nombre, ancho=None, jugable=True, uso="", nota=None,
                 size=None):
        self.nombre = nombre
        self.ancho = ancho
        self.jugable = jugable
        self.uso = uso
        self.nota = nota
        self.size = size


class Franja(object):
    def __init__(self, alto, salas, tipo="salas", nombre=""):
        self.alto = alto
        self.salas = salas
        self.tipo = tipo
        self.nombre = nombre


def Pasillo(ancho, nombre=None):
    return Franja(ancho, [], tipo="pasillo",
                  nombre=nombre or "PASILLO  %.2f m" % ancho)


class Nucleo(Sala):
    """Marca la posicion del nucleo de circulacion dentro de una franja.

    `ancho` es un MINIMO: si lo que el nucleo tiene que contener no cabe, se
    ensancha. Una escalera principal de dos tramos de 2.20 m (cajon de 4.60) y
    dos ascensores de 2.00 m en fila piden 9.80 m. Con los 8.00 m que se
    declaraban antes la escalera salia de 0.18 m de huella, que no es una
    escalera.

    `servicio` ya no dibuja nada: una escalera de servicio reglamentaria pide
    otros 3.20 m de ancho que ningun nucleo del campus tiene.
    """

    def __init__(self, ancho=0.0, escalera=True, ascensores=2,
                 servicio=False, nombre="NUCLEO"):
        ancho = max(ancho or 0.0, ancho_nucleo(ascensores if escalera else 0))
        Sala.__init__(self, nombre, ancho, uso="vertical")
        self.escalera = escalera
        self.ascensores = ascensores
        self.servicio = servicio


class Nivel(object):
    def __init__(self, clave, titulo, cota, franjas, w=None, h=None,
                 notas=(), acceso=None, emergencias=(), ventanas=True):
        self.clave = clave
        self.titulo = titulo
        self.cota = cota
        self.franjas = franjas
        self.w = w
        self.h = h
        self.notas = list(notas)
        self.acceso = acceso            # x del acceso principal, o None
        self.emergencias = emergencias
        self.ventanas = ventanas


class Edificio(object):
    def __init__(self, carpeta, nombre, W, H, h_piso=4.00, me=ME_DEF,
                 mi=MI_DEF, ejes_x=None, ejes_y=None, proyecto=None):
        self.carpeta = carpeta
        self.nombre = nombre
        self.W = W
        self.H = H
        self.h_piso = h_piso
        self.me = me
        self.mi = mi
        self.ejes_x = ejes_x or self._ejes(W)
        self.ejes_y = ejes_y or self._ejes(H)
        self.proyecto = proyecto or "PROYECTO MEMORIA  ·  Planos de diseno"
        self.niveles = []

    @staticmethod
    def _ejes(largo):
        """Reticula dentro del rango 5-8 m de la Guia seccion 4.

        De todos los repartos validos se elige el de paso mas redondo, para que
        la cadena de cotas se lea bien (5.00 antes que 7.14).
        """
        mejor = None
        for n in range(int(math.ceil(largo / 8.0)), int(largo / 5.0) + 2):
            if n < 1:
                continue
            paso = largo / float(n)
            if not (5.0 - 1e-9 <= paso <= 8.0 + 1e-9):
                continue
            resto = abs((paso * 100.0) % 25.0)
            fealdad = min(resto, 25.0 - resto)
            if mejor is None or fealdad < mejor[0] - 1e-9:
                mejor = (fealdad, n, paso)
        if mejor is None:
            n = max(1, int(round(largo / 6.5)))
            mejor = (0, n, largo / float(n))
        return [i * mejor[2] for i in range(mejor[1] + 1)]

    # ------------------------------------------------------------------
    def resolver(self, nivel):
        """Devuelve la geometria exacta de un nivel, en metros.

        Usa las MISMAS formulas que lamina(); es la fuente unica para el
        dibujo 2D y para el modelo 3D, de modo que no puedan divergir.
        """
        W, H, me, mi = self.W, self.H, self.me, self.mi
        w = nivel.w or W
        h = nivel.h or H
        ox, oy = (W - w) / 2.0, (H - h) / 2.0
        I0, I1 = ox + me, ox + w - me
        J0, J1 = oy + me, oy + h - me

        fijos = sum(f.alto for f in nivel.franjas if f.alto)
        libres = [f for f in nivel.franjas if not f.alto]
        resto = (J1 - J0) - fijos - mi * (len(nivel.franjas) - 1)
        alto_libre = resto / len(libres) if libres else 0.0

        bandas, y = [], J0
        for f in nivel.franjas:
            alto = f.alto if f.alto else alto_libre
            salas = []
            if f.tipo != "pasillo":
                anc = sum(s.ancho for s in f.salas if s.ancho)
                lib = [s for s in f.salas if not s.ancho]
                r = (I1 - I0) - anc - mi * (len(f.salas) - 1)
                ancho_libre = r / len(lib) if lib else 0.0
                x = I0
                for s in f.salas:
                    a = s.ancho if s.ancho else ancho_libre
                    salas.append({"nombre": s.nombre, "x": x, "ancho": a,
                                  "jugable": s.jugable, "uso": s.uso,
                                  "nucleo": isinstance(s, Nucleo)})
                    x += a + mi
            bandas.append({"tipo": f.tipo, "nombre": f.nombre, "y": y,
                           "alto": alto, "salas": salas})
            y += alto + mi

        # muros interiores
        muros_h, muros_v = [], []
        for b in bandas[:-1]:
            muros_h.append({"x0": I0, "x1": I1,
                            "y": b["y"] + b["alto"] + mi / 2.0})
        for b in bandas:
            if b["tipo"] == "pasillo":
                continue
            x = I0
            for s in b["salas"][:-1]:
                x += s["ancho"] + mi / 2.0
                muros_v.append({"y0": b["y"], "y1": b["y"] + b["alto"], "x": x})
                x += mi / 2.0

        # puertas hacia el pasillo, mismo criterio que _puertas()
        puertas = []
        for i, b in enumerate(bandas):
            if b["tipo"] == "pasillo":
                continue
            arriba = (i + 1 < len(bandas) and bandas[i + 1]["tipo"] == "pasillo")
            abajo = (i - 1 >= 0 and bandas[i - 1]["tipo"] == "pasillo")
            if not (arriba or abajo):
                continue
            y_muro = (b["y"] + b["alto"] + mi / 2.0) if arriba else (b["y"] - mi / 2.0)
            for s in b["salas"]:
                if s["nucleo"] or s["ancho"] < 1.8:
                    continue
                puertas.append({"x": s["x"] + s["ancho"] / 2.0 - 0.60,
                                "y": y_muro, "ancho": 1.20, "orient": "h",
                                "sala": s["nombre"]})

        # ventanas en fachada, mismo criterio que _ventanas()
        ventanas = []
        if nivel.ventanas:
            paso = 5.5
            n = max(2, int((w - 6.0) / paso))
            for i in range(n):
                x = ox + 3.0 + i * ((w - 6.0) / max(1, n - 1)) - 1.2
                ventanas.append({"x": x, "y": oy, "largo": 2.40, "orient": "h"})
                ventanas.append({"x": x, "y": oy + h, "largo": 2.40,
                                 "orient": "h"})
            n = max(2, int((h - 6.0) / paso))
            for i in range(n):
                yy = oy + 3.0 + i * ((h - 6.0) / max(1, n - 1)) - 1.2
                ventanas.append({"x": ox, "y": yy, "largo": 2.40,
                                 "orient": "v"})
                ventanas.append({"x": ox + w, "y": yy, "largo": 2.40,
                                 "orient": "v"})

        return {"ox": ox, "oy": oy, "w": w, "h": h,
                "I0": I0, "I1": I1, "J0": J0, "J1": J1,
                "bandas": bandas, "muros_h": muros_h, "muros_v": muros_v,
                "puertas": puertas, "ventanas": ventanas}

    # ------------------------------------------------------------------
    def lamina(self, nivel):
        W, H, me, mi = self.W, self.H, self.me, self.mi
        w = nivel.w or W
        h = nivel.h or H
        ox, oy = (W - w) / 2.0, (H - h) / 2.0

        p = Plano(nivel.titulo, self.nombre, W, H, margen_izq=10.0,
                  margen_inf=9.0, margen_der=26.0, margen_sup=7.0)

        if w == W and h == H:
            p.reticula(self.ejes_x, self.ejes_y, 0, W, 0, H)
        else:
            p.rect("ejes", 0, 0, W, H, fill="none", stroke="#cfcfcf", sw=0.8)
            p.texto("textos", W / 2.0, H + 1.2,
                    "huella de la planta baja (%.2f x %.2f)" % (W, H),
                    size=2.2, fill="#888")

        p.contorno(ox, oy, w, h, me)
        I0, I1 = ox + me, ox + w - me
        J0, J1 = oy + me, oy + h - me

        # ---- reparto vertical de las franjas ----
        fijos = sum(f.alto for f in nivel.franjas if f.alto)
        libres = [f for f in nivel.franjas if not f.alto]
        resto = (J1 - J0) - fijos - mi * (len(nivel.franjas) - 1)
        alto_libre = resto / len(libres) if libres else 0.0

        y = J0
        bandas = []
        for f in nivel.franjas:
            alto = f.alto if f.alto else alto_libre
            bandas.append((f, y, alto))
            y += alto + mi

        # ---- dibujo de cada franja ----
        pasillos = [(yy, aa) for f, yy, aa in bandas if f.tipo == "pasillo"]
        for idx, (f, yy, alto) in enumerate(bandas):
            if f.tipo == "pasillo":
                p.sala(I0, yy, I1 - I0, alto, "", uso="circulacion")
                p.texto("textos", I0 + (I1 - I0) * 0.28, yy + alto / 2.0 - 0.35,
                        f.nombre, size=2.6, weight="600")
                continue
            self._franja(p, f, I0, I1, yy, alto, pasillos, mi)

        # ---- muros entre franjas ----
        for f, yy, alto in bandas[:-1]:
            p.muro_h(I0, I1, yy + alto + mi / 2.0, mi)

        # ---- puertas hacia el pasillo ----
        self._puertas(p, bandas, I0, I1, mi)

        # ---- ventanas en fachada ----
        if nivel.ventanas:
            self._ventanas(p, ox, oy, w, h, me)

        # ---- salidas ----
        if nivel.acceso is not None:
            p.salida(nivel.acceso, J0 + 2.6, "ACCESO PRINCIPAL", dy=-1.7)
        for ex, ey, txt in nivel.emergencias:
            p.salida(ex, ey, txt, dy=1.3)

        # ---- cotas ----
        p.cadena_h(self.ejes_x, -3.4)
        p.cota_h(0, W, -6.2, texto="%.2f  (total)" % W, size=3.0)
        p.cadena_v(self.ejes_y, -3.4)
        p.cota_v(0, H, -6.5, texto="%.2f  (total)" % H, size=3.0)
        if w != W or h != H:
            p.cota_h(ox, ox + w, oy - 1.6, texto="%.2f" % w, size=2.6)
            p.cota_v(oy, oy + h, ox - 1.6, texto="%.2f" % h, size=2.6)
        # cotas parciales: alto de cada franja
        for f, yy, alto in bandas:
            p.cota_v(yy, yy + alto, I1 + 1.7, texto="%.2f" % alto, size=2.1)

        p.panel(self.proyecto, self.nombre, nivel.titulo,
                notas=["Nivel %+.2f" % nivel.cota,
                       "Muro exterior %.2f · interior %.2f" % (me, mi),
                       "Altura de piso %.2f m" % self.h_piso] + nivel.notas,
                leyenda_items=LEYENDA)
        return p

    # ------------------------------------------------------------------
    def _franja(self, p, f, I0, I1, yy, alto, pasillos, mi):
        anchos = [s.ancho for s in f.salas]
        fijos = sum(a for a in anchos if a)
        libres = [s for s in f.salas if not s.ancho]
        resto = (I1 - I0) - fijos - mi * (len(f.salas) - 1)
        ancho_libre = resto / len(libres) if libres else 0.0

        x = I0
        for s in f.salas:
            a = s.ancho if s.ancho else ancho_libre
            if isinstance(s, Nucleo):
                self._nucleo(p, s, x, yy, a, alto, mi)
            else:
                size = s.size or (3.0 if a > 9 else (2.5 if a > 6 else 2.1))
                p.sala(x, yy, a, alto, s.nombre, uso=s.uso,
                       jugable=s.jugable, size=size)
                if s.nota:
                    p.texto("textos", x + a / 2.0, yy + alto / 2.0 - 2.5,
                            s.nota, size=size * 0.7, fill="#7a6a4a")
            s._x, s._a = x, a
            x += a + mi
        # muros entre salas
        x = I0
        for s in f.salas[:-1]:
            x += s._a + mi / 2.0
            p.muro_v(yy, yy + alto, x, mi)
            x += mi / 2.0

    def _nucleo(self, p, n, x, y, a, alto, mi):
        """Escalera principal de dos tramos + banco de ascensores.

        El cajon de la escalera lo dimensiona la altura de piso, no al reves:
        0.30 de huella y 0.17 de contrahuella (Guia sec. 5) obligan a dos
        tramos con descanso, porque un tramo recto para 4.50 m necesita 7.80 m
        de desarrollo y ningun nucleo tiene ese fondo.

        Reparto: escalera al oeste contra el muro norte, ascensores en fila al
        este, y el vestibulo delante de los ascensores en forma de L, que es
        por donde se entra desde el pasillo sur.
        """
        p.sala(x, y, a, alto, "", uso="vertical")
        _, n1, n2, _, fondo, desc = tramos(self.h_piso, alto - 0.60)
        ew = 2 * ANC_PRINCIPAL + OJO
        ey = y + alto - 0.30 - fondo

        if n.escalera:
            p.escalera_doble(x + 0.30, ey, ew, fondo, ANC_PRINCIPAL, desc,
                             n1, n2, sube="n",
                             etiqueta="ESC. PRINCIPAL %.2f" % ANC_PRINCIPAL)
        cx = x + 0.30 + ew + 0.40
        for i in range(n.ascensores):
            p.ascensor(cx, y + alto - 0.30 - ASC_FONDO, ASC_ANCHO, ASC_FONDO,
                       "ASC %d" % (i + 1))
            cx += ASC_ANCHO + OJO
        p.texto("textos", x + a / 2.0, y + 0.9, n.nombre, size=2.1,
                weight="700", fill="#2b5f8f")

    def _puertas(self, p, bandas, I0, I1, mi):
        for i, (f, yy, alto) in enumerate(bandas):
            if f.tipo == "pasillo":
                continue
            # pasillo mas cercano: el de arriba o el de abajo
            arriba = (i + 1 < len(bandas) and bandas[i + 1][0].tipo == "pasillo")
            abajo = (i - 1 >= 0 and bandas[i - 1][0].tipo == "pasillo")
            if not (arriba or abajo):
                continue
            y_muro = (yy + alto + mi / 2.0) if arriba else (yy - mi / 2.0)
            giro = "ni" if arriba else "si"
            for s in f.salas:
                if isinstance(s, Nucleo):
                    continue
                if s._a < 1.8:
                    continue
                p.puerta(s._x + s._a / 2.0 - 0.6, y_muro, 1.20, "h", giro,
                         t=mi)

    def _ventanas(self, p, ox, oy, w, h, me):
        paso = 5.5
        n = max(2, int((w - 6.0) / paso))
        for i in range(n):
            x = ox + 3.0 + i * ((w - 6.0) / max(1, n - 1)) - 1.2
            p.ventana(x, oy, 2.40, "h", me)
            p.ventana(x, oy + h, 2.40, "h", me)
        n = max(2, int((h - 6.0) / paso))
        for i in range(n):
            y = oy + 3.0 + i * ((h - 6.0) / max(1, n - 1)) - 1.2
            p.ventana(ox, y, 2.40, "v", me)
            p.ventana(ox + w, y, 2.40, "v", me)

    # ------------------------------------------------------------------
    def seccion(self, niveles_z, alt_total, sotanos=(), extra=None):
        """Seccion vertical: niveles_z = [(etiqueta, z, nombre), ...]."""
        p = Plano("SECCION A-A", self.nombre, self.W, alt_total + 14.0,
                  margen_izq=17.0, margen_inf=13.0, margen_der=26.0,
                  margen_sup=6.0)
        base = 10.0
        Y = lambda z: base + z
        zmin = min([z for _, z, _ in niveles_z])
        p.rect("fondo", 0, Y(0.0), self.W, alt_total, fill="#f7f9fc")
        for ancho, z0, z1 in sotanos:
            p.rect("fondo", (self.W - ancho) / 2.0, Y(z0), ancho, z1 - z0,
                   fill="#eceef0")
            p.rect("muros", (self.W - ancho) / 2.0, Y(z0) - 0.15, ancho, 0.30,
                   fill="#1b1b1b")
            p.muro_v(Y(z0), Y(z1), (self.W - ancho) / 2.0, self.me, ext=True)
            p.muro_v(Y(z0), Y(z1), (self.W + ancho) / 2.0, self.me, ext=True)
        for etq, z, nom in niveles_z:
            p.linea("simbolos", -1.5, Y(z), self.W + 1.5, Y(z), stroke="#555",
                    sw=1.0)
            p.texto("textos", -2.2, Y(z) + 0.35, etq, size=2.5, anchor="end",
                    weight="600")
            p.texto("textos", self.W + 2.5, Y(z) + 1.6, nom, size=2.2,
                    anchor="start", fill="#555")
            if z >= 0:
                p.rect("muros", 0.0, Y(z) - 0.15, self.W, 0.30, fill="#1b1b1b")
        p.muro_v(Y(zmin), Y(alt_total), 0.0, self.me, ext=True)
        p.muro_v(Y(zmin), Y(alt_total), self.W, self.me, ext=True)
        for etq, z, nom in niveles_z[:-1]:
            sig = [zz for _, zz, _ in niveles_z if zz > z]
            if sig:
                p.cota_v(Y(z), Y(min(sig)), -6.5, texto="%.2f" % (min(sig) - z),
                         size=2.4)
        p.cota_v(Y(0.0), Y(alt_total), -9.5,
                 texto="%.2f  (sobre rasante)" % alt_total, size=2.7)
        p.cota_h(0, self.W, Y(zmin) - 2.5, texto="%.2f" % self.W, size=3.0)
        if extra:
            extra(p, Y)
        p.texto("textos", self.W / 2.0, Y(alt_total + 2.5),
                "SECCION A-A", size=3.6, weight="700")
        p.panel(self.proyecto, self.nombre, "SECCION A-A",
                notas=["Altura de piso %.2f m" % self.h_piso,
                       "Sobre rasante %.2f m" % alt_total],
                leyenda_items=LEYENDA)
        return p

    def elevacion(self, titulo, largo, n_pisos, alt_total, acceso=True,
                  notas=()):
        p = Plano(titulo, self.nombre, largo, alt_total + 8.0,
                  margen_izq=11.0, margen_inf=11.0, margen_der=26.0,
                  margen_sup=6.0)
        base = 4.0
        Y = lambda z: base + z
        p.rect("fondo", 0, Y(0), largo, alt_total, fill="#f2f5f9")
        p.rect("muros", 0, Y(alt_total), largo, 0.45, fill="#1b1b1b")
        p.linea("simbolos", -2.0, Y(0), largo + 2.0, Y(0), stroke="#333", sw=1.6)
        p.rect("fondo", -2.0, Y(-1.2), largo + 4.0, 1.2, fill="#e4e0d8")
        p.texto("textos", largo / 2.0, Y(-0.9), "terreno", size=2.2, fill="#666")
        hv = alt_total / float(n_pisos)
        nv = max(2, int((largo - 6.0) / 5.5))
        for i in range(n_pisos):
            z = i * hv
            p.linea("simbolos", 0, Y(z), largo, Y(z), stroke="#999", sw=0.7,
                    extra='stroke-dasharray="6,4"')
            p.texto("textos", -1.2, Y(z) + 0.3, "+%.2f" % z, size=2.2,
                    anchor="end", fill="#555")
            for k in range(nv):
                x = 3.0 + k * ((largo - 6.0) / max(1, nv - 1)) - 1.2
                p.rect("simbolos", x, Y(z) + 1.10, 2.40, 1.80, fill="#cfe0f0",
                       stroke="#333", sw=0.8)
            p.cota_v(Y(z), Y(z + hv), -2.2, texto="%.2f" % hv, size=2.1)
        p.texto("textos", -1.2, Y(alt_total) + 0.3, "+%.2f" % alt_total,
                size=2.2, anchor="end", fill="#555")
        if acceso:
            cx = largo / 2.0
            p.rect("simbolos", cx - 1.10, Y(0), 2.20, 2.80, fill="#fff",
                   stroke="#1b1b1b", sw=1.4)
            p.texto("textos", cx, Y(1.2), "ACCESO", size=2.3, weight="600")
        p.cota_v(Y(0), Y(alt_total), -4.4, texto="%.2f" % alt_total, size=2.8)
        p.cota_h(0, largo, Y(-3.2), texto="%.2f" % largo, size=3.0)
        p.texto("textos", largo / 2.0, Y(alt_total + 2.2), titulo, size=3.6,
                weight="700")
        p.panel(self.proyecto, self.nombre, titulo,
                notas=["Altura sobre rasante %.2f m" % alt_total,
                       "%d pisos de %.2f m" % (n_pisos, hv),
                       "Ventana 2.40 x 1.80 · antepecho 1.10"] + list(notas),
                leyenda_items=())
        return p

    def techo(self, notas=()):
        p = Plano("PLANO DE TECHO", self.nombre, self.W, self.H,
                  margen_izq=10.0, margen_inf=9.0, margen_der=26.0,
                  margen_sup=7.0)
        p.reticula(self.ejes_x, self.ejes_y, 0, self.W, 0, self.H)
        p.contorno(0, 0, self.W, self.H, self.me)
        p.sala(self.me, self.me, self.W - 2 * self.me, self.H - 2 * self.me,
               "", uso="circulacion")
        p.texto("textos", self.W / 2.0, self.H * 0.72,
                "CUBIERTA TRANSITABLE SOLO PARA MANTENIMIENTO", size=2.8,
                weight="700", fill="#8a6d3b")
        p.texto("textos", self.W / 2.0, self.H * 0.72 - 1.8,
                "espacio no jugable", size=2.4, fill="#8a6d3b")
        for x in self.ejes_x[1:-1]:
            p.linea("simbolos", x, self.me, x, self.H - self.me,
                    stroke="#cccccc", sw=0.5)
        for y in self.ejes_y[1:-1]:
            p.linea("simbolos", self.me, y, self.W - self.me, y,
                    stroke="#cccccc", sw=0.5)
        for fx in (0.12, 0.5, 0.88):
            for fy in (0.14, 0.86):
                x, y = self.W * fx, self.H * fy
                p.add("simbolos", '<circle cx="%.2f" cy="%.2f" r="12" '
                                  'fill="#cfe0f0" stroke="#333" '
                                  'stroke-width="0.8"/>' % (p.px(x), p.py(y)))
                p.texto("textos", x, y - 1.5, "sumidero", size=1.9, fill="#555")
        p.texto("textos", self.W * 0.25, self.H * 0.45, "pendiente 2 % ->",
                size=2.3, fill="#666")
        p.texto("textos", self.W * 0.75, self.H * 0.45, "<- pendiente 2 %",
                size=2.3, fill="#666")
        p.cadena_h(self.ejes_x, -3.4)
        p.cota_h(0, self.W, -6.2, texto="%.2f  (total)" % self.W, size=3.0)
        p.cadena_v(self.ejes_y, -3.4)
        p.cota_v(0, self.H, -6.5, texto="%.2f  (total)" % self.H, size=3.0)
        p.panel(self.proyecto, self.nombre, "PLANO DE TECHO",
                notas=["Cubierta plana, pendiente 2 %",
                       "Casa de maquinas sobre el nucleo"] + list(notas),
                leyenda_items=LEYENDA)
        return p

    def dxf_planta(self, nivel, ruta):
        d = DXF()
        d.rect(0, 0, self.W, self.H, "MURO_EXT")
        d.rect(self.me, self.me, self.W - 2 * self.me, self.H - 2 * self.me,
               "MURO_EXT")
        for x in self.ejes_x:
            d.linea(x, -2, x, self.H + 2, "EJES")
        for y in self.ejes_y:
            d.linea(-2, y, self.W + 2, y, "EJES")
        I0, I1 = self.me, self.W - self.me
        J0, J1 = self.me, self.H - self.me
        fijos = sum(f.alto for f in nivel.franjas if f.alto)
        libres = [f for f in nivel.franjas if not f.alto]
        resto = (J1 - J0) - fijos - self.mi * (len(nivel.franjas) - 1)
        al = resto / len(libres) if libres else 0.0
        y = J0
        for f in nivel.franjas:
            alto = f.alto if f.alto else al
            if f.tipo == "pasillo":
                d.rect(I0, y, I1 - I0, alto, "CIRCULACION")
                d.texto(I0 + 0.5, y + alto / 2.0, f.nombre, 0.6, "TEXTOS")
            else:
                anchos = sum(s.ancho for s in f.salas if s.ancho)
                lib = [s for s in f.salas if not s.ancho]
                r = (I1 - I0) - anchos - self.mi * (len(f.salas) - 1)
                aw = r / len(lib) if lib else 0.0
                x = I0
                for s in f.salas:
                    a = s.ancho if s.ancho else aw
                    d.rect(x, y, a, alto, "MUROS")
                    d.texto(x + 0.3, y + alto - 1.0, s.nombre, 0.6, "TEXTOS")
                    d.texto(x + 0.3, y + alto - 2.0,
                            "%.2f x %.2f" % (a, alto), 0.45, "COTAS")
                    x += a + self.mi
            y += alto + self.mi
        d.texto(0, self.H + 3.0, "%s - metros" % self.nombre, 1.0, "TEXTOS")
        return d.guardar(ruta)


# ---------------------------------------------------------------------------
def generar_todo(ed, carpeta, con_techo=True, notas_seccion=(),
                 elev_sur=True, elev_este=True):
    """Genera todas las laminas del edificio y devuelve las rutas."""
    import os

    creados = []
    for niv in ed.niveles:
        ruta = os.path.join(carpeta, "%s_%s.svg"
                            % (niv.clave, niv.titulo.split("·")[0].strip()
                               .replace(" ", "")))
        ed.lamina(niv).guardar(ruta)
        creados.append(ruta)

    sobre = [n for n in ed.niveles if n.cota >= 0]
    bajo = [n for n in ed.niveles if n.cota < 0]
    alt = len(sobre) * ed.h_piso

    if con_techo:
        ruta = os.path.join(carpeta, "NT_Techo.svg")
        ed.techo().guardar(ruta)
        creados.append(ruta)

    niveles_z = [(("%+.2f" % n.cota), n.cota, n.titulo.split("·")[0].strip())
                 for n in sorted(ed.niveles, key=lambda n: n.cota)]
    niveles_z.append(("%+.2f" % alt, alt, "CUBIERTA"))
    sotanos = []
    for n in sorted(bajo, key=lambda n: n.cota):
        ancho = n.w or ed.W
        sotanos.append((ancho, n.cota, n.cota + abs(ed.h_piso)))
    ruta = os.path.join(carpeta, "SEC_A-A.svg")
    ed.seccion(niveles_z, alt, sotanos=sotanos).guardar(ruta)
    creados.append(ruta)

    if elev_sur:
        ruta = os.path.join(carpeta, "ELE_Sur_Principal.svg")
        ed.elevacion("ELEVACION SUR (PRINCIPAL)", ed.W, len(sobre), alt
                     ).guardar(ruta)
        creados.append(ruta)
    if elev_este:
        ruta = os.path.join(carpeta, "ELE_Este_Lateral.svg")
        ed.elevacion("ELEVACION ESTE (LATERAL)", ed.H, len(sobre), alt,
                     acceso=False).guardar(ruta)
        creados.append(ruta)

    base = [n for n in ed.niveles if abs(n.cota) < 1e-6]
    if base:
        creados.append(ed.dxf_planta(base[0],
                                     os.path.join(carpeta, "N0_PlantaBaja.dxf")))
    for c in creados:
        print("   %s" % os.path.basename(c))
    return creados
