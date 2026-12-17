# Curare 60 · Flexión de las bayonetas

[Alcance histórico: ala W4 de 232 mm](Ala_W4.FCStd), copia fija usada por
[este script](bayonetas.py). Los resultados y la geometría describen sólo
esa configuración; no son aplicables al nuevo montaje de 684 mm ni validan
su unión, apoyos o reparto de carga. Los tramos de tubo de 500 mm descritos
más abajo no sirven como referencia de longitud ni de dimensionamiento para
el montaje de 684 mm.

[FreeCAD FEM](Bayonetas.FCStd) · [Entrada de CalculiX](tubos.inp) ·
[Resultados numéricos](resultados.csv) · [Script](bayonetas.py)

[Comparación local de las costillas W3/W4 con y sin contrachapado](apoyos/README.md).
Es un segundo cálculo que utiliza las fuerzas de este caso base sobre las
costillas. No realimenta el reparto de carga entre las bayonetas.

Con **3,5 kg y 6 g hipotéticos**, la bayoneta de Ø12/10 es la más exigida
si ambas trabajan juntas. A 18 mm de la junta, CalculiX da **±306 MPa**
en la delantera y **±204 MPa** en la trasera. Si la delantera toma toda
la carga, sube a **±385 MPa** en esa misma sección. **No hay un margen
de resistencia demostrado para los tubos de AliExpress.**

![Tensión longitudinal y desplazamiento de cada medio tubo](flexion.png)

## Qué se puede comprar y qué datos faltan

Diámetros exterior/interior en mm. En los resultados públicos de AliExpress
consultados el 15/12/2026 aparecen las siguientes variantes. La página de
compra se carga dinámicamente; verificar la opción seleccionada, disponibilidad
y envío a Argentina. Con 500 mm se pueden cortar dos tramos de 232 mm y
quedan 36 mm en total antes de descontar los cortes.

| Anuncio | Medida visible en el índice | Datos identificables |
|---|---|---|
| [AliExpress 1005002264029045](https://www.aliexpress.com/item/1005002264029045.html) | `12x10x500mm` | Dos tubos, 3K, sarga mate |
| [AliExpress 1005008302772844](https://www.aliexpress.com/item/1005008302772844.html) | `8x6x500mm 2pcs` | Dos tubos, 3K, tejido plano mate |
| [AliExpress Sparkhobby 4000601057209](https://www.aliexpress.com/item/4000601057209.html) | `8x6`, largo 500 mm | Tubo para aeromodelismo |

No pude verificar una ficha de ensayo del tubo terminado para estos anuncios.
«3K» describe el número de filamentos del haz. El tejido visible no identifica
las capas internas, el contenido de resina ni la resistencia a compresión.
Pedir al vendedor, **para cada diámetro y lote**, tolerancias, ovalidad,
secuencia de capas, módulo y resistencia longitudinal en flexión, tracción
y compresión, y carga de aplastamiento radial. Pedir el método de ensayo,
luz, probeta y si cada cifra es típica o mínima. Para las [vainas](../compras/README.md#vainas-y-refuerzos-en-argentina)
medir el exterior real: 0,20 mm es el juego **diametral** objetivo.

### Referencias de otro proveedor

Easy Composites publica datos **típicos** para las dos medidas. No los
garantiza como mínimos y no se pueden atribuir a los vendedores anteriores.

| Familia | Módulo longitudinal | Resistencia longitudinal |
|---|---|---|
| Enrollado 0°/90° con acabado tejido, [12/10](https://www.easycomposites.co.uk/12mm-10mm-woven-finish-carbon-fibre-tube), [8/6](https://www.easycomposites.co.uk/8mm-woven-finish-carbon-fibre-tube), [ficha](https://media.easycomposites.co.uk/datasheets/EC-TDS-Carbon-Fibre-Woven-Finish-Tube.pdf) | Tracción 64 GPa | Tracción 650 MPa; no informa compresión ni flexión |
| Pultruido unidireccional, [12/10](https://www.easycomposites.co.uk/12mm-pultruded-carbon-fibre-tube), [8/6](https://www.easycomposites.co.uk/8mm-pultruded-carbon-fibre-tube), [ficha de familia](https://media.easycomposites.co.uk/datasheets/EC-TDS-Carbon-Fibre-Pultrusions.pdf) | Tracción 28–40 GPa; flexión 20–30 GPa | Tracción 400–500 MPa; compresión 200–320 MPa; flexión 250–400 MPa |

La demanda nominal de compresión en la raíz del Ø12/10, unos **321 MPa**,
ya alcanza el extremo alto del intervalo típico de compresión del pultruido.
No elegiría esa alternativa por su cifra de tracción. Para el enrollado,
dividir 650 por 321 tampoco da un coeficiente de seguridad: falta el dato
de la cara comprimida y la respuesta al contacto con la vaina.

## Qué representa el modelo

El script lee diámetros, posiciones y largos de `Carbono12` y `Carbono8` en
[el ala W4 archivada](Ala_W4.FCStd). Modela los 116 mm de cada
tubo a la derecha de la junta. Inmoviliza la sección Y = 0 como referencia
ideal de flexión. El tubo real es continuo y extraíble; **no hay un
empotramiento físico en ese plano**. La flecha es el desplazamiento vertical
medio de los nodos del extremo del tubo respecto de esa referencia, no la
flecha de la punta del ala ni el movimiento relativo dentro de la vaina.

- Carga elíptica idealizada sin alivio por la masa del ala: por semiala
  `F = m·g·n/2 = 102,97 N`, `M = F·4·812,8/(3π) = 35 521 N·mm`.
  El caso base reparte ambas magnitudes según `EI`, con igual módulo,
  `I = π(D⁴−d⁴)/64`: 79,3 % y 20,7 %. Es un reparto **impuesto** que
  presupone igual curvatura para distribuir el momento.
- Se aplican dos fuerzas verticales por tubo, distribuidas en anillos
  exteriores. Para el par de tubos `Fb = (M−a·F)/(b−a)` y `Fa = F−Fb`.
  En W3/W4 (`a = 37,5`, `b = 112,5 mm`) suman **−319 y +422 N**.
  Si la guía de raíz en Y = 6 mm reemplazara W3, serían **−225 y +328 N**.
  Son cargas equivalentes sobre los tubos, no reacciones de contacto
  calculadas sobre la madera. La separación de 85 mm en X no entra en ese brazo.
- Estática lineal, sólidos hexaédricos cuadráticos C3D20R, material isótropo
  equivalente, `ν = 0,30` supuesto. En el caso base se usa el módulo de
  tracción de 64 GPa como aproximación de rigidez. Los casos 20 y 30 GPa
  exploran el intervalo de flexión de la otra familia. Ninguno representa
  el laminado capa por capa ni reproduce su rigidez al corte de forma fiable.

### Resultados de CalculiX 2.23

Cada par de valores corresponde a **delantera / trasera**. `|Syy|` se
evalúa en los dos polos exteriores de la sección Y = 18 mm, alejada del
empotramiento y de las líneas de carga. Tracción abajo y compresión arriba.

| Caso | E equivalente | \|Syy\| a 18 mm (MPa) | Flecha a 116 mm (mm) |
|---|---:|---:|---:|
| W3–W4, ambos tubos | 64 GPa | 305,7 / 203,8 | 4,43 / 4,40 |
| Guía–W4, ambos tubos | 64 GPa | 281,3 / 187,5 | 3,86 / 3,83 |
| W3–W4, sólo delantero | 64 GPa | 385,5 / — | 5,59 / — |
| W3–W4, ambos tubos | 30 GPa | 305,7 / 203,8 | 9,45 / 9,38 |
| W3–W4, ambos tubos | 20 GPa | 305,7 / 203,8 | 14,18 / 14,07 |

Al variar juntos los módulos sin cambiar las fuerzas, la tensión de este
modelo lineal se mantiene y la flecha varía inversamente con E. Las flechas
mayores requieren revisar la hipótesis de pequeños desplazamientos.

**Controles numéricos.** En el caso base, las reacciones suman −102,97 N
y −35,52 N·m. Al pasar de 720 a 5760 elementos (32 064 nodos en la fina),
la tensión de control cambia menos del 1,7 % y la flecha menos del 0,03 %.
La viga de Euler–Bernoulli predice 304,0 / 202,7 MPa en esa sección y
4,385 mm en ambos extremos **con las mismas dos fuerzas puntuales por tubo**.
Igualar fuerza y momento en la raíz no reproduce la deformación del ala
bajo sustentación distribuida. En Y = 0, la tensión nominal `M·D/(2I)` con
el momento repartido es 320,8 / 213,8 MPa. Los picos nodales de la sujeción
suben de 417 / 259 a 447 / 278 MPa al refinar. Son sensibles a la restricción
y a la malla; no representan una resistencia ni un máximo físico validado.

**Qué falta para decidir.** No se simularon el contacto con 0,10 mm de
juego radial, la ovalización bajo presión localizada, las vainas, anillos
de epoxi, costillas, refuerzos, largueros, fijaciones ni torsión o fatiga.
Medir rigidez y carga de rotura en muestras del lote, contrastar con un
ensayo estático de la junta instrumentada y verificar el reparto de carga
antes de aceptar los 116 mm de inserción o la hipótesis de 6 g.

## Reproducción

Con Python de FreeCAD 1.1.4, FEM con VTK, PySide6, sesión gráfica y `ccx`
en el PATH, desde `60-size/` y con una ruta de salida inexistente:

```sh
python3 fem/bayonetas.py /ruta/nueva --masa 3.5 --g 6 --e-gpa 64 --gui
```

Sin `--gui` se puede calcular sin pantalla. Cada subdirectorio conserva
la entrada, las reacciones `.dat`, el campo `.frd` y `ccx.log`. Para
resolver sólo el caso base, copiar `tubos.inp` en un directorio vacío y
ejecutar allí `ccx tubos`. El FCStd entregado contiene la malla y el
resultado base importado. En `Pipeline_Results` el campo es `Stress yy
component`; si la escala aparece en Pa, `4,466e+08 Pa = 446,6 MPa`.
Para cambiar cargas y volver a resolver, utilizar el script.
