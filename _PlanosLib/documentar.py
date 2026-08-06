# -*- coding: utf-8 -*-
"""Genera DIMENSIONES.md y README.md de cada edificio a partir de su programa.

Se importan los modulos <Edificio>/Planos/*_planos.py y se lee el objeto
Edificio ya construido, asi la documentacion no puede desviarse del dibujo.
"""

import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))

from edificio import Nucleo

# fuente oficial de cada edificio: (seccion de la Guia 17, seccion Definitivo)
FUENTES = {
    "Biblioteca": "Guia 17 · Definitivo 10.1",
    "Generales": "Guia 17 · Definitivo 10.2",
    "Educacion": "Guia 17 · Definitivo 10.3",
    "Mantenimiento": "Guia 17 · Definitivo 10.4",
    "Ingenieria": "Guia 17 · Definitivo 10.5",
    "Ciencias": "Guia 17 · Definitivo 10.6",
    "Medicina": "Guia 17 · Definitivo 10.7",
    "Psicologia": "Guia 17 · Definitivo 10.8",
    "Informatica": "Guia 17 · Definitivo 10.9",
    "Artes": "Guia 17 · Definitivo 10.10",
    "AuditorioCentral": "Guia 17 · Definitivo 10.11",
    "Historia": "Guia 17 · Definitivo 10.12",
    "Derecho": "Guia 17 · Definitivo 10.13",
    "Soda": "Definitivo 10.14",
    "Gimnasio": "Guia 17 · Definitivo 10.15",
    "Residencias": "Guia 17 · Definitivo 10.16",
    "Rectoria": "Guia 17 · Definitivo 10.17",
    "CentroCultural": "Definitivo 10.18",
}

CABECERA_README = """# {nombre} — Planos de diseño

Planos de **referencia para modelar**, no planos legales. Sirven para levantar
el edificio en Blender y trasladarlo a Unreal con las medidas correctas.

Todo en **metros**. `1 m = 1 unidad Blender = 100 Unreal Units`.
Blender: Metric, Unit Scale 1.0.

Dimensiones exteriores tomadas de **{fuente}**. No se inventó ninguna medida
exterior.

## Envolvente

| Concepto | Valor |
|---|---|
| Planta | **{W:.2f} × {H:.2f} m** |
| Niveles sobre rasante | {n_sobre} |
| Sótanos | {n_bajo} |
| Altura de piso | {hp:.2f} m |
| Altura sobre rasante | **{alt:.2f} m** |
| Retícula estructural | {rx:.2f} × {ry:.2f} m |
| Muro exterior / interior | {me:.2f} / {mi:.2f} m |

## Archivos

{tabla_laminas}

Cada lámina existe en `.svg` (editable y acotado), `.pdf` (revisión) y `.png`
(vista previa). Además `N0_PlantaBaja.dxf` para CAD, `DIMENSIONES.md` con la
tabla completa de medidas y este README.

## Cómo regenerarlos

```
python {script}
python ../../_PlanosLib/convertir.py .
```

El motor de dibujo está en `Modelos-3D/_PlanosLib/`. La **distribución** de
este edificio vive solo en `{script}`: no hay plantas genéricas copiadas entre
edificios.

## Qué muestra cada planta

Muros exteriores e interiores diferenciados por espesor, puertas con sentido de
apertura hacia el pasillo, ventanas en fachada, escaleras con flecha de subida,
ascensores, pasillos, núcleo de circulación, salidas de emergencia, etiquetas
de sala con su medida, cotas generales y parciales, retícula estructural
acotada, escala gráfica, flecha norte y leyenda de espacio jugable / no
jugable.

## Supuestos de diseño

Lo que la documentación **no** define y se decidió aquí:

- **S-01 — Retícula {rx:.2f} × {ry:.2f} m.** No hay retícula documentada. Se
  eligió el reparto más regular dentro del rango 5–8 m que fija la Guía §4.
- **S-02 — Altura de piso {hp:.2f} m.** {nota_altura}
- **S-03 — Esquema de crujías con pasillo.** Pasillo principal de 3.50–4.00 m
  (Guía §5) y crujías a ambos lados, para que ninguna sala quede a más de
  ~20 m de un núcleo de evacuación.
- **S-04 — Núcleo de circulación.** Escalera principal de 2.20 m, ascensores y
  escalera de servicio (Guía §5). Su posición no está documentada; se situó de
  modo que sirva por igual a todas las plantas.
- **S-05 — Acceso principal por el sur.** No documentado; se eligió la fachada
  larga hacia el campus.
- **S-06 — Programa de las plantas superiores.** El documento nombra solo las
  salas principales. El resto se dedujo de la función del edificio y se
  dimensionó con las tipologías de la Guía §6.
- **S-07 — Espacios no jugables.** Cuartos de máquinas, tableros, depósitos
  técnicos y cubierta. Se marcan en la leyenda para no modelar interior.
- **S-08 — Ventanas cada 5–6 m.** Ritmo regular de 2.40 × 1.80 con antepecho
  1.10 (Guía §3), alineado con la retícula.
{supuestos_extra}
## Pendientes

- Mobiliario fijo en planta: las salas se dibujan como volumen libre.
- El `.dxf` cubre solo la planta baja.
- Las elevaciones son esquemáticas; el despiece de fachada depende del
  lenguaje arquitectónico, todavía sin definir.
- No se generó `.blend`: los planos son referencia 2D y el modelo se hará
  aparte con su propio script, según la convención del repositorio.

## Trazabilidad

- `Proyecto-Memoria-docs/Modelos3D/Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt`
  §1 escala, §3 puertas y ventanas, §4 muros y alturas, §5 circulación,
  §6 tipologías, §17 dimensiones generales.
- `Proyecto-Memoria-docs/General/Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt`
  §10 programa por edificio.
"""


def cargar(carpeta, script):
    ruta = os.path.join(carpeta, script)
    spec = importlib.util.spec_from_file_location(
        "plan_%s" % os.path.basename(carpeta), ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def salas_de(ed):
    filas = []
    for niv in ed.niveles:
        fijos = sum(f.alto for f in niv.franjas if f.alto)
        libres = [f for f in niv.franjas if not f.alto]
        J = (niv.h or ed.H) - 2 * ed.me
        resto = J - fijos - ed.mi * (len(niv.franjas) - 1)
        al = resto / len(libres) if libres else 0.0
        for f in niv.franjas:
            alto = f.alto if f.alto else al
            if f.tipo == "pasillo":
                filas.append((niv.clave, f.nombre, None, alto, "circulacion"))
                continue
            anc = sum(s.ancho for s in f.salas if s.ancho)
            lib = [s for s in f.salas if not s.ancho]
            I = (niv.w or ed.W) - 2 * ed.me
            r = I - anc - ed.mi * (len(f.salas) - 1)
            aw = r / len(lib) if lib else 0.0
            for s in f.salas:
                a = s.ancho if s.ancho else aw
                tipo = ("nucleo" if isinstance(s, Nucleo)
                        else ("no jugable" if not s.jugable else "jugable"))
                filas.append((niv.clave, s.nombre or "(nucleo)", a, alto, tipo))
    return filas


def escribir(carpeta, ed, script, nota_altura, extra=""):
    nombre_carpeta = os.path.basename(os.path.dirname(carpeta))
    fuente = FUENTES.get(nombre_carpeta, "Guia 17")
    sobre = [n for n in ed.niveles if n.cota >= 0]
    bajo = [n for n in ed.niveles if n.cota < 0]
    alt = len(sobre) * ed.h_piso
    rx = ed.ejes_x[1] - ed.ejes_x[0]
    ry = ed.ejes_y[1] - ed.ejes_y[0]

    laminas = ["| Lámina | Contenido |", "|---|---|"]
    for n in ed.niveles:
        laminas.append("| `%s` | %s |" % (n.clave, n.titulo))
    laminas.append("| `NT_Techo` | Plano de techo |")
    laminas.append("| `SEC_A-A` | Sección vertical |")
    laminas.append("| `ELE_Sur_Principal` | Elevación principal |")
    laminas.append("| `ELE_Este_Lateral` | Elevación lateral |")

    with open(os.path.join(carpeta, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(CABECERA_README.format(
            nombre=ed.nombre, fuente=fuente, W=ed.W, H=ed.H,
            n_sobre=len(sobre), n_bajo=len(bajo), hp=ed.h_piso, alt=alt,
            rx=rx, ry=ry, me=ed.me, mi=ed.mi,
            tabla_laminas="\n".join(laminas), script=script,
            nota_altura=nota_altura, supuestos_extra=extra))

    # -------- DIMENSIONES.md --------
    L = ["# %s — Dimensiones" % ed.nombre, "",
         "Todas las medidas en **metros**.",
         "`1 m = 1 unidad Blender = 100 Unreal Units`.", "",
         "## 1. Envolvente", "",
         "| Concepto | Valor | Fuente |", "|---|---:|---|",
         "| Planta exterior | **%.2f × %.2f** | %s |" % (ed.W, ed.H, fuente),
         "| Niveles sobre rasante | %d | %s |" % (len(sobre), fuente),
         "| Sótanos | %d | %s |" % (len(bajo), fuente),
         "| Altura de piso | %.2f | Guía §4 |" % ed.h_piso,
         "| Altura sobre rasante | **%.2f** | derivada |" % alt,
         "| Área por planta | %.2f m² | derivada |" % (ed.W * ed.H),
         "| Área construida sobre rasante | %.2f m² | derivada |"
         % (ed.W * ed.H * len(sobre)), "",
         "## 2. Cotas de nivel", "",
         "| Nivel | Cota | Lámina |", "|---|---:|---|"]
    for n in sorted(ed.niveles, key=lambda n: n.cota):
        L.append("| %s | %+.2f | `%s` |"
                 % (n.titulo.split("·")[0].strip(), n.cota, n.clave))
    L.append("| Cubierta | %+.2f | `NT_Techo` |" % alt)
    L += ["",
          "## 3. Elementos constructivos", "",
          "| Elemento | Medida | Fuente |", "|---|---:|---|",
          "| Muro exterior | %.2f | Guía §4 |" % ed.me,
          "| Muro interior | %.2f | Guía §4 |" % ed.mi,
          "| Retícula X | %.2f (%d vanos) | Guía §4 |"
          % (rx, len(ed.ejes_x) - 1),
          "| Retícula Y | %.2f (%d vanos) | Guía §4 |"
          % (ry, len(ed.ejes_y) - 1),
          "| Columna | 0.40 × 0.40 | Guía §4 |",
          "| Losa | 0.30 | Guía §4 |", "",
          "## 4. Circulación y huecos", "",
          "| Elemento | Medida | Fuente |", "|---|---:|---|",
          "| Escalera principal | 2.20 de ancho | Guía §5 |",
          "| Escalera de servicio | 1.70 | Guía §5 |",
          "| Huella / contrahuella | 0.30 / 0.17 | Guía §5 |",
          "| Puerta interior | 1.20 × 2.40 | Guía §3 |",
          "| Puerta doble de acceso | 2.20 × 2.80 | Guía §3 |",
          "| Puerta de emergencia | 1.10 × 2.40 | Guía §3 |",
          "| Ventana | 2.40 × 1.80, antepecho 1.10 | Guía §3 |", "",
          "## 5. Salas por nivel", "",
          "| Nivel | Sala | Ancho | Fondo | Tipo |",
          "|---|---|---:|---:|---|"]
    for clave, nombre, a, h, tipo in salas_de(ed):
        L.append("| %s | %s | %s | %.2f | %s |"
                 % (clave, nombre, ("—" if a is None else "%.2f" % a),
                    h, tipo))
    L += ["", "## 6. Conversión rápida a Unreal", "",
          "| Medida | Metros | Unreal Units |", "|---|---:|---:|",
          "| Planta | %.2f × %.2f | %d × %d |"
          % (ed.W, ed.H, ed.W * 100, ed.H * 100),
          "| Altura de piso | %.2f | %d |" % (ed.h_piso, ed.h_piso * 100),
          "| Altura total | %.2f | %d |" % (alt, alt * 100),
          "| Muro exterior | %.2f | %d |" % (ed.me, ed.me * 100),
          "| Muro interior | %.2f | %d |" % (ed.mi, ed.mi * 100), ""]
    with open(os.path.join(carpeta, "DIMENSIONES.md"), "w",
              encoding="utf-8") as fh:
        fh.write("\n".join(L))


NOTAS_ALTURA = {
    "Generales": "La Guía §17 pide 19–22 m sobre rasante; 4 × 5.00 = 20.00 m.",
    "Ciencias": "La Guía §4 pide 4.50–5.50 m para laboratorios.",
    "Medicina": "La Guía §17 pide 22–25 m; 5 × 4.60 = 23.00 m.",
    "Residencias": "La Guía §4 fija 3.20–3.60 m en residencias; "
                   "5 × 3.50 = 17.50 m, dentro del rango 17–19 de la §17.",
    "Mantenimiento": "La Guía §17 fija 7 m de altura para esta nave de un "
                     "solo nivel.",
    "Gimnasio": "La Guía §17 pide 10–14 m para el gimnasio.",
    "AuditorioCentral": "La Guía §4 admite 8–16 m para auditorio según sector.",
    "Artes": "El teatro experimental es de triple altura y ocupa los tres "
             "niveles.",
    "Ingenieria": "El taller principal es de doble altura (8.00 m, "
                  "Definitivo §10.5) y ocupa la planta baja y el piso 1.",
}
DEFECTO_ALTURA = ("La Guía §4 fija 4.00 m para edificio académico; se usa ese "
                  "valor salvo que el programa exija más.")

EXTRAS = {
    "Biblioteca": "",
    "Ingenieria": "- **S-09 — Taller de doble altura.** El taller de 50 × 35 m "
                  "tiene 8.00 m de alto, así que el piso 1 muestra el vacío "
                  "sobre él, sin forjado.\n",
    "Artes": "- **S-09 — Teatro de triple altura.** El teatro de 30 × 35 m "
             "atraviesa los tres niveles; los pisos 1 y 2 muestran el vacío.\n",
    "Rectoria": "- **S-09 — Torre de 40 m.** Arranca sobre la cubierta del "
                "cuerpo principal (+18.00) y llega a +40.00. Se ve en la "
                "sección A-A.\n"
                "- **S-10 — Sótano 2 solo desde Sótano 1.** La bóveda "
                "documental no tiene acceso propio desde el exterior.\n",
    "Residencias": "- **S-09 — Un bloque tipo.** El documento pide tres "
                   "bloques iguales de 55 × 18 m; los planos describen uno y "
                   "se replica en el mapa.\n",
    "Gimnasio": "- **S-09 — Dos volúmenes exentos.** El gimnasio (65 × 45) y "
                "la piscina cubierta (40 × 25) son edificios separados; la "
                "piscina tiene sus propias láminas `P0_Piscina` y "
                "`ELE_Piscina`.\n",
    "Medicina": "- **S-09 — Anfiteatro en sótano.** No está documentado dónde "
                "va; se situó en el sótano por control de acceso y "
                "temperatura.\n",
    "Informatica": "- **S-09 — Sótano técnico con piso elevado.** El "
                   "documento pide 'sótano técnico'; se resolvió con sala de "
                   "servidores de 15 × 20 m y piso técnico de 0.60 m.\n",
}


def main():
    hechos = 0
    for nombre in sorted(os.listdir(RAIZ)):
        if nombre.startswith("_") or nombre.startswith("."):
            continue
        carpeta = os.path.join(RAIZ, nombre, "Planos")
        if not os.path.isdir(carpeta):
            continue
        scripts = [f for f in os.listdir(carpeta) if f.endswith("_planos.py")]
        if not scripts:
            continue
        script = scripts[0]
        if nombre == "Biblioteca":
            print("%-18s README y DIMENSIONES escritos a mano, se respetan"
                  % nombre)
            continue
        mod = cargar(carpeta, script)
        ed = getattr(mod, "ed", None) or getattr(mod, "gim")
        escribir(carpeta, ed, script,
                 NOTAS_ALTURA.get(nombre, DEFECTO_ALTURA),
                 EXTRAS.get(nombre, ""))
        print("%-18s README.md + DIMENSIONES.md" % nombre)
        hechos += 1
    print("\n%d edificios documentados" % hechos)


if __name__ == "__main__":
    main()
