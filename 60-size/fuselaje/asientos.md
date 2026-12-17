# Asientos de cabina y deriva · Hybrid 60

[Perfil de cabina](cabina.png) · [Perspectiva](cabina_oblicua.png) · [Perfil de cola](cola.png)

![Perfil continuo desde el capó hasta el dorso](cabina.png)

Entre las estaciones 213 y 217,1753 el perfil bajaba de Z = 126,89 a
119,59 mm. Ahora sube de **126,40 a 127,54 mm**. El remate, los dos marcos
y la cúpula se cortan de una sola superficie curva. Así se elimina el
escalón de 7,30 mm y la cúpula sigue siendo desmontable.

![Comparación en la misma perspectiva: antes arriba y después abajo](cabina_comparacion.png)

## Integración

En [ensamblar.py](../ensamblar.py), `asientos.ajustar` recibe las formas
del empenaje ya transformadas a las coordenadas del montaje.
Se reemplazan `TapaProa`, `Cupula`, `Dorso` y `Deriva`; se añaden
`MarcoCabina` y `MarcoTrasero` como cubierta. `F4` está en **Cuadernas**;
`AsientoDeriva`, `PosteCola` y `PatinCola` en **Cola**, con la deriva. No repetir la
incidencia al registrar la deriva. `encajes.ajustar` mecaniza los encuentros
con la estructura y `capo.adaptar` deja el `RemateCabina` y los costados
desde X = −222. Ejecutar `asientos.validar` después de esos mecanizados.

## Referencias y decisiones

Las coordenadas `(u,v)` son mm en la hoja 1, con origen superior izquierdo;
`(X,Y,Z)=(u-X0,Y,Z0-v)`. Los trazos se numeran desde 1, contando sólo
los elementos `path` hijos directos de la raíz del SVG de
`pdftocairo -f 1 -l 1 -svg Curare_60_Hybrid_oz12676.pdf hoja1.svg`.

- **Delante:** el capó impreso termina en Z = 120 mm, por encima de la
  línea del panel de madera original. Tras los 0,5 mm de junta, el remate
  prolonga su sección de 72 mm de ancho y esquinas R6, con una pendiente
  central de 0,255 mm/mm a ambos lados de la junta. La inclinación
  del parabrisas se adapta hasta recuperar la curva del plano en `u=270`.
  El pie del marco conserva el vértice `(227,8252;740,6137)` del costado.
- **Cúpula:** las tres Bézier del alzado 2181–2183 pasan aproximadamente
  por `(217,16;720,25)`, `(270,24;700,10)`, `(332,00;693,27)` y
  `(416,90;695,17)`. Las secciones intermedias siguen el alzado con
  hombros Bézier tangentes a los flancos y a la coronación. La sección
  transversal es una propuesta de forma, no una cota del plano.
  En la malla de OpenSCAD a `Y=1`, la diferencia vertical máxima medida
  frente a los trazos 2182 y 2183 fue de 0,09 y 0,19 mm respectivamente
  (100 muestras por curva, `t=0…0,99`). El primer tramo se adapta al capó.
- **Detrás:** el corte inclinado 846/1172 pasa de `u=406,5283` al pie a
  `416,9` arriba. El marco comparte su última sección redondeada con el
  dorso en `u=417`. Se mecaniza alrededor de F2a/b, costados, refuerzos y
  apoyos bajos. Se descartan los recortes sueltos bajo las pestañas de F2.
- **Cola:** el asiento sigue el pie de la deriva modelada (864, 859), el
  canto de los costados desde F4 (1175) y apoya sobre el poste fijo
  (860, 873). La lengüeta entre `u=1076,11` y `1081,95` entra en la U de `F4`.
  La semianchura del cuerpo se aproxima por 16,5 / 11,5 / 5 mm.
  Se vacían los alojamientos con los dos costados y la geometría montada de
  ambas S1, ataque, falso ataque, larguero superior y salida. Se biselan los
  dos cantos posteriores fijos desde `|Y|=3,5` hasta 5 mm, sin rebajar la
  coronación ni desplazar la bisagra. El bisel evita que el timón toque
  tanto la deriva original como la prolongación del poste a 40°.

## Armado de la cola sin dorso

**Cortar una sola [F4 enteriza](F4.svg) en contrachapado de álamo de 3 mm.**
Sustituye a la F4 de `cuadernas.svg`. La nueva plantilla conserva las
pestañas y los cuatro pasos redondos del Hybrid. La cabeza de 29 mm de
ancho incorpora la U de la deriva y cuatro pasos cerrados para las varillas.
Quedan 2 mm de madera entre cada paso cuadrado y el canto exterior.

En FreeCAD ocultar `Dorso` y `CostadoD` para ver F4 en verde. En OpenSCAD
elegir `vista="encastre_F4"`, desactivar `mostrar_varillas_F4` y `mostrar_costados`
y subir `levantar_deriva` a 16 mm para ver el [detalle de los pasos](abierto.png).
En `vista="cola"`, `mostrar_dorso=false` oculta sólo el dorso.

![F4 enteriza: pasos libres, varillas a ras y asiento colocado](union_F4.png)

1. Antes de cerrar los costados, presentar F4 a escuadra. Marcar en cada
   cara interior la cajera de la cabeza: 3 mm de ancho desde el borde superior
   hasta `Z=79` (unos 24 mm hacia abajo), entre `X=668,92` y `671,92`.
   Rebajar hacia `|Y|=14,50`: profundidad de 1,99 a 2,12 mm según la
   curvatura del costado de 5 mm. No atravesarlo.
2. Pasar las dos varillas altas y las dos bajas de **5 × 5 mm** por F3
   hacia F4. Presentar todo en seco antes de encolar. Los pasos láser
   corresponden a la cara delantera. Para seguir la inclinación, repasar
   con lima los cantos inferior e interior hacia la cara trasera: en los
   altos, hasta 0,15 mm abajo y 0,07 mm hacia el eje; en los bajos, 0,09
   y 0,08 mm. Ajustar al material real. Dejar las cuatro puntas al ras de
   la cara trasera de F4, 3 mm más atrás que en la versión a tope.
3. Con el [poste y el patín](#poste-y-patín-de-cola) ya en su sitio, presentar
   el estabilizador unido desde arriba, con la incidencia y el
   anhedro del plano. En ambos costados abrir hacia arriba el extremo del
   alojamiento del borde de salida y repasar por dentro el alojamiento de
   la pestaña de S1. Ajustar en seco antes de encolar. Las costillas y
   listones conservan su perfil.
4. Bajar el asiento con la deriva. Su lengüeta central entra en la **U de
   10 mm de ancho por 8 de profundidad**, toca el fondo y hace tope contra
   la cara posterior de F4. Los alojamientos del larguero superior y
   del falso ataque se abren por debajo. Comprobar el apoyo sobre los dos
   costados y las S1, y la perpendicularidad de la deriva antes de encolar.
5. Cerrar el dorso alrededor de la unión. `Dorso` representa la envolvente
   del revestimiento. La cola se puede presentar sin usarla como apoyo.

Las cotas del encastre son nominales, sin compensación de corte. Probar
la ranura en un retal con el espesor real de la lengüeta. Las superficies
de contacto del CAD no determinan la resistencia de la unión encolada.

**Ajuste de los costados para el estabilizador.** Los dos repasos de
`encajes.py` se hacen después de presentar la raíz y marcar su huella.
En coordenadas del montaje, el repaso de S1 es interior (`X=931,50…931,65`,
`|Y|≤2,10`, desde `Z=75,75`); no atravesar el costado. En la salida se
retira el labio entre `X=951,60…953,25` **sólo desde Z=86,60 hacia arriba**.
Conservar el apoyo inferior. Estas coordenadas corresponden al lateral
ya curvado, no al SVG plano.

| Contacto sin `Dorso` | Área nominal (mm²) |
|---|---:|
| F4 → costados I / D | 320,40 / 322,07 |
| F4 → varilla alta / baja, por lado | 30,35 / 30,28 |
| F4 → asiento, U y cara posterior | 174,70 |
| Asiento → costado, por lado | 575,99 |
| Asiento → S1, por lado | 1166,88 |
| Costado → S1 / borde de salida, por lado | 62,64 / 36,04 |

`verificar.py archivo.FCStd --desmontaje` comprueba seis posiciones en los
últimos 5 mm de entrada de cada varilla y 11 posiciones por etapa vertical, desde
90 hasta 0,05 mm por encima del asiento. El estabilizador se presenta
como un solo conjunto de 26 sólidos, sin los mandos móviles.

## Poste y patín de cola

![Perfil de cola antes y después, sin el estabilizador](talon.png)

En `vista="talon"` se oculta el estabilizador para ver el empalme. La
abertura horizontal es su alojamiento. La separación inclinada detrás
del poste corresponde al giro del timón.

El poste anterior tenía un frente vertical: al pie quedaban 5,65 mm hasta
`FondoCola`. Ahora `PosteCola` sigue los cantos de los costados desde
`Z=89,3253` hasta `Z=30,0934`. La unión horizontal con `AsientoDeriva`
permite bajar éste sin enganchar los laterales. El patín recupera el
contorno inferior del trazo 873 de la hoja 1, adaptando la punta delantera
al fondo. El perfil mide 136,19 mm en X y llega a `Z=3,94`, unos 1,02 mm
por debajo del punto más bajo del timón neutro en el alzado.

1. Cortar los dos perfiles de [Talon.svg](Talon.svg) por separado, con la
   veta en el sentido largo de cada pieza. Los 10 mm de espesor de balsa
   se proponen para igualar el ancho de la deriva; el alzado no los acota.
2. Ajustar el extremo de `FondoCola` al ángulo del poste. Encolar el poste
   a ambos costados y al fondo; encolar el patín por debajo contra el fondo
   y el frente del poste. Presentar después el estabilizador y la deriva.
3. Prolongar por ambos cantos traseros del poste el bisel de 45° del
   asiento, dejando unos 7 mm centrales. Probar el giro con las bisagras
   reales antes del acabado.

El CAD comprueba 32 segmentos de cierre y los contactos del poste con
cada costado (276,68 mm²), el asiento (97,31 mm²) y el fondo (50,46 mm²).
El patín apoya 1363,85 mm² bajo el fondo y 210,86 mm² contra el poste.
Son áreas nominales de encolado; no se ensayó resistencia a impactos.

## Comprobación cuantitativa

Se ejecutó `medir` sobre los mismos diccionarios antes y después del ajuste
con `sh /var/tmp/fdsoftware-curare-cad/fc`. Se intersectan segmentos con los
sólidos y se mide la longitud sin material mediante unión de intervalos.
Así, una interferencia en un extremo no compensa un hueco en el otro.

| Segmento, mm del alzado | Aire antes (mm) | Aire después (mm) |
|---|---:|---:|
| Frente, `u=212…230`, `Y=1`, `v=720,5` | 4,200 | <0,001 |
| Trasera, `u=405…419`, `Y=±26`, `v=726` | 4,344 en cada lado | <0,001 |
| Deriva, `Y=1`, 10 mm verticales en `u=1100 / 1200 / 1300 / 1355 / 1370` | 8,219 / 8,445 / 8,668 / 9,041 / 8,325 | <0,001 en cada uno |

La distancia directa inicial cúpula–dorso era 10,5 mm; F2 ya ocupaba parte
de ese intervalo. Las áreas comunes entre caras son **509,6 / 2147,1 /
3474,5 / 1956,8 mm²** en la cadena remate → marco → cúpula → marco trasero →
dorso y **365,4 / 3024,9 mm²** en dorso → asiento → deriva. Se comprueban
las áreas además de los segmentos para descartar el mero contacto puntual.

`validar` comprueba las cinco piezas de la cubierta, F4, el asiento de deriva,
la deriva, el poste, el patín y el fondo. Cada una debe ser un sólido válido, sin cruces superiores a
0,001 mm³ con las demás piezas. Para las cinco superficies de la cubierta
se usan mallas `MeshPart` de 0,025 mm / 0,09 rad y sombreado en FreeCAD.

`verificar.py` mide sobre el FCStd reabierto el ascenso en el antiguo
escalón, la coronación y el descenso hacia el dorso. Compara pendientes
en el centro y los hombros, y prolonga las de ambas mitades del capó a
través de la junta de 0,5 mm. Con `--desmontaje` comprueba la cúpula a
0,25 / 1 / 3 / 5 / 10 / 20 / 35 / 50 mm por encima de su asiento.
Con la cúpula retirada, el [paso vertical del tanque con tapón](../tren/soporte/holguras.csv)
deja 2,205 mm hasta el marco delantero.

En neutro quedan 0,828 mm al timón y 3,352 mm a cada elevador respecto al
conjunto fijo deriva/asiento/poste/patín. El timón se comprueba alrededor
de su arista delantera (872) de −40° a +40° cada 5°. La separación mínima
es **0,139 mm a la deriva**, 0,219 mm al asiento, 0,229 mm al poste
y 9,912 mm al patín. En un ensayo adicional de −40° a +40° cada 5° los
elevadores mantuvieron al menos 2,302 mm al poste girando sobre la recta de sus
vértices delanteros (`x=151,4` local). Son muestras geométricas,
no una calificación de recorrido continuo, herrajes o tolerancias. Los marcos,
la cúpula y el asiento representan volúmenes de montaje, no despieces de corte.
