# Curare 60 W7 · Tren de 102 y 105 mm y hélice 12×7

El [montaje](../Curare_60_assembly.FCStd) y la [compra](../compras/compra.csv)
usan dos principales de **102 mm** con ruedas de **2,25″**, una nariz de
**105 mm** con rueda de **2″** y un tanque A.C. de **350 cc**. Son
longitudes objetivo de brida a eje. El juego de las fotos de 138/145 mm
cruza W4 y F2 al recogerse; no sirve como sustitución directa.

[Ensayo FreeCAD](comprobar.py) · [Cruces por posición](comparacion.csv) ·
[Variante con tanque de 350 cc](#soporte-bajo-y-tanque-de-350-cc) ·
[Despeje de hélice](#despeje-de-hélice) ·
[Plano Hybrid, hoja 1](../Curare_60_Hybrid_oz12676.pdf)

## Soporte bajo y tanque de 350 cc

**Propuesta de encaje: nariz de 105 mm de brida a eje, con rueda de 2″.**
Con los 145 mm de la foto, al cerrar sobre el soporte nuevo el eje va a
X = −23 en vez de −63: la rueda cruza F2 y el ataque del ala. Adelantar
40 mm el mecanismo para corregirlo hace que su caja atraviese F1. La
variante corta necesita otra pata o mecanismo. No está confirmada la
posibilidad de acortar o intercambiar la pata del anuncio.

[Detalle FreeCAD](soporte/Proa105.FCStd) · [Generador](proa.py) ·
[Holguras y contrastes](soporte/holguras.csv) · [Pruebas de pista](soporte/pista.csv) ·
[Tanques comerciales](../compras/README.md#tanques-para-el-55ax)

| Recogido, mirando desde abajo | Desplegado |
|---|---|
| ![Tanque celeste sobre la bandeja y tren recogido entre F1 y F2](recogido105.png) | ![Soporte y tren extendido](extendido105.png) |

En [OpenSCAD](../Curare_60_assembly.scad), elegir `vista="soporte"` y mover
`giro_nariz` entre 0 y 90°. El mismo movimiento está disponible en
`avion` y `fuselaje`. `suelo` usa la variante adaptada por defecto.
En el detalle FreeCAD se pueden activar ambos refuerzos y el silenciador.

### Por qué rozaba la pata

La abertura inferior anterior de 54 × 19 mm sólo daba paso a la rueda.
En el [montaje de referencia](Referencia.FCStd) la pata Ø5 quedaba a
8,375 mm del fondo en reposo. Al girar alrededor del extremo de la
pata dibujada (−176; 0; −3,22)
aparece el primer cruce muestreado con `FondoProa` a **8°** (2,294 mm³)
y el de la rueda a **10°** (1,984 mm³). Si se usa X = −188,15 del
alzado a la misma altura, la pata ya cruza a **7°**. El obstáculo era el fondo,
no la tapa superior del motor. El pasador transversal no estaba modelado.

El nuevo `FondoAbierto` conecta el paso del mecanismo y el de la rueda.
En coordenadas de montaje (mm), desde X = −195 hasta −149 se une al
calado del escape; luego deja 25 mm de ancho hasta −117, 17 hasta −100
y 29 hasta −33. El eje provisional **Ø4 × 24 mm** atraviesa pasos Ø4,2
en la horquilla y la rueda; quedan 0,1 mm radiales. La horquilla de
24 mm deja 2,5 mm por lado en la zona de 29 mm.

![Eje naranja y paso por el fondo a 3°, rueda oculta](paso_eje.png)

Para repetir la inspección usar `vista="soporte"`, `giro_nariz=3` y
`mostrar_rueda_nariz=false`. En el ensayo de interferencias la rueda
está siempre presente.

### Montaje entre F1 y F2

- **Tanque A.C. de 350 cc con tapón glow.** Se orientó la caja de 137 × 52 ×
  65 mm (largo, ancho, alto) con el frente en X = −164. El [manual O.S.,
  pág. 2](https://www.os-engines.co.jp/english/line_up/engine/air/aircraft/img/manual/15612.pdf)
  pide igualar la altura del centro del tanque y del carburador. En el
  [55AX de lado](../motor/ax55.py) ese centro está en Z = 52,09. Con la
  bandeja 5 mm más baja y dos tiras de espuma de 2,06 mm comprimidas, el
  fondo del tanque queda en Z = 19,59. La referencia es el fuselaje nivelado.
- **Acceso.** Quedan 2,42 mm por lado frente a los refuerzos y 5,60 mm hasta
  F2a. Con la cúpula retirada, el paso vertical del tanque y una reserva
  delantera de Ø22 × 16 para el tapón deja al menos 2,20 mm ante el marco.
  El tapón queda a 19,74 mm de F1b. Confirmar el largo real con racores,
  salida de tubos, orientación de la toma y del venteo y sujeción del tanque.
  No se perforó F1 para las mangueras.
- **Bandeja.** Se recorta el soporte de la hoja 3 a 171 × 54 × 3, conservando
  su ventana. Las pestañas originales se sustituyen por dos regletas de
  166 × 5 de largo y alto, ajustadas a la curva interior de los refuerzos.
  Abajo, dos carriles de 43 × 9 × 33 dejan 22 mm entre caras. No se recortan
  F1 ni F2. La abertura escalonada del fondo se une al calado del escape y
  se ensancha a 29 mm para la horquilla. **La rueda recogida sobresale
  12,6 mm** respecto al fondo exterior proyectado en X = −63.
- **Retráctil.** Brida en Z = −18,47 y pivote supuesto en (−176; 0; −10,47).
  Radio de giro 113, eje desplegado en Z = −123,47. Se prueba una caja de
  74 × 21 × 28 con canal inferior de 16 de ancho y brida de 41 × 40 × 2.
  De la foto de nariz se toman los 74 de largo, los 24 de horquilla y la
  rueda Ø50,8; los demás detalles son hipótesis. La caja queda a 3,70 de
  F1b y a 3,73 del silenciador. Falta medir el pivote, la carcasa y sus
  tornillos, la salida del mando de dirección y el espacio para cables.

### Recorrido y despeje

Se comprobaron contra los sólidos del montaje la pata Ø11, los dos brazos
de la horquilla con su puente, el eje y la rueda de 16 de ancho, centrada y sin
girar la dirección. En **91 posiciones sin carga** (0–90°, cada 1°) no
se detectaron cruces. Mínimos en mm: pata–canal 2,50; horquilla–fondo
2,50; eje–fondo 2,50; pata–fondo 3,00; rueda–tanque 4,66;
rueda–fondo 4,89; rueda–F2a 7,88. Los casos
`extendido_` simulan compresión sólo con la pata desplegada; `contraste`
documenta los descartes y otras cajas de tanque. El CSV recoge vecinos a
menos de 10 mm y deja vacía la distancia si no hay ninguno.

![En pista con 102 mm en las alas, 105 en nariz y hélice 12×7](pista105.png)

| Principales / nariz | Morro sin carga | Libre 12×7 | Todas −10 | Sólo nariz −10 | Sólo nariz −20 |
|---|---:|---:|---:|---:|---:|
| 102 / 105 mm | +1,65° | 51,3 mm | 41,3 mm | 37,0 mm | 22,7 mm |
| 100 / 105 mm | +2,03° | 52,1 mm | 42,1 mm | 37,8 mm | 23,5 mm |

El cálculo usa el pivote nuevo y ruedas principales de 2,25″. Las carreras
son supuestas. El detalle es de presentación: falta confirmar el eje y su retención,
el mecanismo real, comprobar la resistencia del fondo abierto, de la
bandeja y sus apoyos al aterrizaje. No usar estas mallas como piezas de carga.

Para regenerar desde `60-size/` con FreeCAD y sesión gráfica, indicar una
carpeta de salida inexistente:

```sh
python3 tren/proa.py Curare_60_assembly.FCStd /ruta/nueva/soporte
```

## Cotas de las dos fotos

En adelante, las comparaciones de las fotos y del alzado usan el
[CAD anterior](Referencia.FCStd), con la bandeja y el fondo originales.

Las líneas rojas miden **desde la brida hasta el centro del eje de rueda**.
El pivote de retracción se encuentra más arriba en la principal. Para comparar
se hace coincidir la referencia de la brida con el plano inferior de la madera,
sin calces ni corrección por espesor de brida. Las alturas de las dos placas
son distintas: Z ≈ −8,79 en el ala y +19,53 en nariz, en el fuselaje.

- **Principal:** 138 desde la brida, 28 de alto de caja y 41 de ancho total.
  En la placa inclinada del ala se prolonga la cara inferior hasta X = 123,5,
  Y = 257,6 locales. Se suponen 20 de desplazamiento del centro del neumático
  hacia la raíz y un pivote a 7, 8 o 9 por encima de la brida. Con 8, la pata
  proyecta 146 desde el pivote y la rueda recogida queda en Y ≈ 111,6, sobre
  W4. La pata Ø11 también cruza W4. Con **100 o 102 desde la brida**, disco
  de 2,25″ × 16 mm y pata pasan las 19 posiciones para las tres alturas
  de pivote. Falta comprobar la piel, el mecanismo, el eje y su retención.
- **Nariz:** 145 desde la brida; cuerpo de 74 de largo. Con pivote en
  X = −188,08, a 0 u 8 sobre la brida, la rueda de 2″ cierra en X = −43,08
  o −35,08: **20 o 28 más atrás** que la reserva. Cruza F2 y el espacio
  del depósito. Bajar la brida 26 en el segundo caso evita el depósito
  pero no F2. Como contraste, con 118 de brida a eje, pivote a 8 y brida
  bajada 30,75, la rueda sola pasa, pero la horquilla de 24 cruza el fondo
  a 10°. Esa posición requeriría rediseñar el soporte y la cajera.

Los casos `brida_` del CSV corresponden a este estudio. Los siguientes
apartados conservan como comparación las hipótesis previas de giro sin
desplazamiento lateral.

## Principales

![Disco de 2,75 pulgadas en el centro del CAD; en rojo el cruce con W4 y su refuerzo](principal.png)

Las cotas siguientes están en mm, en la semiala derecha antes del diedro.
X crece hacia la cola, Y hacia la punta. Las estaciones de los pivotes son
lecturas aproximadas del dibujo, no cotas del fabricante.

- **Placa de 44 × 41, agujeros Ø3,2 a 36 × 33.** La planta a escala da unos
  44 × 41 y 36 × 32,8 entre ejes. Tomando X = 123,5 e Y = 253 para el centro
  y los 36 paralelos a la cuerda, los cuatro pasos completos caen en el
  contrachapado de 3 mm. No se deduce de esto la resistencia de los anclajes.
  La boca de la ranura de la [placa original](../ala/placas_tren.svg) debe
  mirar a W5; el agujero de aligeramiento queda entre W6 y W7. Se corrigió
  el sentido de montaje y se ajustó el reverso del refuerzo W7.
- **Mecanismo.** Desde la prolongación del plano inferior de la placa hasta el
  techo de la muesca de W6 hay 26,90 en X = 123,5; a X = 114 y 132 hay
  25,76 y 19,10. La altura total anunciada de 28 no dice cuánto sobresale
  por encima del plano de apoyo. Hace falta el perfil del cuerpo que entra
  en la ranura, con su motor, la salida de cables y el pivote.
- **Rueda.** El CAD anterior reservaba Ø50,8 × 16 en X = 123,5, Y = 143, Z = −3.
  Entre las caras de W4 y W5 hay 73 (Y = 113,5…186,5). Un disco de Ø69,85
  en ese centro llega a Y = 108,075: entra **5,425 mm** en la zona de W4.
  Para quedar íntegro entre esas caras tendría que centrarse entre 148,425
  y 151,575. En Y = 150 sólo quedan **1,575 mm por lado** en planta.
- **Recorrido anterior.** Ensayando 130 y 138 como radios hipotéticos con
  pivote en Y ≈ 257,6, ambos casos cruzan W4 y su refuerzo. Al mover el
  pivote hasta 280 o 288 para centrar la rueda en Y = 150, el disco cruza
  el larguero inferior a 5° y 10° desde recogido, y una pata recta Ø11
  cruza la placa al desplegar. Las dos vainas W7 quedan libres en estas
  muestras. La cota lateral de 41 del conjunto no es el ancho del neumático.

**Referencia sin desfase lateral:** Ø2,25″ (57,15), ancho 16 y unos **110 mm
de proyección desde el pivote** en las principales. Con pivote Y = 257,6 el centro queda
en Y = 147,6. El disco y la pata ideal Ø11 no cruzan la estructura en las
19 posiciones ensayadas. Con la misma rueda, 100 mm cruza W5 y 116, 130
y 138 mm cruzan W4. Aunque 115 mm pasa, el disco queda a sólo unos 0,3 mm
de W4 a 3° de abrir (comprobación local a pasos de 1°). Preferir **108–110 mm**
efectivos para presentar el tren.

### Referencias comerciales

- [Patas amortiguadas](https://www.aliexpress.us/item/3256809326984681.html)
  ([ficha en español](https://es.aliexpress.com/item/1005009513299433.html)):
  se anuncian para 3–4 kg, con alturas de 70–170 mm y orificios de 4/5/6 mm.
  No consta que una misma pata sea regulable en todo ese intervalo. Pedir la
  distancia del pivote al eje **una vez instalada**, el desplazamiento de la
  rueda respecto de la pata y la carrera. El orificio superior no identifica
  el diámetro del eje de la rueda.
- [Retráctil eléctrico de 200 mm](https://www.aliexpress.us/item/3256803525197948.html)
  ([ficha en español](https://es.aliexpress.com/item/1005003711512700.html)):
  anunciado para 4–6 kg. En las fotos de un
  [juego comparable](https://www.zyhobby.com/products/electric-servoless-retracts-landing-gears-anti-vibration-with-wheels-200mm-for-4-6kg-rc-plane)
  se ve una tuerca en la rueda principal. No confirma el eje ni la posibilidad
  de sustituir las patas del kit enlazado. Verificar con el vendedor el pasador
  del mecanismo, el diámetro y largo útil del eje, el ancho del cubo y la
  retención. No trasladar la carga anunciada del kit a una combinación de piezas.

## Proa

![Hipótesis de radio 138 mm: cruce de la rueda con F2 y el fondo. Depósito en azul](delantera.png)

- **Ø2″ = 50,8** coincide con la rueda prevista. La abertura inferior es de
  54 × 19 y la superior del soporte de unos 64,4 × 30, con esquinas
  redondeadas. Los **24 mm de horquilla** exceden el ancho inferior en 5 mm
  si atraviesan ese plano; no se atribuye ese ancho al neumático.
- Del alzado se estiman 125 de pivote a eje: X ≈ −188,15 hasta −63,12.
  Con el mismo pivote, si las cotas 138 o 145 fueran radios efectivos,
  el centro quedaría unos 13 o 20 mm más atrás. En ambos ensayos hay
  interferencia con el fondo y F2. Aun con 125 aparece un pequeño roce
  con el fondo a 10°. Recentrar la rueda de radio de giro 145 lleva el
  pivote a X = −208,12, por delante de la zona de montaje prevista.
- Una caja de **74 × 21 × 28** colocada íntegramente encima del plano
  inferior del soporte (X inicial −196,8; Z = 19,53) invade soporte y
  reserva de depósito. Es una envolvente de prueba; se desconoce la
  distribución real por encima y por debajo de la brida. Confirmar también
  patrón de tornillos, sentido de plegado y mando de dirección.

## Despeje de hélice

![Vista con 138 y 145 mm desde las bridas y 12×7, unos 40 mm libres](bridas.png)

La [ficha del O.S. MAX-55AX 15612](https://www.os-engines.co.jp/english/line_up/engine/air/aircraft/catalog/15612.htm)
y el [manual, p. 1, «Propellers»](https://www.os-engines.co.jp/english/line_up/engine/air/aircraft/img/manual/15612.pdf)
dan **12×7–8 y 13×6–7** como punto de partida para vuelo deportivo.
Se seleccionó la **12×7** (Ø304,8 mm, paso 177,8 mm). El paso no modifica
el radio nominal del disco. Se ensaya con principales de 2,25″ y nariz de 2″.

| Brida–eje, principales / nariz | Inclinación sin comprimir | Libre sin comprimir | Sólo nariz −10 mm | Sólo nariz −20 mm |
|---|---:|---:|---:|---:|
| Fotos: 138 / 145 | 4,59° abajo | 40,1 mm | 26,4 mm | 12,7 mm |
| Prueba: 102 / 145 | 1,95° arriba | 53,5 mm | 39,8 mm | 26,1 mm |
| Prueba: 100 / 145 | 2,31° arriba | 54,3 mm | 40,6 mm | 26,8 mm |

La diferencia de altura de las placas supera los 7 mm de diferencia entre
patas. El morro baja con las dos longitudes originales. Acortar las principales
mejora el despeje; no resuelve la retracción de nariz.

### Comparación con el alzado

![Referencia anterior del alzado con hélice 12×7 y sin compresión](suelo.png)

Caso `alzado`: ruedas de 2,25″ y 2″, principales a 110 mm de pivote a eje,
tren delantero desplegado según la hoja 1. Sin compresión, el morro sube
2,21° respecto de la referencia del fuselaje y el centro del plato queda
a 198,85 mm del suelo. Despeje mínimo del disco en mm, sobre pista plana:

| Compresión supuesta | 11″ | 12″ | 13″ |
|---|---:|---:|---:|
| Ninguna | 59,2 | 46,5 | 33,8 |
| 10 mm en las tres patas | 49,2 | 36,5 | 23,8 |
| 10 mm sólo en nariz | 45,4 | 32,7 | 20,0 |
| 15 mm sólo en nariz | 38,5 | 25,8 | 13,1 |
| 20 mm sólo en nariz | 31,5 | 18,9 | 6,2 |

El plato está unos 126 mm por delante del eje de nariz. Si sólo cede la pata
delantera, el cambio de inclinación hace perder casi 14 mm por cada 10 mm de
compresión. Son escenarios geométricos, no carreras medidas del producto.

**Dos referencias distintas en la hoja 1.** La línea de la pata extendida va
de (221,95; 832,82) a (221,95; 957,75) desde la esquina superior izquierda.
En el montaje son Z = +7,07 y −117,86. Un giro puro de 90° dejaría el eje
recogido a +7,07, unos 10,2 mm por encima de la rueda dibujada. Así invade
la reserva de depósito y roza el fondo durante el giro (`proa_arco_alzado`).
En cambio, el ensayo anterior partía de Z = −3,22 y radio 125: eje extendido
a −128,22. Este segundo caso (`giro_125`) daría 60,7 mm libres con 12″ sin
compresión. Para elegir hélice se usa el menor de ambos despejes. Hace falta
medir la posición del eje desplegado y recogido respecto a la brida real.

En [OpenSCAD](../Curare_60_assembly.scad), elegir `vista="suelo"` y proyección
ortogonal. `referencia_tren="bridas"` usa las dos fotos; cambiar
`brida_principal_mm` de 138 a 102 para comparar. `referencia_tren="alzado"`
recupera la hipótesis anterior. El [cálculo FreeCAD](despeje.py) obtiene el
plano tangente inferior a las tres ruedas y proyecta sobre su normal el disco
en la cara del plato, con la incidencia y desviación del motor. Comprueba la
cota contra la circunferencia CAD. [Resultados de los 45 casos](despeje.csv).
Se idealizan las ruedas verticales y rígidas. Quedan por medir el avance del
disco respecto del plato, la deformación de los neumáticos y la altura bajo
carga; no se incluyen flexión de palas, baches ni pasto.

## Alcance del ensayo

Se usan sólidos FreeCAD y rotaciones de 0° a 90° en pasos de 5°. Los discos
usan **16 mm de ancho supuesto**. La horquilla se aproxima adicionalmente
con una caja de 32 × 24 × 7. El CSV informa intersecciones superiores a
0,001 mm³ por componente y ángulo. Los valores son de esas envolventes,
no volúmenes de madera a retirar. No es un barrido continuo ni se han
simulado los mecanismos completos, pieles, cables, flexión o amortiguación.
Falta la capacidad de carga del fabricante para el peso real del modelo.

Para reproducirlo desde `60-size/` con el Python de FreeCAD y un CSV nuevo:

```sh
python3 tren/comprobar.py tren/Referencia.FCStd /ruta/nueva/comparacion.csv
python3 tren/despeje.py tren/Referencia.FCStd /ruta/nueva/despeje.csv
```
