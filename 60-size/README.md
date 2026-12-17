# Curare 60 Hybrid · O.S. MAX-55AX

El Curare 60 Hybrid es una variante independiente de **1625,6 mm de envergadura
y 1441,45 mm de longitud** (64″ × 56¾″), con semialas desmontables, tren
triciclo retráctil y capó impreso en dos mitades. Se basa en el
[plano de seis hojas](Curare_60_Hybrid_oz12676.pdf) publicado por
[Outerzone, oz12676](https://outerzone.co.uk/plan_details.asp?ID=12676).

![Montaje de presentación en OpenSCAD](vista_montaje.png)

| Para | Archivos |
|---|---|
| Explorar el montaje | [FreeCAD](Curare_60_assembly.FCStd) · [OpenSCAD](Curare_60_assembly.scad) · [Ala en FreeCAD](Curare_60_Hybrid.FCStd) |
| Preparar la madera | [DXF por plancha y guía de empalmes](laser_dxf/README.md) · [Listones, secciones y largos](compras/listones.csv) |
| Probar el armado a escala 1:1 | [Proyecto Bambu Studio P1S](bambustudio/Curare_60_P1S_1a1.3mf) · [Mapa de planchas](bambustudio/README.md) |
| Comprar materiales y equipo | [Guía de compra](compras/README.md) · [Lista de compra](compras/compra.csv) |

El CAD permite comprobar encastres, accesos y desmontaje. Las posiciones del
equipo son propuestas. Quedan por definir los revestimientos, las bisagras y
los mandos, y por ensayar la resistencia de las fijaciones.

## Equipo planeado

| Función | Selección |
|---|---|
| Motor y escape | [O.S. MAX-55AX con E-3071](motor/README.md), hélice 12×7 y cono de referencia de 57,15 mm |
| Bancada | [Peak Model 46AX/55AX antivibratoria](motor/README.md#bancada-antivibratoria-peak-model-46ax55ax)|
| Combustible | [Tanque A.C. de 350 cc](compras/README.md#tanques-para-el-55ax) |
| Tren retráctil | [Principales de 102 mm y delantero orientable de 105 mm](tren/README.md#soporte-bajo-y-tanque-de-350-cc), ruedas de 2,25″ y 2″ respectivamente |
| Alerones | 2 × Corona DS239HV, uno por semiala |
| Flaps | 2 × Corona DS843MG, uno por semiala |
| Acelerador | 1 × Corona CS238MG |
| Dirección y profundidad | 2 × Corona DS329MG: uno para el timón y otro común a los dos elevadores |
| Controladora | SpeedyBee F405 WING MINI con PDB, placas y extensor USB |
| Receptor | RadioMaster XR1-2400 ExpressLRS, 2,4 GHz |
| Batería de radio | Gens Ace RX LiPo 2S1P 2400 mAh, JST-SYP (GEA2S2400RXJS) |

**Alimentación prevista:** batería a la PDB, receptor a 5 V y los siete servos
a 6 V regulados. Comprobar el consumo conjunto antes de definir el cableado.

## Montaje y revisión del 55AX

El motor va con la culata a estribor, el escape abajo y el eje orientado
**3° hacia abajo y 2° a la derecha**. El centro del plato está en
X = −313,84; Y = 0; Z = 50,87 mm, según el alzado y la planta de la hoja 1.

| Capó montado | Acceso de mantenimiento |
|---|---|
| ![Instalación del capó de dos piezas, motor y escape](motor/proa.png) | ![Tapa retirada, aguja en verde y ejes de las llaves en naranja](motor/servicio.png) |

Para acceder al motor, quitar los cuatro tornillos de la [mitad naranja](motor/despiece.png)
y retirarla hacia la culata. La mitad azul queda sujeta por tres tornillos.
En el CAD, una inclinación de **18,3°** permite pasar la llave junto al escape
para acceder a los dos prensores inferiores.

**Antes de perforar F1**, presentar el motor, la bancada y el escape reales.
Con los 7 mm supuestos de calce comprimido quedan apenas 0,385 mm entre el
cárter y los brazos. Revisar también la franja de 1,29 mm bajo F1.

| Componente | Piezas próximas | Separación estática en el CAD |
|---|---|---|
| MAX-55AX | Capó de servicio, mitad izquierda | 1,55 y 4,17 mm |
| E-3071 | Capó de servicio, costado D, F1a, F1b y fondo abierto | 6,33; 2,13; 3,27; 3,61 y 3,12 mm |

[Detalles del capó](motor/README.md#capó-impreso-desmontable) ·
[STL izquierdo](impresion/CapoIzquierdo.stl) · [STL de servicio](impresion/CapoServicio.stl) ·
[Tabla de interferencias](interferencias.csv)

## Fuselaje y piezas para láser

La hoja 1 define el ala, la proa y el estabilizador. De la hoja 3 se toman
los costados con desviación del motor y la cubierta con listones triangulares.
Las hojas 2 y 4 corresponden a otras configuraciones de fuselaje y cola.

Los SVG son plantillas nominales a escala 1:1 en mm. Los [DXF por plancha](laser_dxf/README.md)
agrupan los cortes por material y espesor. Aplicar la compensación del ancho
de corte en el CAM después de probar un retal.

| Pieza | Detalle constructivo |
|---|---|
| [Costados I y D](fuselaje/costados.svg) | Balsa de 5 mm. En el SVG, izquierdo arriba y derecho abajo. Alinear los calados del [capó I](motor/calados/CapoI.svg) y [capó D](motor/calados/CapoD.svg) por las ranuras de F1. Rojo: límite delantero. Azul: alojamientos **ciegos**. En D, abrir también el paso del escape. |
| [Cuadernas y bandeja](fuselaje/cuadernas.svg) | Hoja 5, contrachapado de 3 mm. Cortar dos F1, dos F2, una F3 y la bandeja de seis ventanas. **Omitir F0** con el capó impreso. |
| [F4 enteriza](fuselaje/F4.svg) | Cortar una en lugar de la F4 de la hoja 5. Ajustar la U de la deriva, los cuatro pasos de 5 × 5 mm y las [cajeras de los costados](fuselaje/asientos.md#armado-de-la-cola-sin-dorso) antes de encolar. |
| [Poste y patín de cola](fuselaje/Talon.svg) | Balsa de 10 mm, veta longitudinal en cada pieza. Biselar el poste por el lado del timón. |
| [Refuerzos de proa](fuselaje/refuerzos.svg) | Contrachapado de 3 mm. Rebaje de bancada sólo a la izquierda. Usar la [bandeja baja](motor/calados/BandejaBaja.svg) en lugar del soporte delantero de la hoja 3. |
| [Fondo abierto](motor/calados/FondoAbierto.svg) | En la vista en planta, retirar la unión de los calados de escape (rojo) y tren (azul). Comprobar el ajuste sobre el fondo inclinado. |
| [Placas del tren principal](ala/placas_tren.svg) | Dos de contrachapado de 3 mm. Orientar la ranura hacia W5 y el aligeramiento circular hacia W7. |

Presentar en seco los [encastres](encastres.csv) de F2, la bandeja y el tren.
La ranura superior inclinada queda a **0,63 mm del canto**. En el
[paso del eje de nariz](tren/paso_eje.png), la separación mínima al fondo
fue de **2,5 mm** en las [posiciones ensayadas](tren/soporte/holguras.csv).

## Costillas y montaje del ala

Las **22 costillas W y 14 S** de la hoja 6 caben enteras en
[cinco tablas de balsa de 900 × 80 × 2 mm](compras/reparto_costillas.csv),
con la veta paralela a la cuerda. Las tablas de [ala](ala/costillas.csv) y
[estabilizador](empenaje/costillas.csv) indican las dimensiones del perfil
sin piel ni bordes añadidos. Para el estabilizador usar la variante `p1`.

- Cada semiala lleva once costillas, de [W3](ala/W3.svg) a [W13](ala/perfiles.svg).
  El centro de W3 queda a 37,5 mm de la junta y hay 75 mm entre estaciones.
  Los calados del tren en W5 y W6 van en el intradós.
- **Diedro:** apoyar un panel y elevar el otro **75 mm** desde la mesa hasta
  el intradós junto a W13, a 788,5 mm de la junta. Con el avión nivelado son
  2,729° por intradós y 2,055° por eje de cuerda. La cota de 75 mm se aplica
  una sola vez, no a cada panel.
- En el [estabilizador](empenaje/README.md), contrastar las muescas de
  5,934 mm con el listón nominal de 6,5 mm antes de cortar.

### Unión de semialas

Las [dos bayonetas de carbono](ala/bayoneta_larga.md) llegan hasta W7 y
entran **342 mm en cada semiala**. Con el ala nivelada, sus ejes son paralelos
a Y y están a Z = 5 mm. [Detalle en FreeCAD](ala/Bayonetas_W7.FCStd).

![Despiece de las raíces, tubos y retención](ala/union.png)

| Posición | Carbono extraíble Øext/int × largo | Vaina por semiala Øext/int × largo | Paso en balsa y raíz |
|---|---|---|---|
| X = 65 mm | 12/10 × 684 mm | 14/12,2 × 342,5 mm | Ø14,3 mm |
| X = 174 mm | 8/6 × 684 mm | 10/8,2 × 342,5 mm | Ø10,3 mm |

![Vainas fijas y refuerzos de W3, W4 y W7, lado derecho](ala/vainas.png)

En celeste se ven las [vainas de vidrio/epoxi](compras/README.md#vainas-y-refuerzos-en-argentina);
en marrón, los refuerzos de abedul; en amarillo, el epoxi entre vaina y
madera. La guía y los topes naranjas son impresos.

1. Usar los [perfiles adaptados W3–W7](perfiles_union.svg) en lugar de los
   nominales. Cortar dos juegos en balsa de 2 mm y dos raíces en contrachapado
   de 3 mm. Las raíces llevan los diámetros finales.
2. Cortar los [seis refuerzos](refuerzos_union.svg) en abedul de 1,5 mm.
   Pegarlos en la cara de W3, W4 y W7 que mira hacia la raíz. En el reverso
   de W7, ajustar el asiento del tren y los biseles de larguero.
3. **Los círculos de Ø2 en balsa y refuerzos son pilotos.** Presentar el
   diedro y terminar los pasos a Ø14,3 y Ø10,3 en la dirección de las vainas.
   Comprobar que ambas bayonetas deslizan a la vez.
4. Imprimir dos unidades de cada pieza a escala 1:1: [guía doble](impresion/GuiaDoble.stl),
   [tope de Ø12](impresion/Tope12.stl) y [tope de Ø8](impresion/Tope8.stl).
   La guía fija 109 mm entre centros. Probar el ajuste y pegar las vainas
   a cada panel sin pegar el carbono ni cerrar la junta.

Para separar las semialas, sacar el ala del fuselaje, desconectar los servos
y retirar los dos M3 × 12 y el puente superior. Deslizar los paneles hacia
afuera y retirar los tubos. Las vainas, guías y topes quedan en cada panel.

Los cálculos de [flexión de los tubos](fem/README.md) y [rigidez de las costillas](fem/apoyos/README.md)
corresponden a la unión de 232 mm hasta W4. Falta validar el reparto de
cargas y la resistencia de la unión de 684 mm hasta W7.

### Fijación del ala al fuselaje

![Tornillos con arandelas extraídos por el intradós](ala/fijacion.png)

**Fijación trasera:** dos tornillos de nailon M4 × 25, paso 0,7, uno por
semiala. Los M3 del puente superior sólo mantienen unidas las semialas.

- Situar los M4 en X = 275,38 e Y = ±12 mm, normales al ala nivelada.
  Alinear los pasos Ø4,5 de las lengüetas, el [taco laminado de 16 × 44 × 10 mm](laser_dxf/README.md#laminados-de-3-mm)
  y F8A/B. Reservar Ø11 en la piel inferior para acceder a las arandelas Ø9/4,3 × 0,8.
- Encolar F8A, B y C desde abajo. Las orejas de 12 × 9 mm atraviesan el
  refuerzo interior y entran en el costado sin salir al exterior. Presentar
  el puente a 1° de incidencia antes de cerrar el fuselaje.
- Fijar las tuercas cuadradas de 7 × 7 × 3,2 mm en los vaciados de
  7,2 × 7,2 mm de F8C, sobre F8B. Pegar el taco al receptor dejando libre
  la cara que apoya sobre las dos lengüetas.

![Tetones y soportes delante de W3](ala/tetones.png)

**Fijación delantera:** dos tetones de haya Ø6 × 80 mm a Y = ±18,25 y
Z = 0,655 mm, desde X = −29 hasta 51 mm.

- La [plantilla de fijación](fijacion_ala.svg) incluye F8A/B/C, las lengüetas
  y cuatro capas de 3 mm por soporte. Voltear las piezas del lado izquierdo
  y ajustar los biseles contra W3 y los bordes después de laminar.
- Taladrar Ø6,1 en los soportes y el borde de ataque. Pegar los tetones al
  ala y abrir Ø6,4 en ambas capas de F2 siguiendo el eje de cada tetón,
  no la normal de la cuaderna inclinada. Mantener el orificio central de Ø8.

**Desmontaje:** retirar ambos M4 y bajar el borde de salida mientras se
desplaza el ala hacia la cola. Girar solamente alrededor de los tetones
produce interferencia con los costados. Comprobar el recorrido en seco:
el ensayo en CAD cubre posiciones discretas sin revestimiento.

## Consultar el montaje en OpenSCAD

Abrir `Curare_60_assembly.scad` junto a `mallas/`, `motor/` y `tren/soporte/`.
En el personalizador, elegir `vista` y pulsar **F5**.

| Vista | Qué revisar |
|---|---|
| `avion`, `fuselaje`, `centro` | Conjunto, cuadernas y raíces. Ocultar costados, cubierta o dorso para ver el interior. |
| `motor`, `bancada`, `proa`, `servicio` | Mover `extraer_tapa` y activar `mostrar_accesos` para ver la aguja y las llaves de la bancada. |
| `suelo`, `soporte` | [Despeje de la hélice](tren/README.md#despeje-de-hélice), depósito y tren delantero. Mover `giro_nariz` de 0 a 90°. |
| `cabina`, `cola`, `talon`, `encastre_F4` | [Unión del capó con la cúpula](fuselaje/cabina_oblicua.png), [poste y patín](fuselaje/asientos.md#poste-y-patín-de-cola). Desactivar `mostrar_varillas_F4` y mover `levantar_deriva` para ver los cuatro pasos. |
| `union`, `larga`, `vainas` | En `union`, usar `separacion = 0` para cerrar la junta o `360` para liberar los tubos. En `vainas`, alternar `mostrar_refuerzos_ala`. |
| `tetones`, `fijacion` | Anclajes delantero y trasero. Usar `extraer_M4 = 30` para ver los tornillos y arandelas fuera del ala. |

## Regenerar y verificar el modelo

Desde `60-size/`, con Python de FreeCAD 1.1, PySide6, sesión gráfica y un
directorio de salida nuevo o vacío:

```sh
python3 ensamblar.py /ruta/nueva
python3 verificar.py /ruta/nueva/Curare_60_assembly.FCStd --desmontaje --servicio /ruta/nueva/motor
mkdir /ruta/nueva/tren
python3 tren/proa.py /ruta/nueva/Curare_60_assembly.FCStd /ruta/nueva/tren/soporte
cp Curare_60_assembly.scad /ruta/nueva/
mkdir /ruta/nueva/ala
python3 ala/estudio_largo.py /ruta/nueva/Curare_60_assembly.FCStd /ruta/nueva/ala/Bayonetas_W7.FCStd
```

El FCStd del conjunto es autónomo. El origen está en el frente de W3, con
X hacia la cola, +Y a estribor y Z hacia arriba. El ala y el estabilizador
tienen 1° de incidencia.

El [verificador](verificar.py) busca interferencias estáticas mayores que
0,001 mm³. `--desmontaje` comprueba F4, la cola sin dorso, el timón a ±40°,
la extracción de la cúpula, el centro alar y el tren principal. `--servicio`
genera la tabla de extracción del capó y las guías de herramienta.

<details>
<summary>Generar el ala y los refuerzos de proa por separado</summary>

```sh
python3 ala/generar.py /ruta/nueva/Ala.FCStd --tabla /ruta/nueva/costillas.csv
python3 fuselaje/generar.py /ruta/nueva/Refuerzos.FCStd
```

El ala aislada incluye las costillas, la unión desmontable y la fijación.
El [despiece de proa](fuselaje/Refuerzos_Hybrid_60.FCStd) reproduce el
[recorte de la hoja 3](fuselaje/refuerzos_proa_1a1.pdf) con los dos refuerzos
de 638,88 × 118,64 mm y el soporte original de 189,98 × 67,75 mm.

</details>
