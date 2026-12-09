# Mandos independientes · Curare 40

`mandos.py:build(doc)` agrega el grupo `Mandos` al documento FreeCAD del ensamblaje. Milímetros: X hacia cola desde el BA raíz, Y transversal, Z arriba. Usa `lower`, `hinge` y `chord_z` de `../ala/ala.py` por defecto; admite esas funciones como argumentos. `MandoFlapD/I` y `MandoAleronD/I` terminan en las bisagras y el horn. Las superficies móviles y los calados de piel son del ala.

### Compra y alimentación

| Canal (dos de cada uno) | Caja nominal; largo × ancho × alto | Masa nominal | Estriado / radio útil del brazo | Cable de fábrica | Tensión publicada |
|---|---|---:|---|---:|---|
| Flap · Corona **DS843MG** | 23 × 9 × 23 mm | 8,5 g | Corona 15T / 18 mm | 190 mm; JR | 4,8–6 V |
| Alerón · Corona **DS239HV** | 30 × 10 × 34 mm | 22 g | Corona 21T / 16 mm | 215 mm | 6,0 / 7,4 V |

Referencias: [DS843MG, ficha y fotos](https://www.hobbymotors.com.ar/store/corona/servo-corona-ds843mg-digital-high-torque-micro-servo-4-8kg-0-10sec-8-5g), [DS239HV, ficha y fotos](https://www.hobbymotors.com.ar/store/corona/corona-ds239hv-7-4v-0-13sec-digital-slim-wing-servo-metal-gear-4-6kg-0-13sec-22g). [TM Hobby](https://www.tmhobby.com/corona-servo-ds239hv.html) publica 34,5 mm; el CAD adopta **34,5 para la caja**, más las orejas, resalte y cubo. El eje sigue el alto del servo: tumbado en la tapa, el largo es X local, el alto Y local y el ancho ocupa profundidad de ala.

**Bus único de 6,0 V regulados**, incluidos receptor y prolongadores compatibles. No alimentar los flaps a 7,4 V. Etiquetar ambos extremos `FlapD`, `FlapI`, `AleronD`, `AleronI`; verificar polaridad de cada pin y programar sentido por canal. Los cuatro servos suman **61 g**, 30,5 g por semiala, **+9 g** respecto de cuatro servos de 13 g, antes de fijaciones, varillas y cable adicional. Sólo la caja CAD de cada servo lleva la referencia comercial completa y la propiedad `MasaCatalogo`. Las cifras de par de bloqueo de catálogo no son par admisible de vuelo; falta medir carga de bisagra y verificar alimentación bajo carga simultánea. No dimensionar el BEC con la corriente de marcha como si fuese corriente de bloqueo.

### Mecánica (mm)

| Canal | Centro X; \|Y\| | Ventana piel (XY) | Tapa / marco exterior | Paso máximo del marco¹ | Estaciones de bisagra |
|---|---|---|---|---|---|
| Flap | 204; 146 (W5–W6) | 48,6 × 38,6 | 48 × 38 / 56 × 46 | 44 × 35 | 68, 132, 199 |
| Alerón | 194; 443 (W9–W10) | 54,6 × 52,6 | 54 × 52 / 62 × 60 | 50 × 49 | 229, 367, 520, 681 |

¹ Luz octogonal, cuatro chaflanes de 6 × 6 para conservar apoyo en cada tornillo de tapa. Tapas de 2 mm, marcos de 3; ranura de brazo 23 × 4 para ambos, centrada en el plano del brazo correspondiente. Cuatro tornillos Ø2 × 5 por tapa. Calzar el marco al intradós curvo sin invadir el calado ni la zona de paso. Los mandos son especulares; voltear el recorte para la mano opuesta.

- **DS843MG:** dos orejas abiertas en U en el plano XZ, a los extremos del largo de caja. Dos tacos de haya de 5,5 × 7 × 9 sobre la tapa y dos tornillos Ø2 × 8 laterales (ejes Y). Distancia provisional entre ejes 29,6. El servo se libera de los tacos **fuera del ala**. El cubo y el brazo tienen que ser específicos para el estriado Corona 15T.
- **DS239HV:** tres orejas ranuradas en la cara ancha XY: dos a los lados junto al estriado y una centrada en el extremo opuesto. Dos tacos de haya 6 × 10 × 4 y uno 10 × 6 × 4 en la tapa, tres tornillos Ø2 × 6 con cabeza ancha. Centros locales propuestos (X;Y): (−18;11), (+18;11), (0;−20,25); no apretar a través de una oreja sin apoyo. Usar brazo Corona 21T.
- **Antes de taladrar:** los catálogos no acotan orejas, ranuras, resalte, estriado al ras, agujero útil o cuerpo de los tornillos. Las fotos determinan la disposición; la distancia entre ejes, el Ø7,6 de resalte, el Ø6 del cubo y los salientes son reservas de diseño. Presentar la unidad real en la tapa, con sus orejas, brazo, tornillo central y cable, medir y transferir los pilotos. Si el brazo suministrado no llega al radio indicado, adquirir uno del estriado y diámetro correctos. Los dientes y roscas no están reproducidos.
- **Transmisiones:** un horn de abedul de 2 mm por móvil (lengüeta de 12 × 2, X=eje+6…+18), radio 18 mm, varilla de acero M2, dos horquillas con pasador Ø1,6 y seguro. Longitudes **entre pasadores en neutro**: flap 71,65 mm, alerón 68,09 mm. Descontar la longitud real de las horquillas al cortar. Los pasadores de bisagra son tangentes a `ala.hinge(y)`; abrir cajas de hojas y horn en madera. El plano `../../40_size_original/Curare_40_MK_oz6141.pdf` da el flap opcional; los cuatro servos y estos anclajes son rediseño.

### Cableado y extracción

Vainas Ø6/4,8 desde \|Y\|=12 a 114 (flap X=186) o 411 (alerón X=174), centradas en Z de cuerda. Salidas de extradós en (X;\|Y\|)=(186;8) y (174;8), piel Ø5 con pasacables Ø3,6 interior para mazo Ø2,8. Centros de fichas (X;Y;Z): flap (186;±8;35,44), alerón (174;±8;36,90). Crimpar las fichas **después** del enhebrado; no intentar arrastrar la ficha entera por la vaina. Prolongar ambos cables conservando polaridad y sección adecuada; escalonar/aislar los empalmes fuera de la curva y evitar un conector rígido dentro del tubo. Cortar tras presentar el recorrido y reservar cola para crimpar.

El mazo lleva un bucle abierto de 270° y radio 10 mm por encima del servo. La diferencia arco–cuerda deja **33 mm de cable liberable**. Sujetarlo en servicio con retención flexible desmontable, sin fijar ambos ramales al marco. Para extraer: desconectar alimentación, quitar el seguro y desacoplar la horquilla exterior, quitar los cuatro tornillos de tapa y bajar la bandeja **25 mm según −Z global** dejando desplegar el bucle. No hay que desmontar el brazo ni hacer pasar las orejas por la ranura del brazo. La sustitución del servo exige además liberar/desconectar su cable. Verificar el desmontaje y el radio de curvatura con el cable y conectores reales.

De la salida de caja a la ficha de raíz, la longitud de eje modelada es **248 mm** (flap) y **550 mm** (alerón), incluido el bucle: añadir respectivamente **al menos 58 y 335 mm** al conductor de fábrica, más margen de terminación/ruteo real. Durante los 25 mm de extracción la luz mínima muestreada de la bandeja con orejas, resalte, tacos, brazo y tornillos de servo respecto del marco fue **2,50 mm** en flap y **1,08 mm** en alerón (pasos de 1 mm). La chapa de tapa sale por la proyección XY del calado. La cara exterior del bucle guardado queda a 9,59 y 7,41 mm respectivamente de la piel superior.

### Recorridos, fabricación y comprobaciones

**Flap de aterrizaje:** la reseña `Curare_40_MK_oz6141_review_RM.pdf`, pág. 2, cita 40° abajo. El DS843MG requiere **37,08° mecánicos de servo** desde neutro para lograrlo con el R18. En el barrido 0–40° del flap, los brazos efectivos mínimos son 14,16 y 11,79 mm, sin punto muerto. El bisel final del ala (vértice inferior a X=eje+5,6) deja **0,613 mm** al larguero y cero solape a 40°. Con el bisel anterior (+3,3), se midieron **138,37 mm³** de solape a 40°; no habilitar ese extremo con el bisel anterior. Ajustar en banco por ángulo de superficie, no por porcentaje de emisora.

**Alerón:** la ficha DS239HV relaciona 40° por lado con una excursión de pulso de 400 µs por lado. Es el recorrido del servo, no de la superficie. La ventana mecánica de trabajo ensayada se limita a **−35°/+40° de servo → −29,7°/+36,5° de superficie**, reduciendo el extremo hacia arriba para mantener separación de la madera. En el flap, el barrido ordinario es −30°/+35° de servo → −29,1°/+37,5° de superficie y el aterrizaje se ensaya aparte hasta +40° de superficie. El DS843MG no tiene en la ficha el mismo dato de pulso: medir su extremo real a 6,0 V. El modelo presupone horquillas orientables; comprobar desalineación, apertura de biseles y rigidez bajo carga.

**SVG nominales 1:1:** `../laser/mandos/abedul_2mm.svg` contiene cuatro tapas y cuatro horns; `abedul_3mm.svg`, cuatro marcos. Sin kerf; primero cupón de ajuste. Los tacos son de haya a sierra, los herrajes comerciales. Regenerar con `python3 40_size/mandos/mandos.py`.

**Ensayos reproducibles:** `verificar.py` carga ala y mandos en FreeCAD, comprueba las carcasas, simetría, extracción, mazo, perfiles SVG (incluidos agujeros disjuntos), recorridos y `aterrizaje.py`. Rechaza contacto con madera o solape flap/larguero. `../ala/verificar.py` contrasta unión, piezas del ala, pasacables y servos. Son verificaciones nominales en CAD; no validan holguras bajo vibración, consumo de bloqueo ni carga aerodinámica admisible.
