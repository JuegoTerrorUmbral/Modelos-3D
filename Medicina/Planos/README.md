# FACULTAD DE MEDICINA — Planos de diseño

Planos de **referencia para modelar**, no planos legales. Sirven para levantar
el edificio en Blender y trasladarlo a Unreal con las medidas correctas.

Todo en **metros**. `1 m = 1 unidad Blender = 100 Unreal Units`.
Blender: Metric, Unit Scale 1.0.

Dimensiones exteriores tomadas de **Guia 17 · Definitivo 10.7**. No se inventó ninguna medida
exterior.

## Envolvente

| Concepto | Valor |
|---|---|
| Planta | **75.00 × 50.00 m** |
| Niveles sobre rasante | 5 |
| Sótanos | 1 |
| Altura de piso | 4.60 m |
| Altura sobre rasante | **23.00 m** |
| Retícula estructural | 7.50 × 6.25 m |
| Muro exterior / interior | 0.30 / 0.15 m |

## Archivos

| Lámina | Contenido |
|---|---|
| `S1` | SOTANO  ·  Nivel -4.60 |
| `N0` | PLANTA BAJA  ·  Nivel +0.00 |
| `N1` | PISO 1  ·  Nivel +4.60 |
| `N2` | PISO 2  ·  Nivel +9.20 |
| `N3` | PISO 3  ·  Nivel +13.80 |
| `N4` | PISO 4  ·  Nivel +18.40 |
| `NT_Techo` | Plano de techo |
| `SEC_A-A` | Sección vertical |
| `ELE_Sur_Principal` | Elevación principal |
| `ELE_Este_Lateral` | Elevación lateral |

Cada lámina existe en `.svg` (editable y acotado), `.pdf` (revisión) y `.png`
(vista previa). Además `N0_PlantaBaja.dxf` para CAD, `DIMENSIONES.md` con la
tabla completa de medidas y este README.

## Cómo regenerarlos

```
python medicina_planos.py
python ../../_PlanosLib/convertir.py .
```

El motor de dibujo está en `Modelos-3D/_PlanosLib/`. La **distribución** de
este edificio vive solo en `medicina_planos.py`: no hay plantas genéricas copiadas entre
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

- **S-01 — Retícula 7.50 × 6.25 m.** No hay retícula documentada. Se
  eligió el reparto más regular dentro del rango 5–8 m que fija la Guía §4.
- **S-02 — Altura de piso 4.60 m.** La Guía §17 pide 22–25 m; 5 × 4.60 = 23.00 m.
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
- **S-09 — Anfiteatro en sótano.** No está documentado dónde va; se situó en el sótano por control de acceso y temperatura.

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
