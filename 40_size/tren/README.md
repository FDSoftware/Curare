# E-flite EFLG330 en el Curare 40

En el [ensamblaje FreeCAD](../freecad/Curare_40.FCStd) se pueden alternar `TrenAbajo` y `TrenArriba`. El grupo `CrucesArriba` guarda en rojo los volúmenes de interferencia a 90°. Para ver un cruce aislado, ocultar los elementos que lo rodean y activar el objeto identificado por el par de nombres.

![Posición desplegada, casi recogida y recogida](barrido.png)

## Qué representa el estudio

Los [principales](PRINCIPALES.md) y la [nariz dirigible](NARIZ.md) siguen los croquis acotados de Horizon. El modelo conserva los soportes y cortes del avión para detectar qué habría que adaptar. Las longitudes instaladas de las patas, el tamaño de las espiras y la posición exacta del pivote son aproximados. Los tres neumáticos tocan el mismo plano, **Z=−113,575 mm**, con el avión nivelado y sin compresión. La posición retraída de una rueda no garantiza que pueda pasar por el hueco durante el recorrido.

- **Principales:** cada par de carriles se prolonga de W6 a W8, con los ejes en X=125/155 y los taladros en |Y|=212/235. W7 y los dos refuerzos laterales dejan un paso abierto hacia el intradós para el motor. La [plantilla 1:1](../ala/calado_principales_1a1.svg) sirve para transferir el hueco a la piel ya conformada.
- **Nariz:** la posición de la unidad completa, el patrón de los dos carriles sobre NBD2 y los límites del barrido están en [el estudio de la nariz](NARIZ.md). El modelo del brazo es una aproximación en neutro; faltan la dirección girada y el varillaje.
- La rueda delantera centrada invade la pata y el collar de apoyo del eje ya desplegada. El primer cruce con la **caja** en el muestreo es a **75°** (117,17 mm³) y llega a **4912,60 mm³ a 90°**. Los volúmenes rojos explican por qué esta instalación no está lista para fabricar.
- **Ruedas:** en el CAD hay dos [Du-Bro 225SL](https://www.dubro.com/products/super-lite-wheels?variant=39705740640340) (Ø57,15 × 19,8) y una [200SL](https://www.dubro.com/products/super-lite-wheels?variant=39705740607572) (Ø50,8 × 17,5). La holgura durante el movimiento se mide contra la piel y los soportes por separado. Ver [precios, cantidades y eje EFLG304](../laser/TABLEROS.md#ruedas-candidatas-para-presentar-en-cad-no-compradas).

## Verificación

El [listado de interferencias](interferencias.csv) recoge por ángulo los cruces de más de **0,05 mm³** con la estructura del ala y fuselaje, los mandos, las reservas de equipos y la galga del vano del tanque. Incluye también rueda y eje contra su caja, y rueda contra su pata. Los solapes del muñón, brazo y carcasa se tratan en [la nota de nariz](NARIZ.md). Son 19 posiciones de 0 a 90°, cada 5°, en dirección recta; el despeje de la rueda a la piel principal se mide cada 0,5° en todo el recorrido. La galga representa espacio reservado, no un tanque comercial medido. Los neumáticos son envolventes cilíndricas; la deformación, los collarines y el cableado del tren quedan por presentar.

Para repetir el estudio, usando el Python de FreeCAD del [generador principal](../freecad/README.md), ejecutar desde la raíz:

```sh
python3 40_size/freecad/ensamblar.py
python3 40_size/tren/verificar.py
python3 40_size/tren/vista.py
```
