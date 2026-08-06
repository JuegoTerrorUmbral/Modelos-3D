# -*- coding: utf-8 -*-
"""Modela en Blender los edificios del campus a partir de sus planos.

    blender --background --python modelar.py -- Biblioteca
    blender --background --python modelar.py -- todos

Cada edificio se levanta ejecutando su propio programa de planos y leyendo el
registro metrico que deja cada lamina (ver blender_modelo.py). Ademas del
.blend se deja al lado el script que lo reproduce, como el resto de activos
del proyecto.
"""

import importlib.util
import io
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
sys.path.insert(0, AQUI)

import blender_modelo as BM
from edificio import Edificio

# carpeta -> (codigo de edificio de la Guia, nombre del activo)
EDIFICIOS = [
    ("Biblioteca", "LIB", "Library"),
    ("Generales", "GEN", "GeneralStudies"),
    ("Educacion", "EDU", "Education"),
    ("Mantenimiento", "MNT", "Maintenance"),
    ("Ingenieria", "ING", "Engineering"),
    ("Ciencias", "CIE", "Sciences"),
    ("Medicina", "MED", "Medicine"),
    ("Psicologia", "PSI", "Psychology"),
    ("Informatica", "INF", "Informatics"),
    ("Artes", "ART", "Arts"),
    ("AuditorioCentral", "AUD", "Auditorium"),
    ("Historia", "HIS", "History"),
    ("Derecho", "DER", "Law"),
    ("Soda", "SOD", "Cafeteria"),
    ("Gimnasio", "GYM", "Gym"),
    ("Residencias", "RES", "Residence"),
    ("Rectoria", "REC", "Rectorate"),
    ("CentroCultural", "CUL", "CulturalCenter"),
]

# modulos que declaran mas de un volumen exento
VOLUMENES = {"Gimnasio": {"gim": "Gym", "pis": "Pool"}}

# Biblioteca lleva sus planos escritos a mano, no con el motor declarativo:
# las cotas de nivel salen de su propia SECCION A-A.
BIBLIOTECA = [("S2", "SOTANO 2", -8.00, 4.00, "sotano_2"),
              ("S1", "SOTANO 1", -4.00, 4.00, "sotano_1"),
              ("N0", "PLANTA BAJA", 0.00, 4.50, "planta_baja"),
              ("N1", "PISO 1", 4.50, 4.50, "piso_1"),
              ("N2", "PISO 2", 9.00, 4.50, "piso_2"),
              ("N3", "PISO 3", 13.50, 4.50, "piso_3"),
              ("NT", "CUBIERTA", 18.00, 0.00, "techo")]


def cargar(carpeta):
    d = os.path.join(RAIZ, carpeta, "Planos")
    ruta = [os.path.join(d, f) for f in os.listdir(d)
            if f.endswith("_planos.py")][0]
    sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location(
        "planos_%s" % carpeta.lower(), ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, os.path.basename(ruta)


def sentido_de(clave):
    """+1 si la escalera sube al nivel siguiente, -1 si baja.

    Se decide con la propia etiqueta del plano: "A SOTANO 2" leida desde el
    sotano 1 solo puede bajar.
    """
    act = re.match(r"S(\d+)$", clave)

    def sentido(etq):
        m = re.search(r"SOTANO\s*(\d+)", (etq or "").upper())
        if m and act and int(m.group(1)) > int(act.group(1)):
            return -1
        return 1
    return sentido


def volumenes(carpeta, mod):
    """[(nombre del activo, titulo, niveles)] de un modulo de planos.

    Casi todos los modulos declaran un unico `ed`; el Gimnasio declara dos
    volumenes exentos y la Biblioteca escribe sus laminas a mano.
    """
    nombres = VOLUMENES.get(carpeta, {})
    eds = [(k, v) for k, v in vars(mod).items() if isinstance(v, Edificio)]
    if not eds:                                   # Biblioteca
        niveles = [{"clave": c, "titulo": t, "z": z, "alto": a,
                    "reg": getattr(mod, fn)().reg, "techo": c == "NT",
                    "sentido": sentido_de(c)}
                   for c, t, z, a, fn in BIBLIOTECA]
        return [(dict(EDIFICIOS_ACTIVO)[carpeta], mod.EDIFICIO, niveles)]

    salida = []
    for var, ed in eds:
        niveles = []
        for n in sorted(ed.niveles, key=lambda n: n.cota):
            niveles.append({"clave": n.clave,
                            "titulo": n.titulo.split("·")[0].strip(),
                            "z": n.cota, "alto": ed.h_piso,
                            "reg": ed.lamina(n).reg, "techo": False,
                            "sentido": sentido_de(n.clave)})
        alt = len([n for n in ed.niveles if n.cota >= 0]) * ed.h_piso
        niveles.append({"clave": "NT", "titulo": "CUBIERTA", "z": alt,
                        "alto": 0.0, "reg": ed.techo().reg, "techo": True,
                        "sentido": sentido_de("NT")})
        activo = nombres.get(var) or dict(EDIFICIOS_ACTIVO)[carpeta]
        salida.append((activo, ed.nombre, niveles))
    return salida


EDIFICIOS_ACTIVO = [(f, a) for f, _, a in EDIFICIOS]


# ------------------------------------------------------------ piezas extra
def torre_rectoria(cajas):
    """Torre de 40 m de la Rectoria (Guia sec. 17).

    La SECCION A-A la define entre x=21.00 y x=31.00, de +18.00 a +40.00, con
    muro exterior de 0.30 y forjados cada 4.50 m. Ninguna lamina de planta la
    dibuja, asi que el fondo es un supuesto de diseno: cuadrada de 10.00 m,
    centrada en el eje Y del edificio (H = 40.00).
    """
    x0, x1, y0, y1 = 21.00, 31.00, 15.00, 25.00
    t, z0, z1, hp = 0.30, 18.00, 40.00, 4.50
    for (a, b, c, d) in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1),
                         (x0, y0, x0 + t, y1), (x1 - t, y0, x1, y1)):
        cajas.append((a, b, z0, c, d, z1, BM.MAT_HORMIGON))
    z = z0 + hp
    while z < z1 - 0.01:
        cajas.append((x0, y0, z - BM.LOSA, x1, y1, z, BM.MAT_HORMIGON))
        z += hp
    cajas.append((x0, y0, z1, x1, y1, z1 + 0.35, BM.MAT_HORMIGON))
    return "torre de 40.00 m: %.2f x %.2f m de +%.2f a +%.2f (fondo supuesto)" \
        % (x1 - x0, y1 - y0, z0, z1)


EXTRAS = {"Rectorate": torre_rectoria}


# ------------------------------------------------------------- verificacion
def solido(p, cajas, margen=0.0):
    """Hay geometria (que no sea vidrio) en el punto p."""
    x, y, z = p
    for (x0, y0, z0, x1, y1, z1, mat) in cajas:
        if mat == BM.MAT_VIDRIO:
            continue
        if (x0 - margen < x < x1 + margen and y0 - margen < y < y1 + margen
                and z0 - margen < z < z1 + margen):
            return True
    return False


def verificar(informe):
    """Comprueba contra los planos que el modelo sea habitable.

    Dos pruebas que no dependen de como este construida la malla: que se pueda
    estar de pie en el centro de cada sala jugable, y que cada puerta del plano
    este realmente abierta.
    """
    fallos = []
    for r in informe:
        z, geo = r["z"], r["geom"]
        for s in r["salas"]:
            if s["nombre"] and min(s["w"], s["h"]) < 1.50:
                fallos.append("%s: la sala '%s' queda en %.2f x %.2f m; algo "
                              "la ha aplastado" % (r["clave"], s["nombre"],
                                                   s["w"], s["h"]))
            if not s["nombre"] or not s["jugable"] or s["uso"]:
                continue
            c = (s["x"] + s["w"] / 2.0, s["y"] + s["h"] / 2.0, z + 1.60)
            if solido(c, geo):
                fallos.append("%s: la sala '%s' esta maciza en su centro"
                              % (r["clave"], s["nombre"]))
        for pu in r["puertas"]:
            u = (pu["u0"] + pu["u1"]) / 2.0
            c = ((u, pu["c"], z + 1.00) if pu["orient"] == "h"
                 else (pu["c"], u, z + 1.00))
            if solido(c, geo):
                fallos.append("%s: la puerta en %s=%.2f, %s=%.2f sigue tapiada"
                              % (r["clave"], "x" if pu["orient"] == "h" else "y",
                                 u, "y" if pu["orient"] == "h" else "x",
                                 pu["c"]))
    return fallos


PLANTILLA = '''# -*- coding: utf-8 -*-
"""%(titulo)s - envolvente arquitectonica.

Se genera a partir de %(planos)s: el modelo se construye leyendo el registro
metrico de las mismas laminas que producen los planos, no copiando medidas.

    blender --background --python %(script)s
"""

import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "_PlanosLib")))

import modelar

if __name__ == "__main__":
    modelar.edificio("%(carpeta)s")
'''


def edificio(carpeta, exportar_fbx=True, informar=True):
    cod = [c for f, c, _ in EDIFICIOS if f == carpeta][0]
    mod, archivo = cargar(carpeta)
    destino = os.path.join(RAIZ, carpeta)
    resultado = []

    for activo, titulo, niveles in volumenes(carpeta, mod):
        prefijo = "SM_Building_%s" % activo
        nombre = "%s_A" % prefijo
        informe = BM.construir(niveles, prefijo, destino, nombre,
                               "%s  (%s)" % (titulo, carpeta),
                               extra=EXTRAS.get(activo),
                               exportar_fbx=exportar_fbx)
        fallos = verificar(informe)
        print("  verificacion: %s"
              % ("todo correcto" if not fallos else "%d FALLO(S)" % len(fallos)))
        for f in fallos:
            print("    ! %s" % f)

        script = "%s.py" % nombre
        with io.open(os.path.join(destino, script), "w", encoding="utf-8") as fh:
            fh.write(PLANTILLA % {"titulo": titulo, "planos": archivo,
                                  "script": script, "carpeta": carpeta})
        resultado.append((activo, titulo, informe, fallos))

    if informar:
        documentar(carpeta, cod, archivo, resultado)
    return resultado


# ------------------------------------------------------------- documentacion
def documentar(carpeta, cod, archivo, resultado):
    destino = os.path.join(RAIZ, carpeta, "MODELO.md")
    L = []
    A = L.append
    A("# %s — modelo 3D" % " / ".join(t for _, t, _, _ in resultado))
    A("")
    A("Envolvente arquitectonica generada desde `Planos/%s`." % archivo)
    A("")
    for activo, titulo, informe, _ in resultado:
        if len(resultado) > 1:
            A("## %s" % titulo)
            A("")
        A("| Nivel | Lamina | Cota | Altura | Envolvente | Cajas | Caras |")
        A("|---|---|---:|---:|---:|---:|---:|")
        for r in informe:
            A("| `%s` | %s | %+.2f | %.2f | %.2f × %.2f | %d | %d |"
              % (r["clave"], r["titulo"], r["z"], r["alto"], r["w"], r["h"],
                 r["cajas"], r["caras"]))
        A("")
        A("Archivo: `SM_Building_%s_A.blend` · un FBX por nivel "
          "(`SM_Building_%s_<nivel>_A.fbx`)." % (activo, activo))
        A("")
    A("## Como se construye")
    A("")
    A("El modelo no transcribe los planos: vuelve a ejecutar el programa que")
    A("los dibuja y lee el registro metrico de cada lamina "
      "(`Plano.reg`).")
    A("Cada `muro_h`, `muro_v`, `puerta`, `ventana`, `escalera` y `ascensor`")
    A("del plano se convierte en la caja correspondiente. Si un muro cambia en")
    A("el plano, cambia en el `.blend` sin tocar nada mas.")
    A("")
    A("## Criterios")
    A("")
    A("| Elemento | Medida | Fuente |")
    A("|---|---:|---|")
    A("| Losa | 0.30 m | Guia §4 (0.20–0.40) |")
    A("| Muro exterior | 0.30 m | Guia §4 |")
    A("| Muro interior | 0.15 m | Guia §4 |")
    A("| Puerta simple | 1.20 × 2.40 | Guia §3 |")
    A("| Puerta doble de acceso | 2.20 × 2.80 | Guia §3 |")
    A("| Puerta de emergencia | 1.10 × 2.40 | Guia §3 |")
    A("| Ventana | 2.40 × 1.80, antepecho 1.10 | Guia §3 |")
    A("| Pretil de cubierta | 1.10 m | Guia §5 (baranda) |")
    A("| Huella | 0.30 m | Guia §5 |")
    A("")
    A("## Supuestos de diseno")
    A("")
    A("- **Orientacion.** El modelo conserva los ejes del plano: +X al este,")
    A("  +Y al norte, +Z arriba. La fachada principal mira al sur (−Y), que es")
    A("  donde los planos situan el acceso. La Guia §20 recomienda «frente =")
    A("  +X», pero girar cada edificio romperia la correspondencia con su")
    A("  plano y con el norte comun del campus; §20 tambien pide «mantener la")
    A("  misma orientacion en todos los activos», y eso si se cumple. En")
    A("  Unreal basta un yaw de −90° si se quiere el frente en +X.")
    A("- **Pivote** en (0, 0, 0): esquina suroeste al nivel de la planta baja")
    A("  (Guia §20, «Edificio: esquina de referencia al nivel del suelo»).")
    A("- **Envolvente.** El muro exterior se aloja dentro de la linea acotada,")
    A("  no centrado en ella, para que la dimension exterior sea exactamente")
    A("  la de la Guia §17 y la cara interior caiga en I0 = 0.30 como usan los")
    A("  propios planos.")
    A("- **Escaleras.** Van en dos tramos con descanso, y el plano ya trae el")
    A("  reparto exacto: el modelo no deduce nada, coloca los peldanos. El")
    A("  cajon lo dimensiona la altura de piso con los valores de la Guia §5")
    A("  (huella 0.30, contrahuella 0.17, descanso 2.20), no al reves; un")
    A("  tramo recto para 4.50 m necesitaria 7.80 m de desarrollo y ningun")
    A("  nucleo tiene ese fondo. Cada tramo queda anotado abajo con su medida")
    A("  real.")
    A("- **Sin escalera de servicio.** Una segunda escalera reglamentaria pide")
    A("  3.20 m de ancho mas, que el nucleo no tiene. Antes se dibujaba en un")
    A("  cajon de 1.70 × 3.40 m, donde solo cabia con 0.18 m de huella: eso no")
    A("  es una escalera. La principal y los ascensores conectan todos los")
    A("  niveles.")
    A("- **Casa de maquinas.** El plano de techo la anota en sus notas pero")
    A("  solo la Biblioteca la dibuja; en el resto se deduce del nucleo del")
    A("  ultimo piso, con 0.60 m de margen.")
    A("- **Ascensores.** Foso de 0.15 m con hueco de puerta de 1.10 × 2.20 al")
    A("  sur. Sin cabina: es un activo aparte.")
    A("- **Sin columnas.** Los planos dibujan la reticula estructural como")
    A("  ejes, no como pilares; anadirlos seria inventar geometria que el")
    A("  plano no define.")
    A("- **Sin hojas de puerta ni mobiliario.** Son activos propios ya")
    A("  registrados (`SM_Door_*`, `SM_Desk_*`); aqui solo va el hueco.")
    A("")
    A("## Colision")
    A("")
    A("**Complex as Simple.** Toda la malla son cajas alineadas a los ejes, asi")
    A("que la colision compleja es barata y exacta. No se generan `UCX_`: un")
    A("casco convexo por nivel cerraria puertas y ventanas, que es justo lo que")
    A("la Guia §23 prohibe («colisiones que cierren huecos importantes»). §23")
    A("esta escrita para mobiliario; ahi los `UCX_` siguen siendo la regla.")
    A("")
    A("## Materiales")
    A("")
    A("`M_Concrete_Campus` (losas, muro exterior, escaleras, pretil),")
    A("`M_Wall_Campus` (tabiqueria y fosos) y `M_Glass_Campus` (ventanas).")
    A("Compartidos por todo el campus, como pide la Guia §22.")
    A("")
    A("## UV")
    A("")
    A("Proyeccion de caja con **1 m = 1 unidad de UV**: densidad de texel")
    A("constante en todo el campus, sin deformacion ni islas superpuestas")
    A("(Guia §21). El lightmap lo genera Unreal al importar.")

    A("")
    A("## Verificacion")
    A("")
    A("Se comprueba sobre la geometria, no sobre la intencion: que en el centro")
    A("de cada sala jugable haya 1.60 m libres, y que cada puerta del plano")
    A("este realmente abierta a 1.00 m de altura.")
    A("")
    fallos = [f for _, _, _, fa in resultado for f in fa]
    if fallos:
        A("**%d fallo(s):**" % len(fallos))
        A("")
        for f in fallos:
            A("- %s" % f)
    else:
        A("Sin fallos: todas las salas jugables y todas las puertas del plano")
        A("pasan la comprobacion.")

    notas = [(r["clave"], n) for _, _, informe, _ in resultado
             for r in informe for n in r["notas"]]
    if notas:
        A("")
        A("## Notas por nivel")
        A("")
        for clave, n in notas:
            A("- `%s` — %s" % (clave, n))
    A("")
    with io.open(destino, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    return destino


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    objetivo = args[0] if args else "todos"
    lista = [f for f, _, _ in EDIFICIOS] if objetivo == "todos" else [objetivo]
    total = []
    for carpeta in lista:
        for activo, titulo, informe, fallos in edificio(carpeta):
            total.append((carpeta, activo, informe, fallos))
    print("\n" + "=" * 74)
    print("RESUMEN")
    malos = avisos = 0
    for carpeta, activo, informe, fallos in total:
        av = sum(1 for r in informe for n in r["notas"] if n.startswith("AVISO"))
        malos += len(fallos)
        avisos += av
        print("  %-18s %-16s %2d niveles %7d caras  %d fallo(s)  %d aviso(s)"
              % (carpeta, activo, len(informe),
                 sum(r["caras"] for r in informe), len(fallos), av))
    print("\n%d volumen(es) modelado(s), %d fallo(s), %d aviso(s), "
          "%d caras en total."
          % (len(total), malos, avisos,
             sum(r["caras"] for _, _, i, _ in total for r in i)))


if __name__ == "__main__":
    main()
