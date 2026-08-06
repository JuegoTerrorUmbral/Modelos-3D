# BIBLIOTECA CENTRAL — Planos de diseño

Planos de **referencia para modelar**, no planos legales. Sirven para levantar
el edificio en Blender y trasladarlo a Unreal con las medidas correctas.

Todo en **metros**. `1 m = 1 unidad Blender = 100 Unreal Units`.
Blender: Metric, Unit Scale 1.0.

## Archivos

| Lámina | Contenido |
|---|---|
| `S2_Sotano2` | Sótano 2, nivel −8.00 (35 × 30) |
| `S1_Sotano1` | Sótano 1, nivel −4.00 (45 × 35) |
| `N0_PlantaBaja` | Planta baja, nivel +0.00 |
| `N1_Piso1` | Piso 1, nivel +4.50 |
| `N2_Piso2` | Piso 2, nivel +9.00 |
| `N3_Piso3` | Piso 3, nivel +13.50 |
| `NT_Techo` | Plano de techo, nivel +18.00 |
| `SEC_A-A` | Sección vertical por el núcleo |
| `ELE_Sur_Principal` | Elevación principal (sur) |
| `ELE_Este_Lateral` | Elevación lateral (este) |

Cada lámina existe en `.svg` (editable y acotado), `.pdf` (revisión) y `.png`
(vista previa). Además `N0_PlantaBaja.dxf` para CAD.

Documentación: `DIMENSIONES.md` (tabla completa de medidas y fuentes) y este
README.

## Cómo regenerarlos

```
python biblioteca_planos.py                 # genera los SVG y el DXF
python ../../_PlanosLib/convertir.py .      # genera PNG y PDF con Chrome headless
```

El motor de dibujo vive en `Modelos-3D/_PlanosLib/planos_lib.py`, compartido por
todos los edificios. La **distribución** de la Biblioteca vive solo en
`biblioteca_planos.py`: no hay plantas genéricas copiadas entre edificios.

## Qué muestra cada planta

Muros exteriores e interiores diferenciados por espesor, puertas con sentido de
apertura, ventanas, escaleras con flecha de subida, ascensores, pasillos,
núcleo de circulación, salidas, etiquetas de sala con su medida, cotas
generales y parciales, retícula estructural acotada, escala gráfica, flecha
norte y leyenda de espacio jugable / no jugable.

## Supuestos de diseño

Lo que la documentación **no** define y se decidió aquí. Las medidas exteriores
nunca se inventaron: son las de la Guía §17.

- **S-01 — Retícula estructural 5.50 × 7.50 m.** No hay retícula documentada.
  Se eligió para que 55.00 y 45.00 se dividan en módulos exactos (10 y 6 vanos)
  dentro del rango 5–8 m de la Guía §4. Ejes 1–11 en X, A–G en Y.

- **S-02 — Altura de piso 4.50 m.** La Guía §4 fija 4.00 m para edificio
  académico, pero los blockouts previos de Biblioteca (ARC-LIB-005 a 008) ya
  usaban 4.50 m de techo. Se conserva 4.50 porque además 4 × 4.50 = 18.00 m,
  el mínimo que pide la Guía §17. Con 4.00 m saldrían 16.00 m, fuera de rango.

- **S-03 — Sótanos a 4.00 m por nivel.** 3.50 m libres (dato del Registro
  Maestro para el sótano) más 0.50 de losa.

- **S-04 — Núcleo de circulación centrado, ejes 5–6 / C–D.** No está
  documentado. Se centró para que las cuatro plantas tengan recorridos
  equivalentes y para que la sección lo corte de forma legible.

- **S-05 — Acceso principal al sur.** No está documentado. Se eligió el sur
  porque el vestíbulo de 12 × 15 m cabe centrado en el lado de 55 m y deja la
  fachada larga hacia la plaza.

- **S-06 — Esquema de doble crujía con pasillo central.** Dos pasillos
  principales E–O de 3.50 m (ejes C y E) más un ramal N–S de 2.50 m. Reparte
  las salas en tres franjas y evita crujías de más de 15 m de fondo.

- **S-07 — Posición de la colección restringida: esquina noreste.** El
  documento da su tamaño (10 × 14) pero no dónde va. Se colocó en esquina, con
  un solo acceso desde el pasillo norte, porque es un espacio de acceso
  controlado y así queda alejado del vestíbulo.

- **S-08 — La compuerta al Sótano 1 está dentro de la colección restringida.**
  El HANDOFF es explícito: el sótano está *"conectado únicamente por la
  compuerta"*. Por eso **ninguna planta tiene escalera ni ascensor que baje a
  S1**, y el núcleo vertical arranca en la planta baja. Es una decisión de
  guion, no un olvido.

- **S-09 — Sótano 1 y 2 centrados bajo la huella.** No se documenta su posición.
  Se centraron (45 × 35 y 35 × 30 dentro de 55 × 45) para que la estructura
  baje sin excentricidad. La sección lo muestra escalonado.

- **S-10 — Escalera entre S1 y S2.** El único acceso a S2 es una escalera desde
  S1, dentro de la colección sellada. S2 no tiene salida propia al exterior.

- **S-11 — Programa de los pisos 1 a 3.** El documento solo nombra vestíbulo,
  vigilancia, colección restringida y sótanos. El resto del programa (lectura,
  computadoras, salas grupales, acervos, oficinas, dirección) se dedujo del
  mobiliario ya modelado en `Modelos-3D/Biblioteca/` y se dimensionó con las
  tipologías de la Guía §6.

- **S-12 — Espacios no jugables.** Cuartos de máquinas, tableros, depósitos
  climatizados, cámara fría, cuarto de aseo y la cubierta. Se marcan en la
  leyenda para que no se modele interior detallado.

- **S-13 — Ventanas cada 5–6 m en fachada.** No documentado. Ritmo regular de
  2.40 × 1.80 con antepecho 1.10 (Guía §3), alineado con la retícula.

## Pendientes

- Falta definir el mobiliario fijo en planta (estanterías del acervo): hoy los
  acervos se dibujan como volumen libre.
- La sección A-A corta por el núcleo; puede hacer falta una segunda sección B-B
  longitudinal cuando se cierre el programa de los pisos 2 y 3.
- El `.dxf` solo cubre la planta baja. Si CAD hace falta para el resto, se
  amplía `dxf_planta_baja()`.
- No se generó `.blend`: los planos son referencia 2D y el `.blend` del edificio
  se modelará aparte, con su propio script, siguiendo la convención del repo.
- Las elevaciones son esquemáticas (ritmo de huecos y alturas). El despiece de
  fachada depende del lenguaje arquitectónico, todavía sin definir.

## Trazabilidad

Fuentes usadas, sin inventar medidas exteriores:

- `Proyecto-Memoria-docs/Modelos3D/Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt`
  §1 escala, §3 puertas y ventanas, §4 muros y alturas, §5 circulación,
  §6 tipologías, §17 dimensiones generales.
- `Proyecto-Memoria-docs/General/Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt`
  §10.1 Biblioteca Central.
- `Proyecto-Memory/HANDOFF_CODEX.md` — dimensiones registradas de los blockouts
  ARC-LIB-005 a 009 y la regla de la compuerta.
