# -*- coding: utf-8 -*-
"""Levanta en Blender el modelo de un edificio a partir de SUS planos.

No se transcribe nada. Cada lamina de planta se vuelve a "dibujar" en memoria
y el modelo se construye leyendo el registro metrico que deja `Plano.reg`: las
mismas llamadas a muro_h/muro_v/puerta/ventana/escalera que produjeron el SVG.
Si el plano dice que el muro va de x=24.00 a x=32.00 en y=18.80, la caja va de
x=24.00 a x=32.00 en y=18.80. El .blend no puede desviarse del plano.

Convenciones
------------
Metros, Z arriba, 1 unidad = 1 m = 100 uu de Unreal (Guia sec. 1).
Ejes del plano: +X al este, +Y al norte, origen en la esquina suroeste al
nivel de la planta baja -> es el pivote del edificio (Guia sec. 20,
"Edificio: esquina de referencia al nivel del suelo").
Rotacion 0,0,0 y escala 1,1,1 por construccion: la malla se crea con
coordenadas absolutas, no hay transformada que aplicar (Guia sec. 19).

Criterios de altura (Guia sec. 3, 4 y 5)
---------------------------------------
    losa                0.30      puerta simple    1.20 x 2.40
    muro exterior       0.30      puerta doble     2.20 x 2.80
    muro interior       0.15      emergencia       1.10 x 2.40
    huella  0.30                  ventana          2.40 x 1.80
    baranda / pretil    1.10      antepecho        1.10

El muro exterior se aloja DENTRO de la envolvente acotada: el plano mide el
total entre las lineas de contorno (55.00) y sitúa la cara interior en
I0 = 0.30, luego el muro ocupa [0.00, 0.30]. Asi la dimension exterior del
modelo es exactamente la de la Guia sec. 17.
"""

import math
import os
import sys

import bpy

LOSA = 0.30
PUERTA_ALTO = 2.40
PUERTA_DOBLE_ALTO = 2.80
VENTANA_ALTO = 1.80
VENTANA_ANTEPECHO = 1.10
PRETIL = 1.10
HUELLA = 0.30
VIDRIO = 0.03

MAT_HORMIGON, MAT_MURO, MAT_VIDRIO = 0, 1, 2
MATERIALES = [("M_Concrete_Campus", (0.62, 0.61, 0.59, 1.0), 0.85),
              ("M_Wall_Campus", (0.78, 0.76, 0.71, 1.0), 0.80),
              ("M_Glass_Campus", (0.55, 0.68, 0.75, 0.25), 0.10)]


# ---------------------------------------------------------------- geometria
def rect_menos(rect, huecos):
    """Descompone `rect` en cajas evitando los `huecos`. Barrido por bandas
    en X y, dentro de cada banda, por intervalos en Y."""
    x0, y0, x1, y1 = rect
    hs = []
    for (a, b, c, d) in huecos:
        a, b = max(a, x0), max(b, y0)
        c, d = min(c, x1), min(d, y1)
        if c - a > 1e-6 and d - b > 1e-6:
            hs.append((a, b, c, d))
    if not hs:
        return [rect]

    cortes = sorted(set([x0, x1] + [h[0] for h in hs] + [h[2] for h in hs]))
    piezas = []
    for xa, xb in zip(cortes[:-1], cortes[1:]):
        if xb - xa <= 1e-6:
            continue
        # huecos que cubren toda esta banda en X
        bandas = sorted((h[1], h[3]) for h in hs if h[0] <= xa + 1e-6
                        and h[2] >= xb - 1e-6)
        cursor = y0
        for (ya, yb) in bandas:
            if ya > cursor + 1e-6:
                piezas.append((xa, cursor, xb, ya))
            cursor = max(cursor, yb)
        if y1 > cursor + 1e-6:
            piezas.append((xa, cursor, xb, y1))
    # une piezas contiguas en X con el mismo intervalo en Y
    piezas.sort(key=lambda p: (p[1], p[3], p[0]))
    unidas = []
    for p in piezas:
        if (unidas and abs(unidas[-1][1] - p[1]) < 1e-6
                and abs(unidas[-1][3] - p[3]) < 1e-6
                and abs(unidas[-1][2] - p[0]) < 1e-6):
            u = unidas[-1]
            unidas[-1] = (u[0], u[1], p[2], u[3])
        else:
            unidas.append(p)
    return unidas


def coincide(a, b, tol=0.60):
    """Dos huellas dibujadas en laminas distintas son la misma pieza."""
    return (abs(a["x"] - b["x"]) < tol and abs(a["y"] - b["y"]) < tol
            and abs(a["w"] - b["w"]) < tol and abs(a["h"] - b["h"]) < tol)


def asignar(ab, muros):
    """Indices de los muros que perfora una abertura.

    Perfora TODOS los muros empatados a la distancia minima, no solo uno: los
    planos superponen a proposito tramos de muro (el pasillo dibuja el muro
    corrido y el nucleo repite el suyo encima), y perforar solo uno dejaria la
    puerta tapada por el otro.
    """
    cands = []
    largo = ab["u1"] - ab["u0"]
    for i, m in enumerate(muros):
        if m["orient"] != ab["orient"]:
            continue
        d = abs(ab["c"] - m["c"])
        if d > 0.60:
            continue
        solape = min(ab["u1"], m["b"]) - max(ab["u0"], m["a"])
        if solape < 0.5 * largo:
            continue
        cands.append((d, i))
    if not cands:
        return []
    dmin = min(d for d, _ in cands)
    return [i for d, i in cands if d <= dmin + 0.05]


def cortar(m, aberturas, z0, alto, cajas, mat):
    """Emite el muro `m` partido alrededor de sus aberturas."""
    a, b = m["a"], m["b"]
    e0, e1 = m["e0"], m["e1"]          # extension en el eje transversal

    def tramo(u0, u1, za, zb):
        if u1 - u0 <= 1e-6 or zb - za <= 1e-6:
            return
        if m["orient"] == "h":
            cajas.append((u0, e0, z0 + za, u1, e1, z0 + zb, mat))
        else:
            cajas.append((e0, u0, z0 + za, e1, u1, z0 + zb, mat))

    cursor = a
    for (u0, u1, zb, zt) in sorted(aberturas, key=lambda k: k[0]):
        u0, u1 = max(u0, a), min(u1, b)
        if u1 - u0 <= 1e-6:
            continue
        if u0 > cursor + 1e-6:
            tramo(cursor, u0, 0.0, alto)
        if zb > 1e-6:
            tramo(u0, u1, 0.0, zb)
        if alto - zt > 1e-6:
            tramo(u0, u1, zt, alto)
        cursor = max(cursor, u1)
    if b > cursor + 1e-6:
        tramo(cursor, b, 0.0, alto)


def escalones(e, z0, alto, cajas, mat):
    """Resuelve la escalera dentro del cajon que dibuja el plano.

    El plano fija DONDE esta la escalera y cuanto mide de ancho; no fija el
    numero de contrahuellas. Manda la Guia sec. 5: contrahuella 0.17 y huella
    0.30. Con eso sale el numero de peldanos, y de ahi la longitud del tramo:

      - si el tramo recto cabe en el cajon, va recto;
      - si no cabe, se pliega en dos tramos con descanso al fondo, que es lo
        que un cajon de 2.20 x 6.90 para 4.50 m de altura significa en un
        plano de arquitectura.

    Devuelve (n, huella, contrahuella, ancho de tramo, avisos).
    """
    x, y, w, h = e["x"], e["y"], e["w"], e["h"]
    n = max(2, int(round(alto / 0.17)))
    contra = alto / float(n)
    base = z0
    avisos = []

    def bloque(u0, u1, v0, v1, za, zb):
        """u = eje transversal (x), v = eje del recorrido (y)."""
        if e["hacia"] > 0:
            cajas.append((x + u0, y + v0, za, x + u1, y + v1, zb, mat))
        else:
            cajas.append((x + u0, y + h - v1, za, x + u1, y + h - v0, zb, mat))

    if n * HUELLA <= h + 1e-6:                       # ---- tramo recto ----
        for i in range(n):
            bloque(0.0, w, i * HUELLA, (i + 1) * HUELLA,
                   base, base + (i + 1) * contra)
        return n, HUELLA, contra, w, avisos

    # ---- dos tramos con descanso ----
    n1 = n // 2
    n2 = n - n1
    fw = (w - 0.10) / 2.0
    huella = HUELLA
    desc = h - n1 * huella
    if desc < 1.10:
        desc = max(1.10, fw)
        huella = (h - desc) / float(n1)
    if huella < 0.28:
        avisos.append("huella comprimida a %.3f m (la Guia pide 0.28-0.32): "
                      "el cajon de %.2f x %.2f m es corto para %.2f m de "
                      "altura" % (huella, w, h, alto))
    if fw < 1.00:
        avisos.append("tramos de %.2f m de ancho (la Guia pide 1.50 en "
                      "escalera secundaria): el cajon mide %.2f m"
                      % (fw, w))

    z = base
    for i in range(n1):                              # sube
        bloque(0.0, fw, i * huella, (i + 1) * huella, base, z + contra)
        z += contra
    v0 = n1 * huella
    bloque(0.0, w, v0, v0 + desc, z - LOSA, z)       # descanso
    for i in range(n2):                              # vuelve
        v = v0 + desc - (i + 1) * huella
        bloque(w - fw, w, max(0.0, v), v + huella, base, z + contra)
        z += contra
    return n, huella, contra, fw, avisos


def casa_maquinas(s, z0, cajas, alto=2.60, t=0.20):
    """Caseta de cubierta: cuatro muros con puerta al sur y su losa.

    No puede ser un bloque macizo: la escalera de acceso a cubierta desemboca
    justo debajo.
    """
    x, y, w, h = s["x"], s["y"], s["w"], s["h"]
    pw, ph = 1.20, 2.40
    cajas.append((x, y + h - t, z0, x + w, y + h, z0 + alto, MAT_MURO))
    cajas.append((x, y, z0, x + t, y + h, z0 + alto, MAT_MURO))
    cajas.append((x + w - t, y, z0, x + w, y + h, z0 + alto, MAT_MURO))
    cx = x + (w - pw) / 2.0
    cajas.append((x, y, z0, cx, y + t, z0 + alto, MAT_MURO))
    cajas.append((cx + pw, y, z0, x + w, y + t, z0 + alto, MAT_MURO))
    cajas.append((cx, y, z0 + ph, cx + pw, y + t, z0 + alto, MAT_MURO))
    cajas.append((x, y, z0 + alto, x + w, y + h, z0 + alto + LOSA,
                  MAT_HORMIGON))


def hueco_ascensor(a, z0, alto, cajas, mat):
    """Foso: cuatro paramentos de 0.15 con la puerta hacia el sur."""
    x, y, w, h = a["x"], a["y"], a["w"], a["h"]
    t, pw, ph = 0.15, 1.10, 2.20
    cajas.append((x, y + h - t, z0, x + w, y + h, z0 + alto, mat))
    cajas.append((x, y, z0, x + t, y + h, z0 + alto, mat))
    cajas.append((x + w - t, y, z0, x + w, y + h, z0 + alto, mat))
    cx = x + (w - pw) / 2.0
    cajas.append((x, y, z0, cx, y + t, z0 + alto, mat))
    cajas.append((cx + pw, y, z0, x + w, y + t, z0 + alto, mat))
    cajas.append((cx, y, z0 + ph, cx + pw, y + t, z0 + alto, mat))


# ------------------------------------------------------------------- nivel
def leer(reg):
    """Normaliza el registro de una lamina."""
    muros, puertas, ventanas, escaleras = [], [], [], []
    ascensores, salas, compuertas = [], [], []
    for r in reg:
        t = r["tipo"]
        if t == "muro":
            muros.append(dict(orient=r["orient"], a=r["a"], b=r["b"],
                              c=r["c"], t=r["t"], ext=r["ext"]))
        elif t in ("puerta", "ventana"):
            largo = r["ancho"] if t == "puerta" else r["largo"]
            if r["orient"] == "h":
                u0, c = r["x"], r["y"]
            else:
                u0, c = r["y"], r["x"]
            if t == "puerta":
                zt = PUERTA_DOBLE_ALTO if r["doble"] else PUERTA_ALTO
                zb = 0.0
            else:
                zb, zt = VENTANA_ANTEPECHO, VENTANA_ANTEPECHO + VENTANA_ALTO
            d = dict(orient=r["orient"], u0=u0, u1=u0 + largo, c=c,
                     zb=zb, zt=zt, clase=t)
            (puertas if t == "puerta" else ventanas).append(d)
        elif t == "escalera":
            escaleras.append(dict(x=r["x"], y=r["y"], w=r["w"], h=r["h"],
                                  hacia=1 if r["sube"] == "n" else -1,
                                  etiqueta=r["etiqueta"]))
        elif t == "ascensor":
            ascensores.append(dict(x=r["x"], y=r["y"], w=r["w"], h=r["h"]))
        elif t == "sala":
            salas.append(r)
        elif t == "compuerta" and r.get("propia", True):
            compuertas.append(r)
    return muros, puertas, ventanas, escaleras, ascensores, salas, compuertas


def envolvente(muros):
    """Rectangulo acotado del nivel, medido entre lineas de contorno."""
    ext = [m for m in muros if m["ext"]]
    if not ext:
        ext = muros
    xs = [m["c"] for m in ext if m["orient"] == "v"]
    ys = [m["c"] for m in ext if m["orient"] == "h"]
    if not xs or not ys:
        xs = [m["a"] for m in ext] + [m["b"] for m in ext]
        ys = xs
    return min(xs), min(ys), max(xs), max(ys)


def situar(muros, env):
    """Da a cada muro su extension transversal.

    El muro interior queda centrado en su linea; el exterior se mete hacia
    dentro para que la envolvente mida lo que dice la cota."""
    cx = (env[0] + env[2]) / 2.0
    cy = (env[1] + env[3]) / 2.0
    for m in muros:
        centro = cx if m["orient"] == "v" else cy
        if m["ext"]:
            m["e0"] = m["c"] if m["c"] < centro else m["c"] - m["t"]
            m["e1"] = m["e0"] + m["t"]
        else:
            m["e0"] = m["c"] - m["t"] / 2.0
            m["e1"] = m["c"] + m["t"] / 2.0
    return muros


def construir_nivel(niv, previo, cajas, notas):
    """Anade al modelo un nivel completo. Devuelve sus datos de control."""
    z0, alto = niv["z"], niv["alto"]
    muros, puertas, ventanas, escs, ascs, salas, comps = leer(niv["reg"])
    env = envolvente(muros)
    situar(muros, env)
    h_muro = max(0.0, alto - LOSA)

    # ---- losa, perforada por lo que la atraviesa ----
    # La losa de un nivel es a la vez su suelo y el techo del de abajo, asi que
    # la perfora: la escalera que SUBE desde el nivel inferior, la que BAJA
    # desde este, el foso de ascensor que continua hacia abajo y la compuerta.
    baja = [e for e in escs if niv["sentido"](e["etiqueta"]) < 0]
    ascs_abajo = [a for a in ascs
                  if any(coincide(a, b) for b in (previo or {}).get("ascensores", []))]
    huecos = []
    for e in (previo or {}).get("escaleras_suben", []) + baja:
        huecos.append((e["x"], e["y"], e["x"] + e["w"], e["y"] + e["h"]))
    for a in ascs_abajo:
        huecos.append((a["x"] + 0.15, a["y"] + 0.15,
                       a["x"] + a["w"] - 0.15, a["y"] + a["h"] - 0.15))
    for c in comps:
        huecos.append((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]))
    for (x0, y0, x1, y1) in rect_menos(env, huecos):
        cajas.append((x0, y0, z0 - LOSA, x1, y1, z0, MAT_HORMIGON))

    # la escalera que baja la modela el nivel inferior como escalera que sube:
    # aqui solo se deja el hueco, para no duplicar los peldanos
    for e in baja:
        if not any(coincide(e, b) for b in (previo or {}).get("escaleras", [])):
            notas.append("AVISO: '%s' baja desde este nivel pero el nivel de "
                         "abajo no dibuja esa escalera; queda solo el hueco"
                         % e["etiqueta"])

    if niv["techo"]:
        # cubierta: pretil perimetral y casa de maquinas si el plano la dibuja
        x0, y0, x1, y1 = env
        for (a, b, c, d) in ((x0, y0, x1, y0 + LOSA), (x0, y1 - LOSA, x1, y1),
                             (x0, y0, x0 + LOSA, y1), (x1 - LOSA, y0, x1, y1)):
            cajas.append((a, b, z0, c, d, z0 + PRETIL, MAT_HORMIGON))
        casa = [s for s in salas if "MAQUINA" in s["nombre"].upper()]
        if not casa:
            # el plano de techo la anota ("Casa de maquinas sobre el nucleo")
            # pero no la dibuja: se deduce del nucleo del ultimo piso, que es
            # lo que tiene que cubrir.
            nucleo = (previo or {}).get("escaleras_suben", []) \
                + (previo or {}).get("ascensores", [])
            if nucleo:
                m = 0.60
                x0 = min(p["x"] for p in nucleo) - m
                y0 = min(p["y"] for p in nucleo) - m
                x1 = max(p["x"] + p["w"] for p in nucleo) + m
                y1 = max(p["y"] + p["h"] for p in nucleo) + m
                casa = [{"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}]
        for s in casa:
            casa_maquinas(s, z0, cajas)
            notas.append("casa de maquinas %.2f x %.2f sobre el nucleo"
                         % (s["w"], s["h"]))
        return {"escaleras_suben": [], "escaleras": [], "ascensores": [],
                "env": env, "salas": salas}

    # ---- muros con sus huecos ----
    aberturas = [[] for _ in muros]
    sueltas = 0
    for ab in puertas + ventanas:
        idx = asignar(ab, muros)
        if not idx:
            sueltas += 1
            continue
        for i in idx:
            aberturas[i].append((ab["u0"], ab["u1"], ab["zb"], ab["zt"]))
    for m, ab in zip(muros, aberturas):
        cortar(m, ab, z0, h_muro, cajas,
               MAT_HORMIGON if m["ext"] else MAT_MURO)
    if sueltas:
        notas.append("%d hueco(s) del plano sin muro que perforar" % sueltas)

    # ---- vidrio en cada ventana ----
    for v in ventanas:
        idx = asignar(v, muros)
        if not idx:
            continue
        m = muros[idx[0]]
        c = (m["e0"] + m["e1"]) / 2.0
        if v["orient"] == "h":
            cajas.append((v["u0"], c - VIDRIO / 2.0, z0 + v["zb"],
                          v["u1"], c + VIDRIO / 2.0, z0 + v["zt"], MAT_VIDRIO))
        else:
            cajas.append((c - VIDRIO / 2.0, v["u0"], z0 + v["zb"],
                          c + VIDRIO / 2.0, v["u1"], z0 + v["zt"], MAT_VIDRIO))

    # ---- circulacion vertical ----
    suben = [e for e in escs if niv["sentido"](e["etiqueta"]) > 0]
    for e in suben:
        n, hu, co, fw, avisos = escalones(e, z0, alto, cajas, MAT_HORMIGON)
        notas.append("%s: %d contrahuellas de %.3f, huella %.3f, tramo de "
                     "%.2f m de ancho" % (e["etiqueta"], n, co, hu, fw))
        notas.extend("AVISO %s: %s" % (e["etiqueta"], a) for a in avisos)
    for a in ascs:
        hueco_ascensor(a, z0, alto, cajas, MAT_MURO)

    return {"escaleras_suben": suben, "escaleras": escs, "ascensores": ascs,
            "env": env, "salas": salas, "puertas": puertas}


# ------------------------------------------------------------------- malla
CARAS = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
EJE_CARA = (2, 2, 1, 0, 1, 0)      # eje dominante de cada cara


def malla(nombre, cajas):
    verts, faces, mats, ejes = [], [], [], []
    for (x0, y0, z0, x1, y1, z1, mi) in cajas:
        if x1 - x0 < 1e-6 or y1 - y0 < 1e-6 or z1 - z0 < 1e-6:
            continue
        b = len(verts)
        verts.extend([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                      (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        for k, c in enumerate(CARAS):
            faces.append(tuple(b + i for i in c))
            mats.append(mi)
            ejes.append(EJE_CARA[k])

    me = bpy.data.meshes.new(nombre)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()

    # UV por proyeccion de caja, 1 m = 1 unidad de UV: densidad de texel
    # constante en todo el campus y sin islas superpuestas por deformacion.
    uv = me.uv_layers.new(name="UVMap")
    for poli, mi, eje in zip(me.polygons, mats, ejes):
        poli.material_index = mi
        for li in poli.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if eje == 2:
                u, w = v.x, v.y
            elif eje == 1:
                u, w = v.x, v.z
            else:
                u, w = v.y, v.z
            uv.data[li].uv = (u, w)
    return me


def material(nombre, color, rug):
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(name=nombre)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = color
        b.inputs["Roughness"].default_value = rug
        if color[3] < 1.0 and "Alpha" in b.inputs:
            b.inputs["Alpha"].default_value = color[3]
            m.blend_method = 'BLEND'
    return m


# -------------------------------------------------------------- construccion
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    u = bpy.context.scene.unit_settings
    u.system = 'METRIC'
    u.scale_length = 1.0
    u.length_unit = 'METERS'


def construir(niveles, prefijo, carpeta, nombre_blend, cabecera,
              extra=None, exportar_fbx=True):
    """niveles: lista ordenada de dicts {clave, titulo, z, alto, reg, techo,
    sentido}. Devuelve el informe del edificio."""
    limpiar()
    mats = [material(*m) for m in MATERIALES]
    informe = []
    previo = None
    for niv in niveles:
        cajas, notas = [], []
        datos = construir_nivel(niv, previo, cajas, notas)
        previo = datos
        if extra is not None and niv["techo"]:
            notas.append(extra(cajas))
        nombre = "%s_%s_A" % (prefijo, niv["clave"])
        me = malla(nombre + "_Mesh", cajas)
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nombre, me)
        bpy.context.scene.collection.objects.link(ob)
        env = datos["env"]
        informe.append({"clave": niv["clave"], "titulo": niv["titulo"],
                        "z": niv["z"], "alto": niv["alto"],
                        "w": env[2] - env[0], "h": env[3] - env[1],
                        "cajas": len(cajas), "caras": len(me.polygons),
                        "salas": datos["salas"],
                        "puertas": datos.get("puertas", []),
                        "geom": cajas, "notas": notas})

    ruta = os.path.join(carpeta, nombre_blend + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=ruta)

    if exportar_fbx:
        for r in informe:
            ob = bpy.data.objects.get("%s_%s_A" % (prefijo, r["clave"]))
            if ob is None:
                continue
            for o in bpy.data.objects:
                o.select_set(o is ob)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.export_scene.fbx(
                filepath=os.path.join(carpeta, ob.name + ".fbx"),
                use_selection=True, object_types={'MESH'},
                apply_unit_scale=True, global_scale=1.0,
                bake_anim=False, use_mesh_modifiers=False,
                path_mode='STRIP', axis_forward='-Z', axis_up='Y')

    print("=" * 74)
    print(cabecera)
    for r in informe:
        print("  %-4s %-30s z=%+7.2f  %6.2f x %6.2f  %5d cajas  %6d caras"
              % (r["clave"], r["titulo"][:30], r["z"], r["w"], r["h"],
                 r["cajas"], r["caras"]))
        for n in r["notas"]:
            print("        · %s" % n)
    print("  -> %s" % ruta)
    return informe
