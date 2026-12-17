# Compra y listones · Curare 60 Hybrid

Documentos de trabajo basados en las seis hojas del PDF Hybrid (`../Curare_60_Hybrid_oz12676.pdf`): [lista de compra](compra.csv) y [cortes lineales](listones.csv).

## Variante seleccionada

Se conserva el **O.S. MAX-55AX** y la configuración de fuselaje de **hojas 1 + 3**: costados de balsa de 5 mm, turtledeck triangular y empuje 3° abajo / 2° a la derecha. El [capó impreso en dos mitades](../motor/README.md#capó-impreso-desmontable) sustituye la tapa del motor y F0. Sólo queda un remate de 8 mm junto a la cabina. No sumar la alternativa de 10 mm de hoja 2.

## Madera y despiece

Para el [patín y el poste de cola](../fuselaje/Talon.svg) reservar un
retal de balsa de **150 × 50 × 10 mm**, con veta longitudinal. Girar el
poste 90° al distribuir los dos perfiles. Este retal es independiente de
la tapa de proa de 10 mm descartada.

- **Costillas:** todas las costillas W/S de las tablas de perfiles de hoja 6 son de **balsa de 2 mm**. La fila única de compra reserva **5 tablas de 900 × 80 × 2 mm** para las 22 W + 14 S de la opción de hoja 1, veta a lo largo. El [reparto por tabla](reparto_costillas.csv) se regenera con `python3 repartir_costillas.py reparto_costillas.csv` desde esta carpeta: 2 mm entre reservas y al canto, más ≥1 mm en ambos ejes. Este lote no incluye pieles/revestimientos ni la otra cola.
- **Hoja 6, franja de 3 mm:** son dos piezas largas cónicas sin designador, no costillas W/S. Cada una cabe con la otra en una tabla de balsa de 900 × 80 mm: cantos largos medidos 787,81 y 786,86 mm, extremos de 21,15 y 15,96 mm. No se asigna función sin evidencia; podrían ser las falsas narices alares medidas en hoja 1. Si se confirma, no sumar ambos juegos como madera distinta.
- **Alas:** los trazos vectoriales raíz–cara exterior W13 miden 790,2 mm para el larguero en planta, 793,21 mm para la falsa nariz y 789,26 mm para el borde opuesto. Las secciones B–B y W3 muestran dos largueros/varillas por semiala (superior e inferior): son **cuatro brutos continuos ≥800 mm**. El ancho en planta del larguero es ≈5 mm y las ranuras W3 ≈10 mm de profundidad, pero la sección completa no está definida. No trasladar automáticamente la sección 6,5 × 3 mm del estabilizador al ala.
- **Estabilizador:** sus bordes y largueros siguen la V y el anhedro, no son tiras rectas de punta a punta. Hoja 1, `r[1910]/r[1913]`: 313,59 mm proyectados raíz–cara exterior S7 por brazo, tanto para el borde de ataque como para el falso borde de ataque; comprar/cortar **dos brutos de ≈320–325 mm por cada borde**, uno por semipanel, para inglete y ajuste. `r[1914]/r[1915]` dan 311,55 mm entre cantos S1–S7. `r[1916]` mide 612,06 mm entre caras exteriores S7 en planta (306,03 mm por semipanel), pero el anhedro exige **dos piezas de ≈306,03 mm netos, bruto ≈320–325 mm cada una**, ingletadas; no una varilla continua. Los largueros duros `r[2027]/r[2028]` forman V de 308,56 mm proyectados por brazo: **cuatro cortes ≈320–325 mm**, dos superiores y dos inferiores. Los cuatro largueros son de 6,5 × 3 mm según la llamada. Estas cantidades excluyen tacos de punta.
- **Turtledeck:** hay cuatro apoyos longitudinales de 5 × 5 mm: dos en hombros bajos, 674,04–675,03 mm proyectados; y otros dos en esquinas superiores inclinadas, 667,79–669,33 mm. Reservar **cuatro brutos continuos de 700 mm**, ripados de tabla larga o comprados continuos; no cuatro varillas de 500 mm. La pieza de coronación es distinta y no se cuenta como 5 × 5.
- **Triangular posterior:** para el rótulo `3/8 TRI STOCK` se midieron dos generatrices entre la fijación trasera del ala y el remate ante el timón: r[1197]/r[848], separadas ≈9,525 mm, con proyecciones de 646,33–651,91 mm según el inglete. Reservar **dos brutos continuos de ≈670–700 mm** y cortar/ajustar en sitio. Esto no excluye tacos triangulares locales en otras posiciones.
- **Costados 5 mm:** la variante con desviación de hoja 3 tiene envolvente fuente 1272,1 × 156,5 mm, dos costados. La reserva de compra es **6 tablas de 900 × 80 mm**, tres por costado, para dos bandas de hasta 1320 mm mediante dos tablas largas y extensiones de 420 mm tomadas de una tercera por costado. Son solo los costados: cantear, comprobar el ancho útil de las dos bandas (160 mm nominales) y escalonar empalmes; no cortar al rectángulo. La cantidad no cubre el fondo, piezas pequeñas ni listones 5 × 5, y no se vuelve a sumar en otro renglón.
- **Contrachapados de hoja 5:** `1.5 mm Hoop Ply` se compra como Hoop Pine (pino hoop / araucaria australiana), no haya ni Birch Ply/abedul. Una placa de 600 × 300 × 1,5 mm basta para dos W5p (68 × 44 mm c/u), dos W6p (63 × 38), dos W7p (58 × 37) y dos W2 Front doubler (86 × 45), en dos hileras de cuatro. No sustituir por abedul por coincidencia de espesor. `3.0 mm Poplar Ply` y `3.0 mm Birch Ply` son materiales separados, para el grupo de cuadernas/monturas y las dos placas de retráctil, respectivamente. La disposición original del grupo de álamo ocupa unos 840 × 150 mm y cabe en un recorte de 850 × 160 mm. Las dos placas de abedul ocupan unos 150 × 115 mm y caben en un recorte de 160 × 125 mm.
- **Pedido unificado de 3 mm para el montaje actual:** cotizar una sola placa de 920 × 600 mm con [50 cortes en 900 × 600 mm útiles](../laser_dxf/contrachapado_3mm/contrachapado_3mm_n01.dxf). Incluye los dos refuerzos de proa, la [bandeja baja de 171 × 54 mm](../motor/calados/BandejaBaja.svg), cuadernas, placas de tren, raíces y fijaciones. Las especies de hoja 5 indicadas arriba son referencias del plano; las dos monturas de servo pendientes no están en el DXF. Las regletas, carriles, anclajes y el apoyo F8 se [laminan con 22 recortes de esa misma placa](../laser_dxf/README.md#laminados-de-3-mm). Comprobar resistencia y peso de la placa elegida.

La hoja 5 representa W21 con dos agujeros y **sin vacío central**; el vaciado cercano pertenece a la pieza independiente `Wing Mount, sand to fit`.

## Largos comerciales, suministro y límites

En [listones.csv](listones.csv), `longitud_plano_por_pieza_mm` es la longitud dibujada (proyección en planta o alzado) y `bruto_por_pieza_mm` es el tramo recomendado antes del inglete y ajuste. Los índices `r[…]` identifican trazos en el SVG que se obtiene con `pdftocairo -f 1 -l 1 -svg Curare_60_Hybrid_oz12676.pdf hoja1.svg` desde `60-size/`. Conservar el material continuo para toda pieza >500 mm o planificar aserrado/empalme antes de comprar varillas cortas. El lote de cinco tablas de 2 mm corresponde exclusivamente al reparto indicado; no ampliarlo a pieles ni a otra cola. En particular, no unir piezas largas con empalmes improvisados en largueros o bordes estructurales. Presentar sobre la plantilla a 1:1, dejar sobremedida de acabado donde se indica, y comprobar el inglete/anhedro y la orientación de veta antes del pegado.

Se conserva como referencia de proveedor de balsa Atelier Artística: tablas de 900 × 80 mm y varillas de 500 mm (catálogo anterior en [`40_size/laser/catalogo/README.md`](../../40_size/laser/catalogo/README.md)). Los totales de balsa para revestimientos, piezas adicionales de 3 y 8 mm y centro alar de 15 mm dependen del despiece final; no inferir un paquete completo de fabricación del CSV.

## Equipo, unión desmontable y consumibles

La [bancada Peak Model antivibratoria](../motor/README.md) está seleccionada
para el O.S. MAX-55AX; confirmar el ajuste con los calces comprimidos.
Se anotaron dos retráctiles principales de **102 mm**, uno delantero
orientable de **105 mm**, dos ruedas de 2,25″ y una de 2″. Son cotas
brida–eje del [montaje con bandeja baja](../tren/README.md#soporte-bajo-y-tanque-de-350-cc).
Hay que cotejar la caja, el pivote y los ejes con un modelo comercial.
El kit de 138/145 mm no encaja. El tanque seleccionado es el A.C. 350 glow.

El capó necesita cinco tornillos M2,5 × 6, dos M2,5 × 10 y siete casquillos
roscados. Las medidas de los alojamientos son provisionales: probar en un
retal la retención del casquillo en el costado antes de cortar las piezas.

Las filas **Unión de semialas** detallan la variante larga W7 de
[bayoneta_larga.md](../ala/bayoneta_larga.md). Los dos tubos de carbono son
continuos, Ø12/10 y Ø8/6 mm, de 684 mm cada uno; las cuatro vainas fijas
(dos por sección) miden 342,5 mm. La guía mantiene 109 mm entre centros.
Taladrar axialmente sólo después de presentar el diedro, usando plantillas
con pilotos; no reutilizar las plantillas ni la guía de la opción corta.
Confirmar tolerancias de tubos y vainas, refuerzos y resistencia del conjunto
antes de cerrar el pedido.

El CSV mantiene los siete servos Corona elegidos, la SpeedyBee F405 WING MINI, el receptor RadioMaster XR1-2400 y la Gens Ace RX 2S1P 2400 mAh con enlaces y ficha heredados. La alimentación prevista es RX a 5 V y servos a 6 V regulados; no conectar directamente la LiPo 2S a RX/servos. Confirmar consumo simultáneo, polaridad y conector reales.

La hoja 1 dibuja un tetón central de 8 mm. La [fijación adaptada](../README.md#fijación-del-ala-al-fuselaje)
lleva **dos tetones delanteros de haya Ø6 × 80 y dos tornillos posteriores
de nailon M4 × 25** con arandelas y tuercas cuadradas, además de los M3
del puente que mantiene unidas las semialas. Los [perfiles de fijación](../fijacion_ala.svg)
y el taco de apoyo están incluidos en la placa de 3 mm. Para la unión desmontable,
la compra principal es la variante larga hasta W7.

La [hélice elegida para el 55AX es 12×7](../tren/README.md#despeje-de-hélice).
Confirmar el despeje con el tren bajo carga. El cono de 2¼ in
no determina la hélice. La tela
(dos capas, llamada ¾ oz) y epoxi se incluyen como lote sin área/cantidad
calculada. Bisagras, horns, varillas y terminales quedan pendientes de definir
y no se copian cantidades del Curare 40.

## Tanques para el 55AX

El [manual de O.S., pág. 2](https://www.os-engines.co.jp/english/line_up/engine/air/aircraft/img/manual/15612.pdf)
sugiere unos **350 cc** (10–12 minutos según combustible, hélice y acelerador),
centro a la altura del carburador y presurización desde el silenciador.
El [montaje de proa](../tren/README.md#soporte-bajo-y-tanque-de-350-cc)
reemplaza la reserva original de 141 × 48 × 50 mm.
Consulta del 16/12/2026; precios publicados, sin confirmar stock físico ni envío.

| Candidato | Datos de la tienda | Encaje y decisión |
|---|---|---|
| [Cacha Hobbies, Bahía Blanca · A.C. 350 cc](https://cachahobbies.empretienda.com.ar/tanques/tanque-combustible-ac-350cc-con-tapon-glow) | Tapón glow, 137 × 65 × 52 mm. ARS 13.161; ARS 12.502,95 por transferencia o efectivo. Permitía agregar al carrito. | **Primera opción.** Con 52 de ancho y 65 de alto quedan 2,42 mm por lado; con 65 de ancho choca. Confirmar orientación del tapón, toma y venteo, largo con tubos y envío con pago en destino. |
| [Cacha Hobbies · A.C. 300 cc](https://cachahobbies.empretienda.com.ar/tanques/tanque-combustible-ac-300cc-con-tapon-glow) | Tapón glow, 107 × 65 × 55 mm. ARS 13.161; figuraba sin stock. | Alternativa más corta. Con 55 de ancho y el extremo posterior también en X = −27, la caja deja 1,79 mm por lado. Reubicar las espumas y comprobar conexiones. |
| [Parapeca Store · 360 cc](https://parapecastore.empretienda.com.ar/aeromodelismo/tanques-ruedas-tren/tanque-de-combustible-360-cc-precio-en-dolares) | USD 35,20. Sin cotas ni especificación glow en la ficha consultada. | Pedir ancho máximo, altura con racores y compatibilidad de juntas y tubos con metanol. |
| [AliExpress · transparente, variante 360 ml](https://es.aliexpress.com/item/32653160569.html) | Anuncio multimedida Gas/Petrol/Nitro. Sin precio ni envío a Argentina verificados. | Pedir plano y confirmación para glow. Como comparación, el [6Star de Flight Model](https://flight-model.com/products/6star-transparent-fuel-tank-from-260cc-to-1500cc) de 166 × 55 × 55 mm es para gasolina: con ese largo y el mismo extremo posterior roza los refuerzos y sólo deja 5,08 mm hasta F1. No se ha acreditado que sean el mismo tanque. |

Las medidas del cuerpo se ensayaron como cajas, sin asumir que la tienda
incluye los accesorios en el largo. Para el 350 pedir foto con regla desde
la cara posterior hasta el extremo de los racores, con el tapón instalado.
El modelo reserva 16 mm adicionales y deja unos 20 mm hasta F1 para resolver
las conexiones. Faltan la retención, el paso de tubos y la prueba de alimentación.

## Vainas y refuerzos en Argentina

**Propuesta: vainas fijas de vidrio/epoxi hechas a medida y tubos de carbono
extraíbles.** Los tubos continuos son Ø12/10 y Ø8/6 mm × 684 mm. Por cada
sección se necesitan dos vainas de vidrio/epoxi (una por semiala), de largo
342,5 mm; mantener las holguras del estudio y ajustar las vainas a los tubos
reales. No se encontró un par de vainas comerciales con las medidas y
tolerancias confirmadas. Consulta de catálogos argentinos: 15/12/2026, sin
reserva de stock.

| Alternativa local | Ajuste y decisión |
|---|---|
| Vidrio tejido y epoxi | [Chemia, San Martín](https://www.chemia.com.ar/productos/materiales-de-refuerzo/telas/90g-m2) ofrece tejido plano de 90 g/m² por m². [Regis, Mendoza](https://www.regissa.com/resinas/) ofrece resina de laminación para vidrio y aeromodelismo (R-100 en su web). Cotizar ambos y confirmar compatibilidad del apresto. Para una vaina a medida se puede ajustar el mandril al tubo real. El gramaje por sí solo no determina cuántas capas dan 0,9 mm curados. |
| Tubos de carbono | Kohlenia publica [12/10](https://shop-carbon.com/productos/tubo-fibra-de-carbono-d10x12-mm-x-l1000-mm) y [8/6](https://shop-carbon.com/productos/tubo-fibra-de-carbono-d06x08-mm-x-l1000-mm); el de 8 mm figuraba sin stock al consultar. Medir el diámetro máximo en varias secciones y direcciones y verificar el deslizamiento en toda la vaina antes de cortar. |
| Plástico | [Prodin PE 10/8](https://www.prodin.com.ar/productos/528/) es flexible y no da juego nominal. El [PA12](https://www.prodin.com.ar/tubos-y-mangueras/tubos-de-poliamida/pa12-poliamida-12-tecalan/) requiere confirmar diámetro interior, rigidez y adherencia. Reservar la impresión 3D para guías y topes. |
| Aluminio | [Alumina Argentina](https://www.alumina-argentina.com.ar/aluminio/tubos-de-aluminio) ofrece tramos de 1 m. El de 9,52 × 1 mm de pared da 7,52 mm interiores, insuficientes para el tubo de 8 mm. Otra medida exigiría revisar peso, ajuste y aislamiento del carbono. |

El objetivo de ajuste es **0,20 mm de juego diametral** respecto al macho
medido y 0,50 mm al fondo. Verificar el exterior contra costillas, raíz,
refuerzos y guía antes de fabricar las vainas. Si cambia la sección,
recalcular los pasos y el espesor de pared.

El [juego de refuerzos W3/W4/W7](../refuerzos_union.svg) requiere seis placas
de abedul de 1,5 mm, una por estación y panel; una hoja de 300 × 110 mm basta
según el plano de corte. Taladrar paralelamente al eje Y con el diedro
ya presentado, usando plantillas con pilotos. No se confirmó un proveedor
argentino de ese contrachapado fino. El espesor es una adaptación métrica
de la recomendación de [Charles River RC para el Olympic II](https://charlesriverrc.org/articles/design-and-construction/kit-modifications/sailplane-modifications/olympic-ii-hints-and-tips)
(1/16″ = 1,5875 mm). [Aero-naut SHK](https://aero-naut.de/downloads/en/anleitungen/1125-01-SHK_instructions_en.pdf)
describe la integración del casquillo entre costillas y largueros. Son
referencias de construcción de otros modelos. La resistencia del Curare
depende del laminado, los apoyos, los adhesivos y la carga; falta comprobarla
en el conjunto real. El epoxi también forma **20 anillos**, en W3 a W7 por
ambos lados; no confundirlos con las vainas laminadas.

## Fuentes

- PDF Hybrid, hojas 1–6: [`../Curare_60_Hybrid_oz12676.pdf`](../Curare_60_Hybrid_oz12676.pdf).
- Selección de motor, equipo y unión alar: [`../README.md`](../README.md).
- Datos comerciales heredados: [`../../40_size/laser/tableros/compra.csv`](../../40_size/laser/tableros/compra.csv) y [`../../40_size/laser/catalogo/README.md`](../../40_size/laser/catalogo/README.md).

La compra es utilizable para los lotes que ya tienen cantidad y especificación cerradas, pero no es aún un lote total: falta anidar piezas, resolver el centro alar y completar dimensiones de algunas secciones/empalmes.
