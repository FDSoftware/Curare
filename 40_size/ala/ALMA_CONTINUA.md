# Alma continua ranurada para el ala

## Alcance y precedentes leídos

Estos manuales muestran uniones de ala con una pieza longitudinal ranurada que recibe costillas, y sirven como precedentes de **montaje**, no como cálculo de resistencia para Curare. Los textos citados están en las páginas indicadas del propio manual:

| Manual y fuente primaria | Texto de armado y lectura práctica |
|---|---|
| [Great Planes PT-60, Construction Manual (PDF)](https://www.greathobbies.com/manuals/g/gpm/gpma0119.pdf), p. 21, pasos D3 y D5–D11. Manual del fabricante, alojado por Great Hobbies. | D3: “Insert the die-cut 1/8" balsa slotted web into the spar groove”; D5: “Insert an R-5 into the end slot, then slide it (and the slotted web) until the rib is flush with the spar end.” Después se añaden los largueros delantero superior e inferior y se pegan las uniones de costilla, larguero y alma. Es el precedente más directo de una placa de **balsa** ranurada y montada con costillas. No se toma el texto como prueba de que esa alma tenga veta longitudinal: el manual no lo especifica en esos pasos. |
| [Stevens AeroModel S-Pou! 300, Build Instructions (PDF)](https://www.stevensaero.com/download/pdf/SAK-SPOU300.pdf), pp. 16–18, pasos 41–51. | P. 16: “Assemble the main spar W1 from parts W1a and W1b” y encajar W3/W4 en las ranuras de los largueros. P. 18: W5 entra en la siguiente ranura de profundidad completa; W8/W9 entran en ranuras del larguero y del borde de ataque. Es un sistema de piezas intertrabadas que controla posición y escuadra. El manual no permite atribuirle a W1 una especie de madera o veta concreta. |
| [Stevens AeroModel SkyBoy 600, Build Instructions (PDF)](https://www.stevensaero.com/download/pdf/SAK-SKYBOY600.pdf), pp. 33–35. | P. 33 arma el larguero principal W1 y ajusta costillas R1/R2 a sus ranuras; también coloca un listón inferior en las muescas de R1. P. 34 coloca el listón superior en las muescas superiores de las costillas; pp. 34–35 completan riostras y larguerillos. Es útil para el detalle de **largueros superior e inferior**, aunque no demuestra que el alma sea una sola lámina continua ni especifica aquí la veta de W1. |

Los manuales coinciden en la utilidad de las ranuras y el montaje en seco antes de encolar, pero no son intercambiables en material ni en estructura. Ninguno valida directamente las dimensiones o la resistencia de la solución definida aquí para Curare.

## Contraste: almas separadas entre largueros

En el CAD anterior había once piezas de balsa de 2 mm con veta vertical entre las costillas de cada semiala. Era un sistema de almas por vano, de uso habitual, pero obligaba a ajustar y pegar 22 piezas por separado. El nuevo [despiece del ala](RELEVAMIENTO.md) conserva los listones superior e inferior de 5 × 10 mm; las ranuras del alma posicionan las costillas antes de colocar esos listones.

La diferencia importa: la veta vertical de las almas separadas ofrece una trayectoria para el esfuerzo de cortante entre los largueros superior e inferior, mientras que en el alma de abedul el laminado cruzado y el encastre de costillas conforman otra solución. No se debe girar la recomendación de veta vertical y presentarla como evidencia a favor de un alma continua de balsa con veta a lo largo de la envergadura.

## Solución de diseño elegida para Curare (no es una descripción del MK)

La solución elegida es una **alma continua de contrachapado de abedul de 3 mm**, a cortar de una placa de 920 × 600 mm. Orientar el eje largo (920 mm) a lo largo de la envergadura, verificando la dirección de las chapas exteriores en el material recibido. Ranurar el alma para encastrar las costillas y alojar los largueros superior e inferior; completar el resto de la estructura con la balsa de 900 × 80 mm confirmada por el usuario. El contrachapado cruzado ofrece capas con direcciones alternadas, por lo que se elige frente a una placa de balsa de veta longitudinal para reducir la tendencia de los dientes/ranuras a abrirse en una sola dirección de fibra. Esto es la razón de selección, no un resultado de ensayo ni garantía de que la pieza no se raje.

Cada mano ocupa unos **702,1 × 33,6 mm** en el tablero: `AlmaContinua_D` y `AlmaContinua_I` salen juntas del [abedul de 3 mm](../laser/tableros/tablero_abedul_3mm_01.svg). La ranura abre hacia el **intradós en el alma** y hacia el **extradós en la costilla**. En posición de vuelo, sujetar las costillas con sus muescas hacia arriba y bajar el alma desde arriba. También puede invertirse el conjunto, sujetar el alma en la mesa y bajar las costillas una por una. No se enhebran desde la puntera.

Probar primero el encastre en retales del espesor real. Montar en seco sobre las guías y comprobar escuadra, perfil y ausencia de alabeo; comprobar también que entran las vainas en las tres costillas de raíz. Presentar los dos listones continuos de 5 × 10, superior e inferior, antes de dar cola y mantener las referencias hasta que cure.

`verificar_alma.py` mide **3,000 mm de espesor normal** y comprueba los 12 encastres y el contacto con ambos listones en cada vano. El canto interior del listón requiere hasta **0,28 mm de cepillado** según la sección. Desde Y=625 el eje sigue recto para que el abedul pueda cortarse plano: en W13 queda **3,17 mm** desplazado respecto del trazado anterior.

**Límite:** las ranuras reducen la sección neta. El ajuste geométrico no demuestra la resistencia del conjunto; quedan por verificar la madera y el pegado reales, la masa del ala terminada y su comportamiento bajo carga.
