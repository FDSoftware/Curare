# Curare 60 Hybrid · O.S. MAX-55AX

[Montaje en FreeCAD](Curare_60_assembly.FCStd) ·
[Montaje en OpenSCAD](Curare_60_assembly.scad) ·
[Proyecto Bambu Studio P1S 1:1](bambustudio/Curare_60_P1S_1a1.3mf) ·
[Prueba de armado y mapa de planchas](bambustudio/README.md) ·
[Plano de seis hojas](Curare_60_Hybrid_oz12676.pdf) ·
[Ala en FreeCAD](Curare_60_Hybrid.FCStd) ·
[Guía de compra](compras/README.md) · [Lista para el pedido](compras/compra.csv) ·
[Listones, secciones y largos](compras/listones.csv)

Variante independiente basada en el PDF adjunto: **64″ de envergadura
(1625,6 mm) y 56¾″ de longitud (1441,45 mm)** según el cajetín. Es el
redibujo Hybrid de autor no identificado, publicado por
[Outerzone, oz12676](https://outerzone.co.uk/plan_details.asp?ID=12676).
SHA-256 del adjunto: `5298329c10cd2dd7b7f42e398f283cb055d5cc55716e3797df23d2c78798dd95`.

## Montaje y revisión del 55AX

![Montaje de presentación en OpenSCAD](vista_montaje.png)

Abrir `Curare_60_assembly.scad` con `mallas/`, `motor/` y `tren/soporte/` a su lado. En el
personalizador elegir `vista` y pulsar **F5**. `avion` muestra el conjunto;
`fuselaje` permite quitar costados y cubierta para inspeccionar las cuadernas;
`centro` encuadra las raíces y el tren recogido; `motor` aísla el grupo motor
y `bancada` muestra el soporte antivibratorio Peak Model.
`suelo` muestra el [despeje de la hélice 12×7 seleccionada](tren/README.md#despeje-de-hélice).
Por defecto usa el tren de 102/105 mm, ruedas de 2,25″ y 2″ y compresión
regulable. `referencia_tren="bridas"` recupera las patas comerciales de 138/145 mm.
`soporte` muestra la [nariz de 105 mm y tanque A.C. 350](tren/README.md#soporte-bajo-y-tanque-de-350-cc).
Mover `giro_nariz` de 0 a 90° también en `avion` y `fuselaje`.
`proa` muestra el [capó impreso](motor/README.md#capó-impreso-desmontable):
`extraer_tapa` desplaza sólo la mitad derecha. `servicio` la retira y
`mostrar_accesos` muestra la aguja y las llaves de la bancada.
`cabina` muestra de perfil la [transición del capó a la cúpula](fuselaje/cabina_oblicua.png)
y `cola` el asiento de la deriva. Desactivar `mostrar_dorso` para ver el armazón.
`talon` muestra de perfil el [poste y el patín de balsa](fuselaje/asientos.md#poste-y-patín-de-cola)
sin el estabilizador, para ver el cierre de los costados y la luz del timón.
En `encastre_F4`, desactivar `mostrar_varillas_F4` y mover `levantar_deriva`
para ver los cuatro pasos y la [unión sin dorso](fuselaje/asientos.md#armado-de-la-cola-sin-dorso).
`union`
permite separar los paneles con el deslizador `separacion` (mm por lado).
`tetones` y `fijacion` aíslan las dos zonas de sujeción del ala.
`larga` muestra las bayonetas hasta W7 con el ala nivelada. Todas las
vistas usan las mismas piezas del montaje de 684 mm.

| Capó montado | Mantenimiento sin quitar el lado izquierdo |
|---|---|
| ![Instalación del capó de dos piezas, motor y escape](motor/proa.png) | ![Tapa retirada, aguja en verde y ejes de las llaves en naranja](motor/servicio.png) |

La [mitad naranja](motor/despiece.png) sale hacia la culata con cuatro
tornillos. La azul queda sujeta por otros tres. Para los dos prensores
inferiores se ensayó una llave inclinada **18,3°** para salvar el escape.
Verificar el encastre de la herramienta en la bancada real.

El [modelo del 55AX](motor/README.md) toma las cotas del manual de O.S.
El plato se registró con el dorso del cono del alzado y la planta de la
hoja 1, a **X = −313,84; Y = 0; Z = 50,87 mm**. Culata a estribor,
escape abajo, 3° abajo y 2° a la derecha. La [bancada Peak Model 46AX/55AX](motor/README.md#bancada-antivibratoria-peak-model-46ax55ax)
se presenta con los datos del anuncio y **7 mm supuestos de calce comprimido**.
Confirmar esa altura, el centrado y el largo real antes de perforar F1.
El cono de 57,15 mm es una referencia. Para imprimir una unidad de cada
mitad usar los STL [izquierdo](impresion/CapoIzquierdo.stl) y
[de servicio](impresion/CapoServicio.stl), orientados para la cama.

| Componente | Piezas del montaje | Separación en el CAD |
|---|---|---|
| MAX-55AX | Capó de servicio, mitad izquierda | 1,55 y 4,17 mm |
| E-3071 | Capó de servicio, costado D, F1a, F1b y fondo abierto | 6,33; 2,13; 3,27; 3,61 y 3,12 mm |

El [control de proa](interferencias.csv) incluye la nueva tapa. El refuerzo
derecho queda a 4,10 mm del silenciador. Consultar las [adaptaciones de
los costados, bandeja y fondo](#fuselaje-y-piezas-para-láser). Omitir F0
en la versión impresa.
Se calcularon intersecciones de sólidos en FreeCAD, antes de triangular.
Se incluyen pares cuyas cajas delimitadoras se acercan a menos de 10 mm
por eje. Las orejas apoyan en los calces y prensores; quedan 0,385 mm entre
la envolvente del cárter y los brazos en esta hipótesis.
Los decimales del CSV son del cálculo, no precisión del montaje. Presentar
el plato, la bancada y el escape reales antes de cortar. Revisar la franja
de 1,29 mm bajo F1. Este control
estático no incluye hélice, vibraciones, dilatación ni recorridos de mandos o tren.

La estructura incluye 22 costillas W, 14 [costillas S](empenaje/README.md),
largueros, bordes, puntas, flaps, alerones, elevadores, deriva y timón.
Se representan los siete servos, la electrónica, el depósito y el tren como
reservas de espacio. Las posiciones de equipo son propuestas. Cubierta,
cabina, mandos y remates son envolventes; faltan pieles, bisagras y los
ensayos de carga de las fijaciones.

**[Tren triciclo](tren/README.md).** El conjunto lleva principales de 102 mm,
nariz de 105 mm y depósito de 350 cc. El juego de 138/145 mm queda como
contraste. La ranura de cada placa del tren abre hacia W5 y
el aligeramiento circular queda hacia W7, como en la planta de la hoja 1.
En el [paso del eje de nariz](tren/paso_eje.png) quedan **2,5 mm al
fondo** en la posición más próxima ensayada. El [ensayo del tren](tren/soporte/holguras.csv)
incluye 91 posiciones y tres compresiones adicionales con la pata desplegada.

Para reproducirlo con el Python de FreeCAD 1.1, PySide6 y sesión gráfica,
desde `60-size/`, usar un directorio nuevo o vacío:

```sh
python3 ensamblar.py /ruta/nueva
python3 verificar.py /ruta/nueva/Curare_60_assembly.FCStd --desmontaje --servicio /ruta/nueva/motor
mkdir /ruta/nueva/tren
python3 tren/proa.py /ruta/nueva/Curare_60_assembly.FCStd /ruta/nueva/tren/soporte
cp Curare_60_assembly.scad /ruta/nueva/
mkdir /ruta/nueva/ala
python3 ala/estudio_largo.py /ruta/nueva/Curare_60_assembly.FCStd /ruta/nueva/ala/Bayonetas_W7.FCStd
```

El [verificador](verificar.py) reabre el archivo, aplica las posiciones
globales, comprueba el perfil de la cabina, la junta y el espesor de los costados junto a la bandeja
y busca volúmenes comunes mayores que 0,001 mm³ entre todos los pares de
piezas sólidas en posición estática.
`--desmontaje` ensaya la entrada de las cuatro varillas en F4, el armado de la cola sin dorso,
el giro del timón entre −40° y +40° cada 5°,
ocho posiciones de extracción vertical de la cúpula,
siete posiciones del centro alar y el recorrido de
ambos trenes principales a pasos de 5°. `--servicio` genera la tabla de
extracción y las guías de herramienta de OpenSCAD.

El FCStd del conjunto es autónomo. `Curare_60_Hybrid.FCStd` sigue siendo
el estudio del ala sola. En el conjunto se conserva X hacia la cola, +Y a
estribor y Z arriba, con el origen en el frente de W3 del alzado; el ala y
el estabilizador se presentan con su incidencia de 1°.

## Qué hoja usar

| Hoja | Contenido y decisión de esta variante |
|---|---|
| 1 | Planta y vista frontal del ala, secciones A–A/B–B/C–C, proa y estabilizador. Base de estaciones alares. |
| 2 | Segunda disposición del fuselaje y empenaje; cotejar con la hoja 1 antes de elegir piezas de la cubierta. |
| 3 | Costados de balsa de 5 mm para cubierta con listones triangulares; opciones con y sin desviación lateral del motor. Se toma para el primer estudio la versión **3° abajo / 2° a la derecha**. El recorte enlazado conserva los dos refuerzos de contrachapado ligero de 3 mm y el soporte delantero del tren, sin reescalar. La abertura de bancada se indica sólo a la izquierda. |
| 4 | Alternativa de cubierta en chapa con sus propios refuerzos. No combinar con los de la hoja 3. |
| 5 | Piezas del centro alar W21/WC1/WC2 y otra opción de costado sin desviación. Referencia para rediseñar la junta central. |
| 6 | Despiece de costillas W y S agrupado por espesor. Fuente de los perfiles, independiente de las distancias entre líneas de la planta. |

El motor elegido es el **O.S. MAX-55AX**. El dibujo muestra la instalación
y un cono de 2¼″ (57,15 mm); el cajetín especifica la clase de motores, no
el patrón de taladros del 55AX. Para la bancada se cotejarán las orejas,
el plato de hélice y la salida del escape con el motor real.

## Fuselaje y piezas para láser

Los trazos de referencia están en milímetros, 1:1, sin compensación de
ancho de corte. Son plantillas nominales para ajustar, no un anidado de
producción. El montaje parte de estos contornos y aplica los ajustes de
[proa](motor/ajuste.py) y [encastres](fuselaje/encajes.py) en 3D.

| Archivo | Material y procedencia |
|---|---|
| [Costados I y D](fuselaje/costados.svg) | Balsa 5 mm, hoja 3 con desviación. I arriba, D abajo. Se separaron las dos opciones de ranura de F1 y se aplicó el acortamiento frontal «CUT OFF» de la hoja 1 al derecho. Largos 1272,06 y 1270,01 mm. |
| [Cuadernas y bandeja](fuselaje/cuadernas.svg) | Álamo 3 mm, hoja 5. Usar F1 × 2, F2 × 2, F3 y bandeja de seis ventanas. **Omitir F0 y sustituir F4 por la [enteriza](fuselaje/F4.svg).** Las láminas dobles repiten el primer contorno; las ventanas usan una plantilla común reflejada y desplazada. |
| [Refuerzos y soporte del tren delantero](fuselaje/refuerzos.svg) | Contrachapado ligero 3 mm, hoja 3. Rebaje de bancada sólo en I. |
| [Placas del tren principal](ala/placas_tren.svg) | Abedul 3 mm, hoja 5. Dos copias del perfil con el paso de la pata. |

**Adaptaciones 1:1 separadas de los perfiles nominales:**

- [F4 enteriza](fuselaje/F4.svg): cortar **una sola** en álamo de 3 mm en
  lugar de la F4 de `cuadernas.svg`. Incluye la U de la deriva y cuatro
  pasos de 5 × 5 mm. [Ajustar los pasos y las cajeras interiores de los costados](fuselaje/asientos.md#armado-de-la-cola-sin-dorso)
  antes de encolar.
- [Poste y patín de cola](fuselaje/Talon.svg): un perfil de cada uno en
  balsa de 10 mm. Orientar la veta a lo largo de **cada pieza** y biselar el
  poste por el lado del timón después del corte.
- [Capó I](motor/calados/CapoI.svg) y [capó D](motor/calados/CapoD.svg):
  superponer a cada costado por las ranuras de F1. Rojo: nuevo límite
  delantero; azul: centros y diámetro de alojamientos **ciegos** para los
  casquillos, no atravesar la balsa. En D aplicar además el calado del escape.
- [Bandeja baja](motor/calados/BandejaBaja.svg): sustituye sólo el soporte
  del tren de la hoja 3. Conserva la ventana original y elimina las pestañas.
- [Fondo abierto](motor/calados/FondoAbierto.svg): proyección en planta.
  Retirar la unión de rojo (escape) y azul (tren) dentro del contorno gris.
  Es una guía de trazado en el montaje, no el desarrollo de la chapa inclinada.

Se unieron segmentos coincidentes y se cerraron las interrupciones de
trazo del PDF con rectas. Los 49 contornos de costados y cuadernas se
comprobaron cerrados, sin autointersecciones ni solapes entre piezas en
cada SVG. La ranura superior inclinada queda a unos **0,63 mm del canto**.

En 3D se dio forma a los laterales según la planta, manteniendo el espesor
transversal, sin calcular el desarrollo elástico. La [tabla de encastres](encastres.csv)
mide el volumen común de cuadernas, bandeja y soporte con costados y refuerzos.
Se ajustaron los alojamientos de F2 en costados y refuerzos, la bandeja
(0,03 mm por canto, ranuras de 15,1 × 3,1 mm), el apoyo del tren, la cajera
de rueda y los encuentros de la cubierta. Presentar en seco antes de trasladar
los rebajes a los planos de corte. F2 conserva el orificio central de Ø8 mm;
los dos pasos nuevos de Ø6,4 se taladran en el montaje. En el estabilizador, contrastar las muescas
de 5,934 mm con el listón nominal de 6,5 mm antes de cortar.

### Despiece de proa

El [FreeCAD de proa](fuselaje/Refuerzos_Hybrid_60.FCStd) conserva las tres
piezas sueltas en la disposición del [recorte 1:1 de la hoja 3](fuselaje/refuerzos_proa_1a1.pdf).
Son extrusiones editables de **contrachapado ligero de 3 mm**. Los dos refuerzos
miden **638,88 × 118,64 mm** de envolvente; el izquierdo incorpora el rebaje
abierto de bancada y el derecho conserva su canto. El soporte del tren mide
**189,98 × 67,75 mm**. No son tres rectángulos de corte: los contornos y
las ventanas están en los [perfiles vectoriales](fuselaje/refuerzos.svg).
Para reproducirlos: `python3 fuselaje/generar.py /ruta/nueva/Refuerzos.FCStd`
desde `60-size/`, con el Python de FreeCAD.

## Costillas y montaje del ala

La [tabla de costillas W](ala/costillas.csv) da la cantidad para las dos
semialas y las dimensiones del perfil **antes de inclinar la pieza**. Las del
estabilizador están en [la tabla S](empenaje/costillas.csv). El largo es el
del contorno de madera: no incluye la piel, los bordes añadidos ni el rótulo.
Para las 22 W y las 14 S de la opción de la hoja 1 se reservaron **cinco
tablas de balsa de 900 × 80 × 2 mm**. El [reparto por tabla](compras/reparto_costillas.csv)
conserva la veta paralela a la cuerda y deja margen entre piezas. No incluye
las pieles ni la segunda versión del estabilizador.
Los perfiles [W3](ala/W3.svg) y [W4–W13](ala/perfiles.svg) conservan las
curvas de la hoja 6 y las muescas; W5 y W6 tienen el calado del tren en el
intradós. Se cerró con una recta el tramo de unos 6 mm que el rótulo
interrumpe en cada perfil; en W5 se unificaron además dos extremos separados
0,079 mm. Son contornos nominales, sin compensación de herramienta.

Cada semiala tiene once costillas de balsa de 2 mm, W3 a W13. En la hoja 1,
los centros de W3 quedan a 37,5 mm de la junta y hay 75 mm entre estaciones.
X crece hacia la cola; la abscisa cero es el frente de W3. Para el diedro,
la vista frontal muestra **un panel apoyado y el otro levantado 75 mm**,
desde la mesa hasta el intradós junto a W13. No son 75 mm por panel con el
avión nivelado. El dibujo rotula 5° redondeados; se priorizó la cota de banco
de 75 mm a 788,5 mm de la junta: 5,458° entre intradoses y **2,729° por
panel respecto de la mesa** al centrar el modelo. Como la línea media en el
panel apoyado baja unos 0,674° hacia la punta, el eje de cuerda sube
**2,055° por semiala** en el montaje simétrico.

Para regenerar el ala sola y las medidas con el Python de FreeCAD en sesión gráfica:
`python3 ala/generar.py /ruta/nueva/Ala.FCStd --tabla /ruta/nueva/costillas.csv`.
El FCStd del ala contiene las costillas, la unión desmontable y la fijación
con su receptor de referencia. Los listones, las puntas y el tren se ven en el montaje completo.

### Unión de semialas

**[Bayonetas continuas de 684 mm hasta W7](ala/bayoneta_larga.md)** ·
[Detalle en FreeCAD](ala/Bayonetas_W7.FCStd). Cada tubo entra **342 mm por
semiala**. Las placas interiores de abedul refuerzan W3, W4 y W7 en ambos lados.

El [FEM de los tubos](fem/README.md) y la [comparación de rigidez de las
costillas](fem/apoyos/README.md) corresponden al [ala anterior de 232 mm](fem/Ala_W4.FCStd).
El nuevo reparto de cargas entre W3 y W7 todavía no se ha calculado.

![Despiece de las raíces, tubos y retención](ala/union.png)

En OpenSCAD elegir `vista = "union"`: `separacion = 0` para ver la junta
cerrada, `360` para ver ambos tubos libres. Desactivar `mostrar_vainas` para
ver el carbono. El despiece aísla las raíces y W3–W7. En el modelo del ala
nivelada los tubos son rectos y paralelos a Y, a **Z = 5 mm**.

| Posición | Carbono extraíble Øext/int × largo | Vaina por semiala Øext/int × largo | Paso en balsa y raíz |
|---|---|---|---|
| X = 65 mm | 12/10 × 684 mm | 14/12,2 × 342,5 mm | Ø14,3 mm |
| X = 174 mm | 8/6 × 684 mm | 10/8,2 × 342,5 mm | Ø10,3 mm |

![Vainas fijas y refuerzos de W3, W4 y W7, lado derecho](ala/vainas.png)

En `vista = "vainas"` se retiran los tubos de carbono y se aísla la semiala
derecha. En celeste quedan las dos vainas de **vidrio/epoxi**, en marrón las
placas de abedul y en amarillo el epoxi entre vaina y madera. La guía y los
topes naranjas son las piezas impresas. `mostrar_refuerzos_ala` permite ver
la balsa detrás. Ver [opciones de compra en Argentina](compras/README.md#vainas-y-refuerzos-en-argentina).

- [Perfiles adaptados 1:1](perfiles_union.svg): cortar dos copias de W3 a W7
  en balsa de 2 mm **en lugar de** las nominales, y dos raíces en contrachapado
  de 3 mm. Separar materiales antes de cortar. La raíz lleva los diámetros
  finales y recibe los extremos de los largueros. Los perfiles originales
  y la tabla de costillas conservan sus dimensiones.
- [Refuerzos 1:1](refuerzos_union.svg): cortar **una vez** en abedul de 1,5 mm,
  sin compensación de corte en el SVG. Tablero de 300 × 110 mm; de arriba
  abajo W3, W4 y W7, dos por fila. Ataque a la izquierda y extradós arriba.
  Pegar en la cara que mira hacia la raíz. En W7 el SVG copia la cara de
  encolado; ajustar en el reverso el asiento del tren y los biseles de
  larguero según el [detalle W7](ala/Bayonetas_W7.FCStd).
- **Los círculos de Ø2 en balsa y refuerzos son pilotos.** Marcan el centro
  de cada paso en el plano medio de su pieza. Con el diedro presentado,
  terminar a Ø14,3 y Ø10,3 en la dirección de las vainas, paralela a Y.
  Comprobar que ambas bayonetas deslizan a la vez. Unir cada placa a la balsa
  y los largueros con adhesivo estructural compatible. Los 20 anillos
  `EpoxiW…` representan el relleno de los pasos de W3 a W7. La película de
  adhesivo en las caras y los filetes de unión a los largueros no se modelan.
  Fijar las vainas a su propio panel sin pegar el carbono ni cerrar la junta.
- **Imprimir dos de cada STL** a escala 100 % en mm: [guía doble](impresion/GuiaDoble.stl),
  [tope de Ø12](impresion/Tope12.stl) y [tope de Ø8](impresion/Tope8.stl).
  La guía registra las vainas a 109 mm entre centros. Los topes cierran el
  extremo exterior, tras W7. Probar primero una guía con las vainas reales:
  hay 0,15 mm radiales de juego en la guía, 0,10 entre tubo y vaina y
  0,50 mm en cada fondo con los tubos centrados.
- Con el ala fuera del fuselaje y los servos desconectados, quitar los dos
  M3 × 12 y el puente superior de 16 × 52 × 2,5 mm, deslizar las semialas
  hacia afuera y retirar los tubos. La guía, las vainas y los topes se
  quedan en cada panel. Los M3 entran en insertos de Ø5 × 8; no atraviesan
  el carbono. El CAD simplifica las roscas. Las dimensiones son una propuesta
  de encaje: faltan validar la transmisión de cargas a los largueros, refuerzos
  y resistencia de la unión antes de volar.

### Fijación del ala al fuselaje

![Tornillos con arandelas extraídos por el intradós](ala/fijacion.png)

La fijación adopta [los herrajes del 40](../40_size_freecad/montaje.py):
**dos tornillos de nailon M4 × 25, paso 0,7**, uno por semiala. Los M3 del
puente superior sólo mantienen unidas las semialas. En OpenSCAD, `fijacion`
y `extraer_M4 = 30` muestran cómo salen los M4 y sus arandelas. En FreeCAD
los grupos son `FijacionAla`, `ReceptorF8` y `HerrajesF8`.

- Ejes a X = 275,38 e Y = ±12 mm, normales al ala nivelada. Pasos Ø4,5
  en las lengüetas, el [taco laminado de 16 × 44 × 10](laser_dxf/README.md#laminados-de-3-mm) y F8A/B.
  Las lengüetas de abedul de 3 mm apoyan en la raíz, W3 y el borde de salida.
  Arandelas Ø9/4,3 × 0,8; reservar Ø11 de acceso en la futura piel inferior.
  La rosca se representa por el diámetro nominal.
- Encolar F8A, B y C en ese orden desde abajo. Las orejas de 12 × 9 mm
  atraviesan el refuerzo interior y entran en el costado sin salir al exterior.
  Presentar el puente antes de cerrar el fuselaje; transferir los cajeados
  desde el montaje a 1° de incidencia. Fijar las tuercas cuadradas de
  7 × 7 × 3,2 en los vaciados de 7,2 × 7,2 de F8C sobre F8B, sin contaminar
  la rosca. El tornillo sobrepasa la tuerca 2 mm. Pegar el taco al receptor,
  dejando libre su cara de contacto con las dos lengüetas.

![Tetones y soportes delante de W3](ala/tetones.png)

- Dos tetones de haya Ø6 × 80, a Y = ±18,25 y Z = 0,655 mm, de X = −29
  a 51 mm. Taladrar Ø6,1 en soporte y ataque; pegar los tetones al ala.
  Abrir Ø6,4 en las dos capas de F2 siguiendo los ejes de los tetones,
  no la normal de la cuaderna inclinada. Juego radial nominal de 0,20 mm.
- [Plantilla de abedul 3 mm, 1:1](fijacion_ala.svg), una copia de 192 × 203 mm
  sin compensación de corte. Arriba a la izquierda F8A/B/C y a la derecha
  las dos lengüetas. Abajo, por filas de izquierda a derecha, cuatro capas
  del soporte derecho y cuatro del izquierdo, de abajo arriba. Voltear
  las piezas de la izquierda del avión para formar la otra mano. Ajustar
  los biseles contra W3 y los bordes después de laminar. Los SVG nominales
  de fuselaje mantienen las formas originales.

**Desmontaje:** retirar ambos M4 y acompañar la bajada del borde de salida
con desplazamiento hacia la cola. Un giro puro de 1° alrededor de los
tetones interfiere con los costados. Se probaron posiciones discretas del
centro alar, con pivote X = −22,45 y Z = 0,655: 0,25°/0,5 mm, 0,5°/1 mm,
1°/2 mm, 1,5°/3 mm, 2°/4 mm y luego 2° con 8 y 12 mm hacia la cola
siguiendo el eje inclinado. No se detectaron cruces en esas muestras.
Presentar en seco; no se hizo un barrido continuo ni se incluyeron las pieles.

## Equipo que se conserva

| Función | Elección |
|---|---|
| Alerones | 2 × Corona DS239HV, uno por semiala |
| Flaps | 2 × Corona DS843MG, uno por semiala |
| Acelerador | 1 × Corona CS238MG |
| Dirección y profundidad | 2 × Corona DS329MG: uno para el timón y otro común a los dos elevadores |
| Controladora | SpeedyBee F405 WING MINI con PDB, placas y extensor USB |
| Receptor | RadioMaster XR1-2400 ExpressLRS, 2,4 GHz |
| Batería de radio | Gens Ace RX LiPo 2S1P 2400 mAh, JST-SYP (GEA2S2400RXJS) |

Se conservan los siete servos y la alimentación de la
[lista de esta variante](compras/compra.csv): batería a la
PDB, XR1 a 5 V y bus de servos a 6 V regulados. Las reservas del conjunto
permiten revisar la distribución antes de definir brazos, fijaciones y cableado.
