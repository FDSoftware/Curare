# Guía de compra y corte · Curare 40

1. **Comprar:** [compra.csv](tableros/compra.csv) reúne en **una sola lista** los servos, la controladora, el receptor, la batería, las planchas para láser y la madera para los listones. Los paneles encolados ya están contados por plancha comercial. Los macizos y demás brutos de taller se consultan aparte.
2. **Preparar cada hoja:** [preparacion.csv](tableros/preparacion.csv) da el stock base, cantidad, espesor terminado, dimensiones nominales del panel y rectángulo ocupado con márgenes. Una fila = un tablero. Para aprovechar retales se puede preparar sólo el rectángulo ocupado, respetando origen, veta y posición de las juntas.
3. **Cortar:** importar cada `tablero_*.svg` de [tableros/](tableros/) una sola vez, **1:1 en mm**, sin ajustar a página. [piezas.csv](tableros/piezas.csv) relaciona cada pieza y sus interiores con el archivo fuente, tablero, material, espesor comercial y terminado, posición y giro. `pieza_001`, etc., indica el índice desde 1 del exterior entre los elementos gráficos del original cuando éste no tiene ID. X/Y son la esquina superior izquierda de la caja ya orientada. No volver a cortar las fuentes.

## Servos que se piden junto con la madera

| Cant. | Mando | Modelo y ficha de compra | Caja publicada (mm) | Masa por unidad |
|---:|---|---|---|---:|
| 2 | Alerón izquierdo y derecho | [Corona DS239HV](https://www.hobbymotors.com.ar/store/corona/corona-ds239hv-7-4v-0-13sec-digital-slim-wing-servo-metal-gear-4-6kg-0-13sec-22g) | 30 × 10 × 34 | 22 g |
| 2 | Flap izquierdo y derecho | [Corona DS843MG](https://www.hobbymotors.com.ar/store/corona/servo-corona-ds843mg-digital-high-torque-micro-servo-4-8kg-0-10sec-8-5g) | 23 × 9 × 23 | 8,5 g |
| 1 | Acelerador del motor glow | [Corona CS238MG](https://www.hobbymotors.com.ar/store/corona/servo-corona-cs238mg-digital-metal-gear-4-6kg-0-14sec-22g-6v) | 29 × 13 × 30 | 22 g |
| 2 | Uno para dirección y uno para las dos mitades del elevador | [Corona DS329MG](https://www.hobbymotors.com.ar/store/corona/servo-corona-ds329mg-4-5kg-0-11sec-32g-6v) | 32,5 × 17 × 34,5 | 32 g |

**Total: 7 servos, 147 g** según las fichas, sin soportes ni varillas. Para un único bus, los cuatro modelos admiten **6,0 V regulados**. Los 7,4 V del DS239HV no son una tensión común. Las cotas de caja no dan la posición exacta de los tornillos; presentar las orejas con las unidades reales. Los brazos de alerón son de 21 dientes, los de flap de 15 y el de acelerador de 25; la ficha de dirección/elevador no especifica estriado.

Los soportes y transmisiones están descritos en [mandos del ala](../mandos/README.md) y [radio del fuselaje](../fuselaje/README.md). El EFLG330 seleccionado acciona la retracción eléctricamente, sin servo adicional.

## Controladora, receptor y batería

| Cant. | Modelo exacto | Dimensiones y masa de ficha |
|---:|---|---|
| 1 | [SpeedyBee F405 WING MINI completa](https://www.unmannedtechshop.co.uk/products/speedybee-f405-wing-mini-app-fixed-wing-flight-controller): controladora, placa de distribución (PDB), shields estándar y alternativo, extensor USB inalámbrico | Conjunto de placas: 37 × 26 × 14 mm; 19 g incluido el extensor ([manual del MINI](https://manuals.plus/speedybee/f405-mini-wing-manual)). |
| 1 | [RadioMaster XR1-2400](https://radiomasterrc.com/products/xr1-nano-multi-frequency-expresslrs-receiver?variant=46486320447680): RX Nano ExpressLRS con antena de 2,4 GHz | Placa: 20 × 13 × 3 mm; 1 g sin antena. |
| 1 | [Gens Ace RX LiPo 2S1P, 2400 mAh, 7,4 V, JST-SYP en HobbyMotors](https://www.hobbymotors.com.ar/store/gens-ace-2s1p-2400mah-7-4v-rx-jst-syp) | **88 × 29 × 17 mm; 94 g**. [Tolerancias publicadas por Gens Ace](https://genstattu.com/gens-ace-2400mah-2s-7-4v-rx-lipo-battery-pack-with-jst-syp-plug): ±5 × ±2 × ±2 mm y ±20 g. |

**Alimentación:** la LiPo tiene **7,4 V nominales y 8,4 V a plena carga**. Ambos valores entran en los **7–26 V** de la PDB del MINI, pero la tensión medida en su entrada debe mantenerse en **7,0 V o más bajo carga**, también al final del uso previsto. No conectar el pack directamente al XR1 ni a los servos: el receptor requiere **5 V** y el bus de servos **6 V regulados** (BEC del MINI: 5 V de fábrica, 6 V por puente).

**Corriente pendiente de verificar:** el BEC de servos del MINI está especificado para **4 A continuos y 5 A de pico**. Falta medir el consumo sostenido y los picos de los siete servos en movimiento simultáneo. La ficha del pack no publica corriente de descarga continua ni de pico para este SKU y menciona tanto JST-SYP como JR-3P. Identificar la salida y su polaridad en la unidad recibida; verificar la capacidad de corriente del pack, cable y conector y la caída de tensión hasta la PDB antes de habilitar el conjunto.

## Qué madera pedir y cómo prepararla

**Balsa de Aerostar:** tablas de **900 × 80 mm** (90 cm de largo por 8 cm de ancho), con la veta en el largo, y varillas comerciales de **500 mm**. Ver [catálogo de secciones y espesores](catalogo/README.md).

| Espesor terminado | Qué hacer antes del corte |
|---|---|
| 1,5 / 2 / 3 / 6 / 10 / 12 mm | Elegir plancha del mismo espesor y verificarla. |
| 2,5 mm | Separar stock de **3 mm** y calibrarlo a 2,5 para los nervios S5–S11. |
| 7 mm | Calibrar stock de **8 mm** a 7 para las tres diagonales V5. |
| 9 mm | Calibrar stock de **10 mm** a 9 para V2, V3 y V4. Reservar aparte el stock de 10 sin rebajar para V1. |

Marcar el espesor **terminado** sobre el retal y comprobarlo en varios puntos. La compra suma por espesor de origen; los SVG nunca mezclan espesores terminados.

Para este reparto, las planchas de balsa se piden por espesor comercial según `compra.csv`. La compra incluye una tabla adicional de 10 mm dedicada a NBD1: de ella salen siete láminas de 105 × 65 × 10 mm, con la veta a lo largo de 105 mm, apiladas por sus caras para obtener un bruto real de **105 × 65 × 70 mm**. La tabla no se comparte con el anidado ni se reclama como retal. De las tablas de 10 mm del lote, una se calibra a 9 mm; las demás se usan para las piezas previstas. Son cantidades de este anidado; si se modifica el diseño, usar las cantidades regeneradas de `compra.csv`.

**Paneles:** `_PANEL_2x80` indica *dos* tablas de 900 × 80 unidas **a canto**, fibra paralela y juntas a lo largo de X. El SVG representa el panel nominal de 900 × 160, no una plancha comercial de ese ancho. Rectificar sólo lo necesario, encolar plano, dejar curar y medir la superficie útil; el reparto reserva 2 mm de ancho por junta para rectificar. Tomar el origen en el canto exterior de la primera tabla. Comprobar que las piezas estrechas quedan en madera continua y que las juntas de los paños anchos son aptas para su montaje. No hay cortes de división automáticos. Los biseles de proa/cola ya previstos en el diseño son una operación distinta.

**Contrachapados:** el usuario confirmó **abedul de 3 mm a pedido en planchas de 920 × 600 mm**. Las dos almas completas se orientan con la veta exterior en la dirección de 920 mm; las demás piezas del mismo material y espesor comparten el anidado. En los otros espesores se conserva el formato de trabajo supuesto de 600 × 300 mm. No se sustituye el abedul por contrachapado sin especie indicada.

**Cuadernas de cola:** cortar una `GuiaRadioMedia` y una `GuiaRadioTrasera` con sus vaciados y pasos de mando. Marcar la cara de proa antes de ajustar los cantos a la conicidad del fuselaje. Presentarlas entre los costados, con cubierta y fondo en seco y los dos empujadores colocados, antes de encolar o cerrar la cola.

**Listones fuera del láser, incluidos en el CSV:**

- **4 varillas de [3 × 5 × 500 mm](https://atelierartistica-minorista.com.ar/producto/balsa-varilla-3-x-5).** De cada una salen un larguerillo de estabilizador de 290 mm y un bruto de 100 mm para un montante lateral del fuselaje. Quedan 110 mm antes de descontar los cortes. Los montantes se ajustan en el costado; no se duplican en los SVG.
- **1 [tabla adicional de 5 × 80 × 900 mm](https://atelierartistica-minorista.com.ar/producto/balsa-5-mm-de-9008-cm)**, de veta recta y continua. Ripar cuatro tiras de 10 mm de ancho para los largueros alares de 710 mm y dos de 5 mm para los inferiores del fuselaje de 550 mm. Ocupan 50 de los 80 mm de ancho antes de los cortes. Así las seis piezas salen enteras, sin empalmar varillas de 500 mm. Esta tabla se suma a las 41 del láser.

Para móviles, punteras, cantos, triangulares y tacos tallados, consultar los brutos de [ala](../ala/RELEVAMIENTO.md) y [fuselaje y cola](../fuselaje/README.md). Los triangulares de 650 mm también requieren un bruto largo; una varilla comercial no alcanza. La madera dura de la bancada y los anclajes se pide aparte.

**Proa y piso desmontable:** respetar las reservas verificadas de `preparacion.csv`. NBD1 tiene envolvente CAD **99,16 × 58,35 × 60,25 mm** y parte de un bruto laminado de **105 × 65 × 70 mm**, obtenido de la tabla adicional dedicada: siete láminas de **105 × 65 × 10 mm**, veta paralela a X/largo; preparar 750 × 80 mm para permitir los cortes y laminar por las caras. NBD3 tiene envolvente CAD **36,696 × 65,12 × 20,601 mm** y parte de **45 × 70 × 36 mm**: tres láminas de **45 × 70 × 12 mm**, cortadas del extremo libre de la tabla de 12 mm en la orientación indicada por la reserva de 150 × 80 mm. Mantener la orientación y no contar retales menores como bruto. Dejar ambos brutos sin tallar hasta cerrar el ajuste del ala y el tren. Del retal de 6 mm salen cuatro apoyos de **130 × 10 × 6 mm** para el piso de cabina y los fondos F9/F10. Estas reservas están reflejadas en la compra y preparación.

La [galga de perfil TB2](fuselaje/diseno_galga_TB2_1p5mm.svg) se imprime a 1:1 o se corta en un retal para comprobar el tallado del vientre de cola. No es una pieza del avión ni se suma al anidado.

**Bancada del O.S. MAX-55AX:** pedir un bruto de haya o arce de **245 × 20 × 28 mm** para EM1 y otro de **245 × 20 × 20 mm** para EM2; perfilarlos en una pieza, con la veta a lo largo. Las seis cajas de encastre ya están en los cortes de F1, F2 y F3. Las dos pletinas de duraluminio de 60 × 10 × 2 mm se cortan con la [plantilla de metal A4 al 100 %](../metal/pletinas_OS_55AX_A4.pdf).

**Fijación trasera del ala:** dos [tornillos de nylon M4 × 25 de cabeza ranurada](https://www.orbitalfasteners.co.uk/products/m4-x-25-cheesehead-slotted-nylon-screw-grade-66-natural), paso 0,7 mm, dos arandelas Ø9 × 0,8 y dos tuercas cuadradas M4 de 7 × 7 × 3,2. El [M4 de nylon se comercializa para fijar alas RC](https://www.scamora.ch/de/produkt/raendelschraube-m4-nylon-weiss-1st); en este alojamiento se usa cabeza pequeña, no pomo.

## Tren retráctil triciclo: E-flite EFLG330 seleccionado

**Carriles de los principales.** El láser corta el perfil lateral de cuatro brutos de abedul de 9 mm. Presentar cada par entre W6 y W8 y biselar el canto contra la cara interior de la piel, conservando plano el apoyo de la brida. Antes de cerrar el ala, transferir los cuatro ejes del mecanismo: 30 mm entre carriles y 23 mm a lo largo de ellos. Taladrar Ø3,2 desde el intradós y alojar las tuercas M3 por arriba en cajeados hexagonales de 5,7 mm entre caras y 2,5 mm de profundidad. Los taladros, cajeados y el rebaje del carril delantero para el muelle se mecanizan después del láser. Presentar brida, arandelas, tornillos y muelle reales antes del encolado.

**Nariz, sólo para presentación.** Cada carril cabe en un bruto de abedul de **40,2 × 21,90 × 9 mm** antes de perfilarlo contra NBD2 y el interior del costado. `compra.csv` separa esos dos brutos, cuatro DIN 912 M3×16 y cuatro clips-tuerca. Los brutos no se incluyen en los SVG de corte. Confirmar [la pata, el eje y el recorrido](../tren/NARIZ.md) antes de comprar esos herrajes, taladrar los carriles o cerrar el vano.

El CSV incluye **un kit EFLG330**: dos principales y una nariz dirigible, con patas, ejes ajustables, collarines y arnés triple. Horizon EE. UU. indica **en stock**. Las otras opciones se conservan como referencia. Precios en USD al 9-12-2026, sin flete ni impuestos argentinos.

| Opción y variante exacta | Precio | Peso del avión según ficha | Datos para el montaje |
|---|---:|---:|---|
| [ZYHOBBY PZ-15091-2SM1SN](https://www.zyhobby.com/products/35kg-rc-airplane-nose-main-servoless-electric-retractable) · «China S», «1set nose and Mains» | 21,90 | hasta 3,5 kg | 90°, 4,8–6 V; 242 g sumando las tres unidades. Envolvente publicada 73,5 × 44 × 28 mm; pata Ø5 mm. Confirmar patrón y sentido de retracción. |
| [ZYHOBBY PZ-15090-2SM1SN](https://www.zyhobby.com/products/middle-size-e-retract-for-nose-wheel-servoless-retractable-landing-gear-pz-15090sn) · «China S», «2pcs Main + 1pc Nose» | 22,79 | hasta 3,0 kg | 4,8–6 V; 140 g sumando las unidades. Envolvente publicada 65,8 × 35,1 × 25,1 mm; alojamiento Ø4,1 mm. |
| [E-flite EFLG230 · 15–25](https://www.horizonhobby.com/product/15---25-tricycle-electric-retracts/EFLG230.html) | 99,99 | 1,8–3,1 kg | 127 g antes de ruedas; pata Ø3,5. [Dibujo principal](https://s7d5.scene7.com/is/image/horizonhobby/GT_15-25_Main?wid=1600): tornillos Ø3,2 a **23 × 27,5 mm**. |
| [E-flite EFLG330 · 25–46](https://www.horizonhobby.com/product/25---46-tricycle-electric-retracts/EFLG330.html) | 199,99 | 2,25–4,30 kg | 258,5 g antes de ruedas; pata Ø4. [Dibujo principal](https://s7d5.scene7.com/is/image/horizonhobby/GT_25-46_Main?wid=1600): tornillos Ø3,2 a **23 × 30 mm**, largo total 71,5 mm. [Dibujo de nariz](https://s7d5.scene7.com/is/image/horizonhobby/GT_25-46_Nose?wid=1600). |

**Compatibilidad:** la [reseña original, pág. 2](../../40_size_original/Curare_40_MK_oz6141_review_RM.pdf#page=2) declaró **5,4 lb (2,45 kg)** con tren fijo. Pesar el avión con 55AX, combustible y retráctiles antes de aceptar el límite de una ficha. Las [cajas de las semialas](../tren/PRINCIPALES.md) corresponden al **EFLG330**, patrón de 23 × 30 mm. Los otros juegos de esta tabla no son recambios directos. El alojamiento de nariz, la dirección y el consumo simultáneo sobre el bus de 6 V quedan por resolver.

### Ruedas candidatas para presentar en CAD (no compradas)

La [reseña del Curare 40](https://outerzone.co.uk/plan_details.asp?ID=6141) montó ruedas de 2½″ en los principales y 2″ en nariz, con tren fijo. Para las cajas retráctiles se comprobó el diámetro de la 225SL, no el de las ruedas fijas originales:

| Posición | Du-Bro Super Lite · ficha exacta | Ø × ancho publicados | Buje nominal · masa | Precio por bolsa de 2 |
|---|---|---|---|---:|
| Principales; también candidata para unificar la nariz | [225SL](https://www.dubro.com/products/super-lite-wheels?variant=39705740640340) | 57,15 × 19,8 mm | Nylon, 5/32″ (3,969 mm); 10 g | USD 8,99 |
| Nariz, alternativa más angosta y del diámetro original | [200SL](https://www.dubro.com/products/super-lite-wheels?variant=39705740607572) | 50,8 × 17,5 mm | Nylon, 1/8″ (3,175 mm); 6,3 g | USD 8,50 |

Ambas variantes figuraban disponibles en Du-Bro EE. UU. el 9-12-2026. Una bolsa 225SL cubre los dos principales. Si el barrido de nariz admite la misma rueda, dos bolsas 225SL cubren las tres posiciones y sobra una; si requiere la 200SL, pedir una bolsa de cada modelo sólo después de verificar los bujes.

**Montaje estudiado:** el [barrido](../tren/README.md) usa 225SL en principales y 200SL en nariz. El [nuevo calado alar](../ala/calado_principales_1a1.svg) contempla el paso de la rueda de 57,15 mm durante el movimiento. En nariz la rueda de 2″ todavía interfiere; la 225SL exigiría 3,175 mm más de radio y 2,3 mm más de ancho. Las ruedas quedan como candidatas hasta cotejar los ejes reales.

**Eje y ajuste:** Ø4 mm corresponde a la **pata**. El [manual E-flite, pasos 2–4](https://www.towerhobbies.com/on/demandware.static/-/Sites-horizon-master/default/dwe3c87ef1/Manuals/EFLG300-Manual.pdf#page=2) muestra el [eje ajustable EFLG304](https://www.horizonhobby.com/product/e-flite-25---46-adjustable-axles/EFLG304.html) sujeto a la pata y la rueda retenida por un collarín de latón. Ni el manual ni la ficha acotan el diámetro de la superficie de rodadura del eje o su largo útil. Du-Bro publica el ancho de rueda, no el largo del buje. Medir ambos y presentar con collarín: si el eje es realmente de 4 mm, comprobar giro libre en la 225SL antes de repasar; la 200SL requeriría ampliar el buje, previa comprobación de pared suficiente. Si el eje es menor que el agujero, evaluar un casquillo en vez de agrandarlo. El encaje y la aptitud para la carga del Curare siguen sin confirmar.

## Veta, geometría y alcance

- El eje X de cada tablero sigue la veta. En el ala, la dirección de `ala/indice.csv` ya está orientada a X, incluidas las almas. En mandos se mantiene la orientación fuente de los puentes y horns.
- En la [deriva y el timón](../fuselaje/README.md), la fuente SVG es un alzado en ejes longitudinal/vertical, no una disposición de corte. Cada miembro V1–V4 y cada diagonal V5 se gira por separado para alinear su canto recto longitudinal más largo con la fibra. El timón gira −90°: su vertical de alzado sigue la veta. La junta de su panel queda vertical en la pieza montada.
- Los elevadores conservan el desarrollo del plano neutro: la primera coordenada es la semienvergadura según `fuselaje/despiece.py`; **no girarlos** para alinearlos con otro canto. SPL mantiene veta en la semiluz; los laterales, de proa a cola; los nervios de estabilizador, a cuerda.
- El exterior y todos sus interiores se transforman como un solo grupo rígido, sin espejo ni escala. Margen de 3 mm y separación mínima de 4 mm entre cajas. Sin compensación de kerf ni rectángulo cortable de tablero; cortar interiores primero. El cupón de calibración se corta por separado. Quedan fuera las plantillas de macizos/volumétricas, el CAD y los brutos que no están en los SVG de fabricación.

## Regenerar desde la raíz

```sh
python 40_size/laser/preparar_tableros.py
```

Usar Python con `shapely` 2 y `svgpathtools`. Se releen `laser/ala`, `laser/fuselaje` y `laser/mandos`. Para otro formato de contrachapado añadir, por ejemplo, `--contrachapado 500 250`. Un nuevo espesor de balsa sin ruta de compra o una pieza que supere el largo disponible detiene la generación antes de reemplazar el lote.
