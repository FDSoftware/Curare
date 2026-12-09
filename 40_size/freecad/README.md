# Ensamblaje Curare 40

Abrir `Curare_40.FCStd` en FreeCAD. El archivo guarda la geometría; para examinarlo no es necesario instalar los generadores. Se abre con la piel superior de la semiala derecha oculta para ver los tubos, los mandos y el cableado. Para cerrar esa semiala, seleccionar `Ala → SemialaD → PielSuperiorD` y pulsar la barra espaciadora. Los ejes están en mm: **X** hacia la cola desde el borde de ataque de raíz, **Y** en la dirección de la envergadura y **Z** hacia arriba.

![Vista del ensamble con la semiala derecha descubierta](vista_montaje.png)

[Fuselaje y empenaje en FreeCAD](Fuselaje_Curare_40.FCStd) · [alzado y frentes de F1–F7 y las dos cuadernas guía de cola](cuadernas_fuselaje.png) · [plantilla A4 de F1–F7 a tamaño real](../fuselaje/cuadernas_1a1.pdf). El archivo independiente abre con `LateralD`, `RefuerzoD` y `Cabina` ocultos para dejar el interior a la vista. Para ver el mismo corte en el avión completo, desplegar `FuselajeEmpenaje` y ocultar esas tres piezas con la barra espaciadora. Las cuadernas `GuiaRadioMedia` y `GuiaRadioTrasera` se sitúan en X=435 y 556 mm; `GuiaRadioGas` es el anclaje de la camisa del acelerador.

[Vista frontal ortográfica medida sobre el archivo guardado](comparacion_frontal_CAD.png) · [comparación con el frontal original y el detalle de montaje](../ala/COMPARACION_FRONTAL.md).

[Detalle de la bancada, la cola y la fijación del ala](detalles_montaje.png). En la vista de detalle se ocultaron los costados delanteros y las piezas WC4 para ver los apoyos y las cabezas de los tornillos.

**Tren E-flite EFLG330:** el grupo `TrenEFLG330` abre con `TrenAbajo` visible. Ocultarlo antes de mostrar `TrenArriba`: son dos posiciones del mismo juego. Al retraer, activar también `CrucesArriba`; cada volumen rojo lleva los nombres del elemento del tren y la pieza que invade. Para aislarlo, ocultar la madera y el tren. Los roces que sólo aparecen a mitad de recorrido están en el [estudio de interferencias](../tren/README.md).

[Detalle de la caja del tren en la semiala](../tren/caja_principal.png) · [sección de NBD3 bajo el borde de ataque](apoyo_NBD3.png).

Las cuñas `NBD1` y `NBD3` son dos objetos independientes, cada uno de una pieza a todo lo ancho del fuselaje. `NBD3` apoya en ambas semialas. Al desmontar el ala hay que combinar el giro con el desplazamiento hacia la cola: un giro inicial de 1° sin desplazarla roza el intradós. El [proyecto de impresión 1:1 para la P1S](../impresion_3d_1a1/bambustudio/README.md) permite presentar esos apoyos en plástico.

[Cortes del intradós, la nariz y la cabina](revision_intradós_proa.png): la línea discontinua reconstruye la piel antes del calado. La sección transversal distingue el piso desmontable y sus apoyos del fondo del vano del tanque. Para regenerar la lámina a partir del FCStd guardado, ejecutar `vista_intrados_proa.py` con Python de FreeCAD y Matplotlib.

En `FuselajeEmpenaje`, `PletinaMotor1` y `PletinaMotor2` corresponden a las dos piezas de dural del O.S. MAX-55AX. Para cortarlas, usar la [plantilla A4 en vista perpendicular a la chapa](../metal/pletinas_OS_55AX_A4.pdf): las vistas del fuselaje proyectan las piezas con el ángulo de montaje. Para regenerar el PDF desde las cotas del CAD, ejecutar `python3 40_size/metal/plantilla_55ax.py` con CairoSVG instalado.

Es un montaje estático a escala, con las superficies en neutro. Para ver la posición de la batería, la controladora y el receptor sin las pieles, consultar la [planta y el alzado del vano](distribucion_electronica.svg). Los centros y el acceso se describen en [el fuselaje](../fuselaje/README.md). Para estudiar el recorrido de las superficies se usan los barridos de [los mandos](../mandos/README.md).

Para reconstruirlo con el Flatpak de FreeCAD 1.1, desde la raíz del repositorio:

```sh
flatpak run --filesystem="$PWD" --command=sh org.freecad.FreeCAD -c '
  export QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1
  export PYTHONPATH=/app/freecad/lib LD_LIBRARY_PATH=/app/freecad/lib:$LD_LIBRARY_PATH
  python3 40_size/freecad/ensamblar.py
'
```

También se puede ejecutar en la consola Python de una instalación con interfaz gráfica:

```python
import sys
sys.path.insert(0, "/ruta/a/Curare/40_size/freecad")
import ensamblar
ensamblar.generar()
```

El generador comprueba las formas en FreeCAD y la integridad del archivo temporal, incluidas las referencias a cada pieza guardada, antes de sustituir el FCStd de salida. `verificar_montaje.py`, ejecutado con el mismo Python de FreeCAD, vuelve a abrir el archivo guardado. Contrasta los siete servos y los tres equipos de aviónica con la lista de compra, y verifica la envergadura, los cuatro mandos del ala, el juego radial en F3 y las interferencias entre fuselaje, herrajes y ala.

Para guardar el avión y el fuselaje independiente en una sola generación, ejecutar con ese mismo Python. El segundo FCStd copia el grupo `FuselajeEmpenaje` del primero, con los carriles y las fijaciones del tren delantero:

```sh
python3 40_size/freecad/ensamblar.py \
  40_size/freecad/Curare_40.FCStd 40_size/freecad/Fuselaje_Curare_40.FCStd
```

**Herrajes de montaje:** `HerrajesF8` contiene dos tornillos de nylon **M4 × 25, paso 0,7**, cada uno con arandela Ø9 × 0,8 y tuerca cuadrada 7 × 7 × 3,2 mm. Hay una fijación por semiala; distancia entre ejes **24 mm**. La cabeza ranurada de apoyo plano entra en el rebaje del intradós; las versiones con pomo grande requieren otro rebaje. El CAD representa la rosca sin hélice. Comprobar el asiento y el apoyo F8/WC4 con la madera real.
