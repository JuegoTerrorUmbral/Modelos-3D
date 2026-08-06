# Planos de diseño del campus — índice

Planos arquitectónicos de **referencia para modelar**, no planos legales.
Sirven para levantar cada edificio en Blender y trasladarlo a Unreal con las
medidas correctas.

Todo en **metros**. `1 m = 1 unidad Blender = 100 Unreal Units`.
Blender: Metric, Unit Scale 1.0.

## Edificios

| Edificio | Planta | Niveles | Altura | Láminas |
|---|---:|---:|---:|---:|
| [Biblioteca Central](../Biblioteca/Planos/) | 55 × 45 | 4 + 2 sót. | 18.00 | 10 |
| [Estudios Generales](../Generales/Planos/) | 70 × 45 | 4 + 1 sót. | 20.00 | 9 |
| [Educación](../Educacion/Planos/) | 50 × 35 | 4 | 16.00 | 8 |
| [Mantenimiento](../Mantenimiento/Planos/) | 40 × 25 | 1 | 7.00 | 5 |
| [Ingeniería](../Ingenieria/Planos/) | 85 × 60 | 4 | 18.00 | 8 |
| [Ciencias](../Ciencias/Planos/) | 75 × 55 | 4 | 20.00 | 8 |
| [Medicina](../Medicina/Planos/) | 75 × 50 | 5 + 1 sót. | 23.00 | 10 |
| [Psicología](../Psicologia/Planos/) | 45 × 35 | 3 | 12.00 | 7 |
| [Informática](../Informatica/Planos/) | 55 × 40 | 4 + 1 sót. | 16.00 | 9 |
| [Artes](../Artes/Planos/) | 60 × 45 | 3 | 15.00 | 7 |
| [Auditorio Central](../AuditorioCentral/Planos/) | 45 × 40 | 2 | 14.00 | 6 |
| [Historia](../Historia/Planos/) | 50 × 40 | 3 | 13.50 | 7 |
| [Derecho y Administración](../Derecho/Planos/) | 55 × 40 | 4 | 16.00 | 8 |
| [Soda](../Soda/Planos/) | 35 × 25 | 1 | 4.50 | 5 |
| [Gimnasio + Piscina](../Gimnasio/Planos/) | 65 × 45 / 40 × 25 | 1 | 12.00 / 9.00 | 7 |
| [Residencias (bloque tipo)](../Residencias/Planos/) | 55 × 18 | 5 | 17.50 | 9 |
| [Rectoría](../Rectoria/Planos/) | 50 × 40 | 4 + 2 sót. | 18.00 + torre 40 | 10 |
| [Centro Cultural](../CentroCultural/Planos/) | 30 × 20 | 2 | 9.00 | 6 |

**139 láminas** en total, cada una en SVG acotado, PDF y PNG, más 18 DXF de
planta baja, 18 `DIMENSIONES.md` y 18 `README.md`.

Todas las dimensiones exteriores salen de la **Guía §17** y el programa
interior de **Definitivo §10.x**. Ninguna medida exterior fue inventada.

## Qué contiene cada carpeta `<Edificio>/Planos/`

- Una lámina por nivel: sótanos, planta baja, cada piso superior.
- `NT_Techo` — plano de techo.
- `SEC_A-A` — sección vertical acotada por niveles.
- `ELE_Sur_Principal` y `ELE_Este_Lateral` — elevaciones.
- `N0_PlantaBaja.dxf` — planta baja para CAD.
- `DIMENSIONES.md` — tabla completa de medidas con su fuente.
- `README.md` — supuestos de diseño y pendientes.
- `<edificio>_planos.py` — el programa que genera todo.

## Herramientas

| Archivo | Función |
|---|---|
| `planos_lib.py` | Primitivas SVG en metros: muros, puertas con arco de barrido, ventanas, escaleras, ascensores, cotas, retícula, norte, escala gráfica, cajetín. Escritor DXF R12. Cada primitiva además **anota su medida real** en `Plano.reg`. |
| `edificio.py` | Motor declarativo: cada edificio describe sus bandas y salas; el motor resuelve muros, puertas hacia el pasillo, ventanas, cotas y láminas derivadas. |
| `convertir.py` | SVG → PDF y PNG con Chrome headless (no hace falta Inkscape). |
| `convertir_todo.py` | Lo mismo para todas las carpetas `Planos`. |
| `documentar.py` | Genera `README.md` y `DIMENSIONES.md` leyendo el propio programa de cada edificio, para que la documentación no pueda desviarse del dibujo. |
| `blender_modelo.py` | Levanta la geometría 3D leyendo `Plano.reg`: losas, muros con sus huecos, vidrios, escaleras, fosos de ascensor, pretiles y casetas de cubierta. |
| `modelar.py` | Orquesta el modelado: recorre los edificios, guarda un `.blend` por volumen, exporta un FBX por nivel, verifica el resultado y escribe `MODELO.md`. |

## Del plano al modelo

El `.blend` **no transcribe** el plano: vuelve a ejecutar el programa que lo
dibuja y lee el registro métrico que deja cada lámina. La misma llamada
`p.muro_h(24.00, 32.00, 18.80, 0.15)` que pinta el muro en el SVG produce la
caja en Blender. No hay una segunda fuente de medidas que pueda desviarse.

Cada edificio deja en su carpeta:

- `SM_Building_<Activo>_A.blend` — un objeto por nivel, transformadas aplicadas.
- `SM_Building_<Activo>_<Nivel>_A.fbx` — un FBX por nivel (Guía §26).
- `SM_Building_<Activo>_A.py` — el script que lo reproduce.
- `MODELO.md` — niveles, criterios, supuestos, verificación y avisos.

## Regenerar todo

```
for /d %e in (..\*) do python %e\Planos\*_planos.py
python convertir_todo.py
python documentar.py
blender --background --python modelar.py -- todos
```

## Núcleo de circulación vertical

Mide **9.80 × (fondo de la crujía)** y no es un número redondo por gusto: es lo
que suman una escalera principal de dos tramos de 2.20 m (cajón de 4.60 m) y
dos ascensores de 2.00 m en fila.

La escalera va en **dos tramos con descanso** porque un tramo recto para 4.50 m
de altura de piso necesita 7.80 m de desarrollo y ninguna crujía del campus
tiene ese fondo. El cajón se dimensiona desde la altura de piso con los valores
de la Guía §5 —huella 0.30, contrahuella 0.17, descanso 2.20— y no al revés.

No hay escalera de servicio: una segunda escalera reglamentaria pediría 3.20 m
más de ancho. Antes se dibujaba en un cajón de 1.70 × 3.40 m, donde solo cabía
con 0.18 m de huella.

## Convención importante

El **ancho** de cada sala es su medida oficial cuando la documentación la da.
El **fondo** lo fija la banda en la que está. Donde el documento define ambas
dimensiones y son críticas —invernadero 25 × 18, cancha 40 × 20, graderías
40 × 10, escenario 18 × 12, vaso de piscina 25 × 12.50— la banda se ajustó para
que ambas coincidan. En el resto, el fondo es el de la crujía y así queda
anotado en cada `DIMENSIONES.md`.
