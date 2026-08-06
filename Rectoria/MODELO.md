# RECTORIA — modelo 3D

Envolvente arquitectonica generada desde `Planos/rectoria_planos.py`.

| Nivel | Lamina | Cota | Altura | Envolvente | Cajas | Caras |
|---|---|---:|---:|---:|---:|---:|
| `S2` | SOTANO 2 | -9.00 | 4.50 | 30.00 × 24.00 | 42 | 252 |
| `S1` | SOTANO 1 | -4.50 | 4.50 | 40.00 × 32.00 | 57 | 342 |
| `N0` | PLANTA BAJA | +0.00 | 4.50 | 50.00 × 40.00 | 181 | 1086 |
| `N1` | PISO 1 | +4.50 | 4.50 | 50.00 × 40.00 | 184 | 1104 |
| `N2` | PISO 2 | +9.00 | 4.50 | 50.00 × 40.00 | 181 | 1086 |
| `N3` | PISO 3 | +13.50 | 4.50 | 50.00 × 40.00 | 184 | 1104 |
| `NT` | CUBIERTA | +18.00 | 0.00 | 50.00 × 40.00 | 24 | 144 |

Archivo: `SM_Building_Rectorate_A.blend` · un FBX por nivel (`SM_Building_Rectorate_<nivel>_A.fbx`).

## Como se construye

El modelo no transcribe los planos: vuelve a ejecutar el programa que
los dibuja y lee el registro metrico de cada lamina (`Plano.reg`).
Cada `muro_h`, `muro_v`, `puerta`, `ventana`, `escalera` y `ascensor`
del plano se convierte en la caja correspondiente. Si un muro cambia en
el plano, cambia en el `.blend` sin tocar nada mas.

## Criterios

| Elemento | Medida | Fuente |
|---|---:|---|
| Losa | 0.30 m | Guia §4 (0.20–0.40) |
| Muro exterior | 0.30 m | Guia §4 |
| Muro interior | 0.15 m | Guia §4 |
| Puerta simple | 1.20 × 2.40 | Guia §3 |
| Puerta doble de acceso | 2.20 × 2.80 | Guia §3 |
| Puerta de emergencia | 1.10 × 2.40 | Guia §3 |
| Ventana | 2.40 × 1.80, antepecho 1.10 | Guia §3 |
| Pretil de cubierta | 1.10 m | Guia §5 (baranda) |
| Huella | 0.30 m | Guia §5 |

## Supuestos de diseno

- **Orientacion.** El modelo conserva los ejes del plano: +X al este,
  +Y al norte, +Z arriba. La fachada principal mira al sur (−Y), que es
  donde los planos situan el acceso. La Guia §20 recomienda «frente =
  +X», pero girar cada edificio romperia la correspondencia con su
  plano y con el norte comun del campus; §20 tambien pide «mantener la
  misma orientacion en todos los activos», y eso si se cumple. En
  Unreal basta un yaw de −90° si se quiere el frente en +X.
- **Pivote** en (0, 0, 0): esquina suroeste al nivel de la planta baja
  (Guia §20, «Edificio: esquina de referencia al nivel del suelo»).
- **Envolvente.** El muro exterior se aloja dentro de la linea acotada,
  no centrado en ella, para que la dimension exterior sea exactamente
  la de la Guia §17 y la cara interior caiga en I0 = 0.30 como usan los
  propios planos.
- **Escaleras.** Van en dos tramos con descanso, y el plano ya trae el
  reparto exacto: el modelo no deduce nada, coloca los peldanos. El
  cajon lo dimensiona la altura de piso con los valores de la Guia §5
  (huella 0.30, contrahuella 0.17, descanso 2.20), no al reves; un
  tramo recto para 4.50 m necesitaria 7.80 m de desarrollo y ningun
  nucleo tiene ese fondo. Cada tramo queda anotado abajo con su medida
  real.
- **Sin escalera de servicio.** Una segunda escalera reglamentaria pide
  3.20 m de ancho mas, que el nucleo no tiene. Antes se dibujaba en un
  cajon de 1.70 × 3.40 m, donde solo cabia con 0.18 m de huella: eso no
  es una escalera. La principal y los ascensores conectan todos los
  niveles.
- **Casa de maquinas.** El plano de techo la anota en sus notas pero
  solo la Biblioteca la dibuja; en el resto se deduce del nucleo del
  ultimo piso, con 0.60 m de margen.
- **Ascensores.** Foso de 0.15 m con hueco de puerta de 1.10 × 2.20 al
  sur. Sin cabina: es un activo aparte.
- **Sin columnas.** Los planos dibujan la reticula estructural como
  ejes, no como pilares; anadirlos seria inventar geometria que el
  plano no define.
- **Sin hojas de puerta ni mobiliario.** Son activos propios ya
  registrados (`SM_Door_*`, `SM_Desk_*`); aqui solo va el hueco.

## Colision

**Complex as Simple.** Toda la malla son cajas alineadas a los ejes, asi
que la colision compleja es barata y exacta. No se generan `UCX_`: un
casco convexo por nivel cerraria puertas y ventanas, que es justo lo que
la Guia §23 prohibe («colisiones que cierren huecos importantes»). §23
esta escrita para mobiliario; ahi los `UCX_` siguen siendo la regla.

## Materiales

`M_Concrete_Campus` (losas, muro exterior, escaleras, pretil),
`M_Wall_Campus` (tabiqueria y fosos) y `M_Glass_Campus` (ventanas).
Compartidos por todo el campus, como pide la Guia §22.

## UV

Proyeccion de caja con **1 m = 1 unidad de UV**: densidad de texel
constante en todo el campus, sin deformacion ni islas superpuestas
(Guia §21). El lightmap lo genera Unreal al importar.

## Verificacion

Se comprueba sobre la geometria, no sobre la intencion: que en el centro
de cada sala jugable haya 1.60 m libres, y que cada puerta del plano
este realmente abierta a 1.00 m de altura.

Sin fallos: todas las salas jugables y todas las puertas del plano
pasan la comprobacion.

## Notas por nivel

- `S2` — ESC. PRINCIPAL 2.20: 26 contrahuellas de 0.173, huella 0.300, tramo de 2.20 m de ancho
- `S1` — ESC. PRINCIPAL 2.20: 26 contrahuellas de 0.173, huella 0.300, tramo de 2.20 m de ancho
- `N0` — ESC. PRINCIPAL 2.20: 26 contrahuellas de 0.173, huella 0.300, tramo de 2.20 m de ancho
- `N1` — ESC. PRINCIPAL 2.20: 26 contrahuellas de 0.173, huella 0.300, tramo de 2.20 m de ancho
- `N2` — ESC. PRINCIPAL 2.20: 26 contrahuellas de 0.173, huella 0.300, tramo de 2.20 m de ancho
- `N3` — ESC. PRINCIPAL 2.20: 26 contrahuellas de 0.173, huella 0.300, tramo de 2.20 m de ancho
- `NT` — casa de maquinas 10.40 x 7.30 sobre el nucleo
- `NT` — torre de 40.00 m: 10.00 x 10.00 m de +18.00 a +40.00 (fondo supuesto)
