# Curare 40 MK: diedro en la vista frontal y en la mesa de montaje

**El ala que se veía en la captura sí estaba más plana.** La línea media aparente del esquema sube **1,6–1,7°** por lado; la cuerda del CAD anterior subía **0,73°**. La diferencia tiene una explicación en el dibujo de montaje: los **55 mm** llegan al intradós en el arranque del redondeo, no al canto final de la puntera. Aplicar la cota en W13 da **1,40° de cuerda** con los perfiles reconstruidos. La [vista frontal del FCStd](../freecad/comparacion_frontal_CAD.png) permite comparar los dos lados sin perspectiva.

## Medición del esquema frontal

![Detalle frontal de la lámina MK, recortado sin alterar el ángulo](frente_original.png)

![Modelo corregido en proyección frontal ortográfica con los ejes de cuerda señalados](../freecad/comparacion_frontal_CAD.png)

Fuente: esquina inferior derecha de `40_size_original/Curare_40_MK_oz6141.pdf`, visible en `/tmp/opencode/curare-plano.png`. Para evitar medir una miniatura se usó el raster nativo de la misma lámina (7098 × 4872 px). [Recorte sin rotación](frente_original.png): origen (6140, 4140) del raster, X hacia la derecha, Y hacia abajo. Izquierda y derecha se refieren al observador; positivo significa que la punta sube respecto de la raíz.

| Elemento y lado | Borde superior | Borde inferior | Media de ambos |
|---|---:|---:|---:|
| Ala izquierda | +1,0° | +2,1° | +1,6° |
| Ala derecha | +1,1° | +2,4° | +1,7° |
| Estabilizador izquierdo | −8,1° | −6,6° | −7,3° |
| Estabilizador derecho | −6,8° | −5,4° | −6,1° |

Se ajustó por mínimos cuadrados la altura del centro de cada trazo negro, columna por columna. En el recorte, los intervalos X son 45–285 y 656–896 para el ala (libres de cola, fuselaje y redondeo); 360–440 y 501–582 para la cola (los dos contornos que convergen hacia su punta). La línea de suelo, X=318–632 excluyendo ruedas, baja hacia la derecha **0,82°**: se restó ese ángulo antes de cambiar al signo raíz→punta. La media es el eje de la **silueta**, no una cuerda dibujada. El grosor del trazo, sus ondulaciones y la diferencia izquierda/derecha no justifican precisión de centésimas ni hacer asimétrico el modelo.

## Qué mide el «DIHEDRAL 55 mm»

En el detalle de montaje, la línea inferior del panel izquierdo coincide con el tablero desde la raíz hacia la punta: está apoyado sobre la **envolvente inferior que se afina**, no sobre la cuerda. A la derecha, la flecha va del tablero al **contorno inferior en la vertical que separa el panel de la tapa redondeada**. El contorno continúa a la derecha de esa vertical. El detalle no identifica una estación numérica; W13, última costilla antes de W14, es la interpretación constructiva. No conviene deducir un ángulo midiendo a escala este pictograma.

La reseña `Curare_40_MK_oz6141_review_RM.pdf`, pág. 1, «The wing», distingue dos operaciones. Para **armar cada panel**, el canto inferior de las costillas en el falso borde de fuga toca el tablero. Luego se **unen los paneles** con dos refuerzos de contrachapado; los bloques de puntera se añaden después. Esto respalda usar la estación anterior al bloque; la reseña no especifica el ángulo ni da otra cota de 55. Para el estabilizador, «Tailplane» confirma que la unión fija el diedro negativo, sin cuantificarlo.

## Cálculo sobre los perfiles del CAD

En `ala.py`, `bottom_depth(y)` es la profundidad **bajo la cuerda**, no medio espesor: en raíz hay 27,14 mm por debajo y 26,02 por encima; en W13 (Y=699), 16,32 y 15,80. En el canto tallado (Y=725) quedan sólo 0,96 y 0,93. Medir allí añade despeje aun sin aumentar el diedro.

Con `s` pendiente de cuerda, `d(y)` profundidad inferior y `b = min[(d(0)−d(y))/y]` en el panel apoyado, el giro a la posición de mesa es `β = atan(s+b)`. El despeje en la estación opuesta `y` es **`[y·s + d(0) − d(y)]·cos β + y·sin β`**. Así se conserva tanto el apoyo real como la asimetría de las caras; ni `55/2` ni la mitad de la diferencia de espesores sustituyen ese cálculo.

| Condición | Cuerda por lado | Resultado |
|---|---:|---|
| Montaje anterior: 55 en Y=725 | 0,732° | En W13 quedan **38,61 mm**, no 55. |
| 55 en pie de bloque, Y=699 | 1,405° | Giro a mesa 2,219°; subida de cuerda en W13 **17,14 mm**. |
| Estación física usada en FreeCAD: Y=700 | **1,397°** | W13 tiene 2 mm de espesor y centro en Y=699. Su cara exterior y el comienzo del macizo W14 están en **Y=700**. Subida de cuerda: **17,07 mm** en esa junta; **17,68 mm** en la punta. |
| Sensibilidad: 55 en Y=705–708 | 1,36–1,34° | Una pequeña incertidumbre de estación no explica 0,73°. |

Como contraste independiente, entre Y=290 y 685, lejos del bloque, las pendientes superior/inferior del CAD pasan de **−0,07°/+1,56°** a **+0,60°/+2,23°** al medir los 55 en W13. Este último intradós concuerda con el frontal; el extradós todavía queda unas décimas más plano. No hay base para retocar el perfil sólo para calcar ese pequeño esquema.

**Criterio de control:** conservar el apoyo sobre la mesa y trasladar la estación de lectura de 725 a **700 mm**, en la cara exterior de W13. La comprobación anterior leía W14 en Y=725: confirmaba el cálculo en el punto equivocado. El control de montaje debe medir sobre el intradós en esa junta y contrastar directamente con **55 mm**.

**Estabilizador:** la media frontal es **−6,7°**, frente a **−9,5°** en `fuselaje.py` (`ANHEDRAL`, a partir de una lectura de 95 mm). La cola del CAD tiene *más* caída, no menos. La discrepancia entre lados del dibujo alcanza 1,2°; antes de cambiar la cola habría que confirmar separadamente los extremos y el apoyo de esa otra cota. La reseña sólo confirma el signo.
