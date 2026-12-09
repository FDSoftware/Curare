# Curare 40 · maqueta de montaje 1:1 para Bambu Lab P1S

**[Proyectos Bambu Studio: estructura base sin pieles alares, y servos y tren en un archivo separado](bambustudio/README.md).** El inventario STL de esta carpeta conserva el modelo completo.

**[Abrir la carpeta de STL](P1S/)** · **[Índice de piezas](P1S/piezas.csv)** · [Avión montado: referencia exacta de esta tirada](referencia/Curare_40.FCStd). Unidades: **mm**. Una pieza o tramo por STL, sin compensaciones de ajuste. `I` = izquierda; `D` = derecha, vistas en el sentido de vuelo.

## Qué imprimir

| Carpeta en `P1S/` | Uso |
|---|---|
| `estructura/FuselajeEmpenaje/` | Costados, cuadernas, piso y marcos de cabina, empenaje y apoyos de la nariz. |
| `estructura/SemialaI/`, `estructura/SemialaD/`, `estructura/Ala/` | Costillas, almas, listones, pieles, superficies móviles, alojamientos y piezas comunes de unión. |
| `estructura/Mando…/` | Soportes, tapas y piezas de mando de flap y alerón en ambas manos. |
| `galgas/` | Réplicas a tamaño real de tren, tornillería, elementos de transmisión y reservas de equipo. Para practicar un apriete, un giro bajo carga o la retracción, instalar el herraje, eje o mecanismo real. Las reservas electrónicas representan el espacio necesario, no el detalle de la carcasa. |
| `utiles/` | Cunas Y36 y Y699 y alineador de dos mandriles. Imprimir dos de cada uno; ver [montaje de las guías](../ala/RELEVAMIENTO.md). |

En `piezas.csv` buscar el **nombre del objeto FreeCAD**. Cada fila indica la ruta, cantidad, mano cuando corresponda, dimensiones y número de tramo. El kit contiene **485 STL distintos**. Imprimir una vez cada STL de la estructura, sin volver a reflejar las semialas. El tren se exporta una sola vez en posición desplegada: la posición recogida y los volúmenes rojos de interferencia son vistas de estudio, no piezas adicionales.

## Preparar la P1S

1. Seleccionar **Bambu Lab P1S** en Bambu Studio. Importar cada STL como **objeto separado**, en milímetros al **100 %**. Centrar en la placa; no usar «escalar para encajar». La pieza más grande está limitada a **210 mm por eje** en su orientación de entrega, frente a los 256 mm nominales de la máquina. Si se distribuyen varias por placa, respetar el área excluida del perfil de la P1S.
2. Con boquilla de 0,4 mm, una capa de 0,16–0,20 mm es un punto de partida. Antes de imprimir las pieles largas, hacer la primera prueba con [la cuaderna media](P1S/estructura/FuselajeEmpenaje/GuiaRadioMedia.stl), una varilla Ø5 real y [un carril de nariz](P1S/estructura/FuselajeEmpenaje/CarrilNarizD.stl) con sus M3. En el laminador la cuaderna debe medir **114,12 × 38,75 × 3,00 mm**. El juego de diseño **no incluye** el error de impresión; corregir el proceso o repasar sólo el agujero que lo necesite.
3. Las chapas con una cara plana llegan apoyadas siempre que la geometría lo permite. Revisar **la vista por capas** de las pieles curvas, el termoformado, muelles, cables, membranas y arandelas finas. Usar soportes o borde de adhesión según la superficie; si el laminador omite una pared, conservar su cota usando lámina o herraje del espesor real.

**Prueba de laminado:** en OrcaSlicer con perfil P1S, PLA, boquilla de 0,4 y capa de 0,20 mm, laminaron sin advertencias la cuaderna media, el carril derecho de nariz y la rueda delantera. En la piel `PielInferiorD_t02de08` el laminador detectó zonas en el aire; con soporte automático normal pasó la comprobación estricta. No se suministra G-code.

## Armar y probar

- Un sufijo `cNN` distingue cuerpos diferentes de un mismo objeto; `tNNdeMM` distingue **tramos de una sola pieza**. Las juntas son cortes planos de espesor cero: no se dejó una ranura, espiga ni solape que cambiara las superficies de prueba. Presentar los tramos en el útil o contra las costillas y unirlos provisionalmente; si hace falta una tira de respaldo, situarla en una cara libre de los encastres. Los costados, largueros y tubos largos se pueden sustituir por material continuo si la prueba necesita rigidez.
- Para reconstruir en CAD la colocación exacta de cualquier tramo, el CSV guarda **la transformación desde el STL local al avión**: `p_avión = R(qx,qy,qz,qw) · p_STL + (origen_x,origen_y,origen_z)`. Los tres útiles tienen como referencia su propio dibujo. No autoalinear los STL por sus orígenes para montar el avión: se trasladaron individualmente a la cama.
- **Cola:** presentar los dos costados, cuadernas guía X=435 y 556, cubierta F11 y fondo F12; pasar ambas varillas antes de cerrar. **Ala:** armar primero la raíz y las uniones, usando tubos y fijaciones reales para probar desmontaje; presentar el tren, los mandos y finalmente las pieles. **Proa:** probar los asientos, el tanque y el motor reales cuando estén disponibles. Para la trayectoria de extracción ver [ala, cabina y tren](../PLAN.md).
- Este juego sirve para comprobar **montaje, accesibilidad, alineación y recorridos**. El plástico segmentado no reproduce la flexión del avión de madera ni la resistencia de sus uniones. La nariz tiene interferencias conocidas entre rueda, pata, collar y caja; el modelo impreso permite examinarlas, no demuestra que el EFLG330 se retraiga. [Estudio de nariz](../tren/NARIZ.md).

`P1S/origen.txt` identifica por SHA-256 el avión usado para esta tirada. Para repetirla en una carpeta nueva, con el Python de FreeCAD: `python3 exportar.py /ruta/nueva --avion /ruta/Curare_40.FCStd`.

**Revisión de esta tirada:** contiene las dos cuadernas guía de cola de contorno completo y los carriles de nariz sin saliente. Las cuñas de entrega son ahora dos piezas únicas: `NBD1.stl` (99,1587 × 60,2546 × 58,3467 mm) y `NBD3.stl` (36,6956 × 65,12 × 20,6005 mm); `NBD2I/D` siguen siendo tacos inferiores separados. No se incluyen los prototipos de cuñas transversales.
