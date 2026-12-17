# Costillas de estabilizador · Curare 60 Hybrid

`costillas.csv` reúne las cotas de las dos alternativas del plano y las
cantidades para ambas manos. Para el cálculo de planchas solicitado, filtrar
`variant_id=p1`.

## Fuente y método

- Fuente primaria: [`../Curare_60_Hybrid_oz12676.pdf`](../Curare_60_Hybrid_oz12676.pdf),
  páginas 1, 2 y 6.
- Para inspeccionar los trazos, desde `60-size/`:
  `pdftocairo -f 6 -l 6 -svg Curare_60_Hybrid_oz12676.pdf hoja6.svg`.
  La comprobación visual se hizo sobre la misma hoja a 1700 px de ancho.
- La hoja 6 mide `3008.33 × 1741.67 pt`. Se midió a escala nativa de la hoja,
  con `25.4/72 mm por punto`; no se calibró con W3 ni con el tamaño de página 1.
- `chord_mm` es la envolvente longitudinal entre los extremos delantero y
  trasero reales del contorno, no el borde de la etiqueta. `height_mm` es la
  envolvente vertical de las curvas del perfil, sin incluir etiqueta/fleco.
  `source_paths` son los índices `root[i]` de la exportación SVG (incluyen
  elementos de definición/grupo en la secuencia).
- Las costillas están en el sector de balsa rotulado **2 mm** en la hoja 6.
  Es el espesor nominal indicado por el plano, no una tolerancia del material.

## Variantes y cantidades

- **p1** (página 1): S1–S7. La vista completa muestra ambas manos; se cuentan
  dos piezas por estación en total, una por mano. La repetición del anidado en
  página 6 no se suma como otra compra. Total: **14 piezas**.
- **p2** (página 2): S4–S11. S7 de p2 es un perfil distinto de S7 de p1.
  S4 y S5 son perfiles complementarios que aparecen juntos en cada raíz; no
  son dos costillas completas alternativas. La cantidad 2 de cada uno es una
  por mano. Total p2: **16 piezas**, alternativa separada y no acumulable a p1.

## Precisión e integración

Encabezado exacto de `costillas.csv`:
`variant_id,costilla,cantidad_total,chord_mm,height_mm,thickness_mm,confidence,source_paths`.

Las cotas se redondean a 0.1 mm. `high ±0.3` indica envolvente vectorial
asignada al contorno y contrastada con el raster; S8 de p2 conserva `medium
±0.6` por la unión de trazos usada en su lectura. Para repartir planchas, las
cantidades de compra son las de p1 (14 piezas); las filas p2 documentan solo la
alternativa geométrica.

## Contornos 1:1 para láser · p1

[`perfiles.svg`](perfiles.svg) mide **148 × 126 mm**. Contiene un único
contorno cerrado por estación, de arriba abajo S1–S7. Para el juego completo
cortar dos de cada uno en balsa de 2 mm, veta paralela a X. Importar al 100 %,
sin ajustar al papel. La cuerda de S1 mide **143,283 mm**. El trazo de
0,05 mm indica la línea de corte, sin compensación de kerf. No es un anidado
para las tablas de 80 mm.

Se aplicó la matriz de cada ruta de la hoja 6 y `25,4/72`, sin escalar a
las cotas redondeadas del CSV. El PDF usa polilíneas y una Bézier cúbica
(S2, ruta 508). Se conservaron las pestañas traseras. Se excluyeron el texto
y los trazos interiores 497, 506, 515, 526, 535, 555 y 544: no cortar esas
marcas como si fueran ventanas. Se recorrió una sola vez cada muesca
repasada y el frente solapado 496/499 de S1. Se unificaron extremos que
diferían hasta 0,0014 mm, priorizando el lateral de la muesca inferior S4.

Cada par de índices de esta tabla identifica un hueco del PDF cerrado
con una recta entre extremos, en orden de recorrido del SVG. Entre
paréntesis, longitud añadida en mm, redondeada a centésimas.

| Pieza | Delante arriba | Delante abajo | Pestaña | Detrás arriba |
|---|---|---|---|---|
| S1 | 495–496 (1,02) | 499–498 (1,02) | 492–493 (1,01) | 493–494 (1,02) |
| S2 | 504–505 (1,01) | 505–507 (1,02) | 508–502 (1,01) | 502–503 (1,02) |
| S3 | 513–514 (1,02) | 514–517 (1,02) | 516–511 (1,01) | 511–512 (1,16) |
| S4 | 522–523 (0,43) | 523–524 (0,43) | 525–520 (1,16) | 520–521 (1,17) |
| S5 | 532–533 (1,01) | 533–534 (1,01) | 529–530 (1,01) | 530–531 (1,17) |
| S6 | 552–553 (0,87) | 553–554 (0,88) | 549–550 (1,16) | 550–551 (1,16) |
| S7 | 540–541 (0,87) | 541–542 (0,88) | 543–538 (1,01) | 538–539 (1,16) |

**Ajuste del larguero:** los fondos de las muescas miden unos **5,934 mm**
en X, frente a los **6,5 mm** rotulados en hoja 1. El SVG conserva las
muescas originales. Probar el encaje con el listón real antes de cortar
el lote. El CAD representa largueros ajustados a esos fondos, de 3 mm de
alto, incluido el fondo superior inclinado de S5.

## Modelo de montaje (`modelo.py`)

Con el Python de FreeCAD, `piezas()` devuelve 30 sólidos `Part.Shape` en mm,
sin crear un documento: `S1`…`S7`, `EstabAtaque`, `EstabFalsoAtaque`,
`EstabSalida`, `EstabLargSup`, `EstabLargInf`, `PuntaEstab` y `Elevador`
con sufijo `D` (+Y) o `I` (−Y), más `Deriva` y `Timon`.

**Registro con el ala.** Coordenadas en puntos de la hoja 1, medidas desde
arriba a la izquierda. El centro del frente de la raíz alar teórica es
(1153,70; 2380,46), por los trazos 1133 y 1411. Se nivela su cuerda de 1°
y se descuenta el retroceso de W3 (1226,66 − 1215,25 pt en planta).
La cuerda de S1 tiene también 1° en papel (2037, 2065): incidencia relativa
cero. Así, el frente de S1 (3439,50; 2133,71) queda en **X=800,71,
Z=101,11**, y el ataque modelado en X=791,21 (791,00 al medir el alzado).
La bisagra teórica está en X=950,51. No aplicar otra rotación ni traslación
si el montaje usa `ala/generar.py`. Cotejar el asiento con los costados.

**Estabilizador.** Se toman las caras interiores de la planta (1329,
1911–1916, 1978–1999): 0; 49,88; 99,75; 149,62; 199,50; 249,42; 304,03 mm
desarrollados. Se interpreta la cota de banco 110 del croquis 1236–1240
como alzada con un panel apoyado hasta S7, sin taco. El semianhedro del
eje se estima en `asin(110/306,03)/2 − atan(4,1/306,03)` = **9,77°**,
corrigiendo el afinamiento de las semialturas. Confirmar dónde se toma
la cota antes de hacer la plantilla. S1 es vertical, las demás normales
al panel. Se alinean las salidas de las costillas y se interpolan los
listones entre sus caras; el ataque no es una recta exacta.

Las costillas son extrusiones de los mismos contornos SVG mediante
`../trazados.py`, con espesor p1 del CSV. El frente está en X=2 del SVG;
`data-axis` es la ordenada media de la envolvente, `data-chord` la cuerda
y `data-spar` los pares X/Z de los fondos superior e inferior respecto
del frente y ese eje, Z positivo arriba. Mantener estos datos coordinados
si se edita el trazado. Los bordes usan los nominales de
`../compras/listones.csv` (3 y 6,5 mm de ataque, salida de 6,5).
Elevadores según 1979, con bisel y espesor
estimados; tacos facetados según 1909. Sin piel, fibra, bisagras ni mandos.

**Vertical.** Envolvente maciza de la parte visible sobre el asiento
(859, 864–876), curvas poligonales y espesor supuesto de 10 mm. El timón
neutro usa el contorno 866, 869 y 872 y una cuña de 8,9 a 1,26 mm según
1682/1684. No se reproduce el entramado ni la prolongación del poste
dentro del fuselaje. Modelo para presentación, no para corte ni para
comprobar deflexiones.
