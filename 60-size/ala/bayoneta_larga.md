# Curare 60 · Bayonetas hasta W7

[Detalle FreeCAD](Bayonetas_W7.FCStd) · [Generador de la unión](union.py) ·
[Montaje completo](../Curare_60_assembly.FCStd) · [Plantillas y montaje](../README.md#unión-de-semialas)

En [OpenSCAD](../Curare_60_assembly.scad) elegir `vista = "larga"` y F5.
Desactivar `mostrar_vainas` para ver el carbono. Se recortan los largueros
en Y = ±400 mm sólo para la vista. El [script de detalle](estudio_largo.py)
extrae las piezas del mismo montaje de FreeCAD y quita el grado de incidencia.

**El Curare 60 lleva dos tubos rectos de 684 mm**. El delantero pasa por
delante del larguero y ambos están 3 mm más altos que en la unión corta.
La inserción pasa de 116 a 342 mm por semiala (42,1 % de 812,8 mm), hasta W7.

![Vainas hasta W7, largueros y tren recogido](bayonetas_W7.png)

Tanto el [40 del repositorio](../../40_size/ala/ala.py) como el
[40 modular](../../40_size_freecad/ala/ala.py) indican `TUBE_LENGTH = 178`
y `SLEEVE_LENGTH = 89.5`. Son dos tubos desmontables Ø12/10 y Ø8/6.
El 60 llevaba tubos de 232 mm. Prolongarlos sobre sus ejes anteriores
haría chocar la vaina Ø14 con el larguero inferior a unos 181,6 mm.

| Ala nivelada | Anterior W4 | Montaje W7 |
|---|---:|---:|
| X delantera / trasera | 89 / 174 | 65 / 174 mm |
| Z de los dos tubos | 2 | 5 mm |
| Entrecentros de guía | 85 | 109 mm |
| Largo de cada vaina | 116,5 | 342,5 mm |
| Estaciones atravesadas | W3–W4 | W3–W7 |

Se mantienen 0,10 mm de juego radial y 0,50 mm al fondo. El nervio de la
guía queda bajo el anclaje M3. El refuerzo de W3 empieza en X = 55,5 para
librar el soporte del tetón; el de W4 empieza en X = 48. Los nuevos pasos
Ø14,3 y Ø10,3 son paralelos a Y con el diedro ya presentado. **No reutilizar
los SVG ni la guía impresa de la opción corta** para esta variante.

| Material mínimo entre taladro y canto | Delantero | Trasero |
|---|---:|---:|
| W3 | 8,50 | 8,91 mm |
| W4 | 13,43 | 11,08 mm |
| W5 | 11,41 | 9,81 mm |
| W6 | 7,34 | 6,61 mm |
| W7 | 3,12 | 3,42 mm |
| Placa de W3 | 2,20 | 4,20 mm |
| Placa de W4 | 4,00 | 6,00 mm |

Se añade una placa de contrachapado de abedul de **1,5 mm por semiala
en la cara interior de W7**, entre X = 45 y 190 mm. Por fuera, el refuerzo
invadiría el tope delantero. Por dentro hay que copiar el asiento de la
placa del tren y las dos muescas de larguero. La superficie común con W7
es de 4812 mm² por lado; la separación al tope delantero queda en 3,45 mm.

La vaina delantera queda a 6,48 mm
del larguero superior y 13,99 del inferior. La guía queda a 0,50 mm del
soporte delantero. El detalle incluye las seis placas y los veinte anillos
de epoxi entre las vainas y la madera. El control geométrico se hace en el
montaje completo, con el tren recogido y sin las pieles.

Se añaden 25,56 cm³ de carbono y 28,37 cm³ de vidrio/epoxi. A densidades
supuestas de 1,55 y 1,85 g/cm³ serían **92 g adicionales** sólo en tubos y
vainas. Se necesitan tramos de más de 684 mm; no sirven los de 500 mm.

El mayor brazo puede reducir las fuerzas locales de apoyo, pero no reduce
el momento externo en la raíz. Falta validar el refuerzo de W7, su unión
con los largueros y el contacto en todas las estaciones, y verificar el tren
en movimiento. El [FEM base](../fem/README.md) corresponde sólo a W4.

Con el Python de FreeCAD en sesión gráfica desde `60-size/`:

```sh
python3 ala/estudio_largo.py Curare_60_assembly.FCStd /ruta/nueva/Bayonetas_W7.FCStd
```
