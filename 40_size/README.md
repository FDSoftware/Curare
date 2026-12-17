# Curare 40 · ensamblaje FreeCAD a escala 1:1

Abrir **[modelo/Curare_40.FCStd](modelo/Curare_40.FCStd)**. La carpeta
`modelo/` es la unidad que hay que copiar: junto al maestro van las cinco bases
**Fuselaje, Ala, Mandos, Herrajes y Tren**. Son documentos FreeCAD nativos;
el maestro utiliza enlaces relativos `App::Link`. Se puede abrir y editar una
base sin convertir el montaje en una colección de mallas. Para que un cambio
sobreviva a una regeneración, editar también el generador correspondiente.

El ala abre revestida y el tren, desplegado. Para ver la estructura, ocultar
las `PielSuperior` de cada semiala en `Ala.FCStd`. Para examinar el tren
retraído en `Tren.FCStd`, ocultar `TrenAbajo` y mostrar `TrenArriba`. El cono
MK Ø52 es la envolvente exterior de una pieza comercial; lleva junta de giro
con F1. No incluye hélice ni un modelo de mecanizado interior.

La [maqueta P1S a escala 1:1](../40_size/impresion_3d_1a1/README.md) tiene
dos proyectos de impresión: armazón y servos/tren. El ZIP de STL conserva
también las pieles, la cabina y la envolvente del cono para probar el exterior.

El rebaje lateral para la culata y el escape del O.S. 55AX no está acotado
en el plano MK del motor .40. La proa conserva ahí material de presentación;
el corte definitivo depende de las medidas del motor instalado. El paso de
la varilla de gas y el pozo del tren de nariz son aberturas funcionales.

## Plano y cortes

Fuente: [lámina MK original](../40_size_original/Curare_40_MK_oz6141.pdf).
Las estaciones `u,v` se leen en la imagen de 7098 × 4872 píxeles, a
150 ppp (0,16933 mm/píxel). La relectura del trazo impreso no constituye
una medición sobre un avión físico. El origen del montaje está en el ataque
de la raíz; **X hacia cola, Y a lo largo del ala, Z hacia arriba**, en mm.

Las cuatro pieles usan facetas planas apoyadas en los nudos del perfil. Con
deflexión absoluta de 0,05 mm y angular de 0,5 rad, las superiores pasan de
2310 a 640 triángulos por semiala y las inferiores de 2560 a 902: **9740 a
3084 triángulos** en total. Las caras BRep pasan de 2112 a 1056. Respecto al
loft anterior, el mayor cambio en las secciones muestreadas es de 0,275 mm
en el extradós y 0,215 mm en el intradós.

[Comparación del corte longitudinal y cuatro secciones de proa](proa.png).
Los puntos rojos son lecturas del alzado MK y de la sección frontal A–A,
registrada junto a F1. La sección en el eje no atraviesa los costados; los
cortes de la derecha permiten inspeccionar sus juntas.

## Regeneración y comprobación

Con un Python que tenga FreeCAD, Part, FreeCADGui y PySide6:

```sh
python3 40_size_freecad/ensamblar.py --salida /ruta/nueva/Curare40
python3 40_size_freecad/ensamblar.py --verificar --salida /ruta/nueva/Curare40
python3 40_size_freecad/verificar_pieles.py --ala /ruta/nueva/Curare40/Ala.FCStd
python3 40_size_freecad/verificar_proa.py 40_size/freecad/Fuselaje_Curare_40.FCStd /ruta/nueva/Curare40/Fuselaje.FCStd
python3 40_size_freecad/verificar_desmontaje.py todos --carpeta /ruta/nueva/Curare40
```

En Linux con el Flatpak de FreeCAD, desde la raíz del repositorio, se puede
regenerar en una carpeta nueva así:

```sh
flatpak run --filesystem="$PWD" --command=sh org.freecad.FreeCAD -c '
  export QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1
  export PYTHONPATH=/app/freecad/lib LD_LIBRARY_PATH=/app/freecad/lib:$LD_LIBRARY_PATH
  python3 40_size_freecad/ensamblar.py --salida "$PWD/Curare40_regenerado"
'
```

Los generadores trabajan en mm y no cargan el avión anterior. Las pruebas de
desmontaje reutilizan las rutinas de `40_size/` sobre los sólidos nuevos; la
comparación gráfica usa ambos fuselajes guardados. `vista_proa.py` regenera
la imagen con Matplotlib.
