# Nariz dirigible E-flite EFLG330 · asiento en NBD2

`nariz.formas(angulo, diametro, ancho)` da la caja, pata, dirección, eje y
rueda como sólidos globales. `nariz.montar_soportes(doc)` agrega **dos carriles
y cuatro fijaciones** a `doc.FuselajeEmpenaje`; requiere que el grupo y NBD2I/D
ya existan. No altera la caja comercial ni corta madera del avión.

## Asiento constructivo verificado; barrido aún bloqueado

La caja conserva orientación de motor a popa, alineada con X, y se centra en
Y=0 (traslado +4 mm desde el estudio anterior). Se baja el pivote de Z=−9,5 a
**−22 mm** y se acorta la caída pivote–eje de 78,675 a
**66,175 mm**. Así se conservan la posición desplegada del eje y el contacto
de la Du-Bro 200SL Ø50,8 × 17,5 con el suelo **Z=−113,575 mm**. Es un cambio
de 12,5 mm en la longitud instalada reconstruida de pata; no cambia la caja.
La rueda tiene eje transversal Y y centro desplegado (X=−115, Y=0); su centro
recogido queda en (−54,825; 0; −16) mm.

| Comprobación en el FCStd previo | Resultado del modelo |
|---|---:|
| Caja/EM2, antes del rebaje | 1032,38 mm³ |
| Caja/EM2, montaje nuevo | 0; techo de caja Z=5 mm |
| Rueda/EM2 a 90°, montaje nuevo | 0; techo de rueda Z=9,4 mm |
| Rueda/caja a 90°, montaje nuevo | **4912,60 mm³; no resuelto** |
| Caja/F2 y caja/NBD2I/D, recorrido 0–90° | 0 |
| Caja, pata, dirección, eje y rueda contra la estructura y los carriles, 0–90° cada 5° | 0 pares con volumen común >0,05 mm³ |
| Rueda desplegada | fondo Z=−113,575 mm |

El soporte y la posición desplegada están definidos, pero **no debe darse por
válida la retracción completa**: la envolvente de rueda asumida invade la caja
a 90°. No se ha vaciado ni reducido la caja comercial para ocultar ese cruce.
La dirección modelada en neutro no cruza EM2; su colisión con la caja en parte
del giro es sólo una comprobación de una galga rígida, no del mecanismo real.

Tampoco es físicamente viable la geometría interna modelada, incluso desplegada:

| Componentes internos | Volumen común |
|---|---:|
| Rueda/pata | 127,921 mm³ |
| Rueda/eje | 60,396 mm³ |
| Rueda/caja a 90° | 4912,596 mm³ |
| Dirección/caja a 45° / 90° | 16,286 / 51,000 mm³ |
| Pata/caja a 90° | 1,360 mm³ |

Rueda/pata y rueda/eje se mantienen en todo el barrido modelado. El primer
cruce lo causa la rama recta Ø4 centrada en Y=−9: la cara de la rueda está en
Y=−8,75, a sólo **0,25 mm del eje central del alambre**; por ello, el alambre
penetra 1,75 mm en la envolvente de rueda. El cruce rueda/eje procede del
collar de apoyo Ø7 incluido en `EjeNariz`; el tramo recto Ø3,175 por sí solo
no tiene volumen común con la rueda. Son solapes de las formas CAD, no
holguras ni contactos aceptables. No se desplazaron ni redujeron las
envolventes para esconderlos: hace falta medir la pata doblada, el collar y el
buje reales antes de representar un ajuste viable.

Se descarta también invertir eje y rueda sobre la rama Y=−9 para llevar el
centro de rueda a Y=−18. La revisión independiente conserva suelo y dirección,
pero informa **127,918 mm³ rueda/pata** y **4015 mm³ rueda/NBD2I a 90°**;
F10 también intersectaba en esa revisión provisional. No resuelve el ajuste y
no es una solución alternativa. F10 no está en el FCStd usado para las otras
mediciones de esta nota.

Se modelan dos carriles paralelos a X, uno por lado del motor, sin
invadir el volumen de caja: X=−132…−91,8 mm, |Y|=8,5…30,395 mm.
Son dos carriles, cada uno de una sola madera de abedul de 9 mm.
El bruto rectangular mínimo por la envolvente optimizada del componente portante
es **40,2 × 21,9 × 9 mm** (X × Y × Z); no se compra ni se cuenta el sobrante
exterior de la madera cortada como pieza. Se recortan para apoyar en NBD2I/D y
librar Lateral/Refuerzo. La resta puede producir un fragmento exterior
desconectado: se identifica la única pieza que contiene ambos cilindros antes
de taladrar y se comprueban el asiento en NBD2 y el contacto con la brida.
En su punto más exterior queda 3 mm dentro del contorno del costado. En el modelo
actual este es el componente de **5298,44 mm³** (el fragmento descartado,
**968,62 mm³**, no tiene apoyo en la brida). El asiento medido sobre cada NBD2
es **563,65 mm²**; el contacto con la brida es **446,22 mm²** por carril.
El programa exige al menos 200 mm² en cada interfaz. El margen interior de cada carril queda 0,5 mm fuera
de la caja.

Los cuatro centros de fijación conservan el patrón nominal reconstruido de
30 × 30 mm: X=−126,9/−96,9 e Y=±15 mm. La pila, de abajo hacia arriba, es:
cabeza DIN 912 M3×16, carril de 9 mm, brida modelada de 2,5 mm y clip-tuerca
M3 AF 5,5 × 2,4. Cada clip de chapa de 0,5 mm prende el borde exterior de la
brida y apoya su patilla en el carril, de modo que la brida queda aprisionada
entre madera y clip; el tornillo se aprieta desde abajo con llave Allen de
2,5 mm. El modelo reserva un corredor Ø5 × 15 mm bajo cada cabeza, sin choque
con la madera ni con la pata en las poses abajo/arriba.
Cada clip tiene zapata superior 10 × 8 × 0,5 mm, ala exterior
10 × 0,5 × 3 mm y patilla 10 × 4 × 0,5 mm sobre el carril. La tuerca AF5,5 × 2,4 queda cautiva
en la zapata, por encima de la brida.

El tornillo tiene 16 mm bajo cabeza: atraviesa carril y brida, engrana toda la
tuerca y sobresale 1,6 mm. La punta queda **5,91 mm** debajo de EM2; tuerca y
clip no lo intersectan. Cada punto presenta 15,72 mm² cabeza–carril,
18,15 mm² tuerca–clip, 96,96 mm² clip–brida, 45,00 mm² patilla–carril y
la brida apoya en 446,22 mm² por carril. Un pasador/llave Allen 2,5 con envolvente Ø5 × 15 mm
entra desde abajo en las cuatro fijaciones, sin cruce con estructura o tren en
las poses abajo/arriba. Los clips y el patrón son una propuesta de herraje,
no una pieza E-flite identificada.

### Incorporación al generador

Después de construir el fuselaje y antes de evaluar vecinos/barridos, llamar:

```python
import nariz
nariz.montar_soportes(doc)
```

Los objetos `CarrilNarizI/D`, `TuercaClipNarizM3{Proa,Popa}{I,D}` y
`TornilloNarizM3x16{Proa,Popa}{I,D}` se añaden al grupo `FuselajeEmpenaje`:
quedan incluidos tanto en las colisiones del tren como en la extracción del
fuselaje. El grupo debe contener `NBD2I` y `NBD2D`; si no, la función falla
explícitamente.

Para anidar los carriles: dos blanks mínimos de **40,2 × 21,9 × 9 mm** en
contrachapado, con dos taladros Ø3,2 por pieza. Los centros, en coordenadas del
avión, son los indicados arriba; cada agujero queda a 6,5 mm del borde interior
del carril. Ajustar el asiento a NBD2 y librar Lateral/Refuerzo; no se requiere
un perfil SVG adicional. Se requieren cuatro clip-tuercas M3 para brida de
2,5 mm y cuatro DIN 912 M3×16; una llave Allen de 2,5 mm entra desde abajo.

## Contraste de orientaciones y límites de la solución

La [foto EFLG330, manual E-flite EFLG300–330, p. 1](https://www.towerhobbies.com/on/demandware.static/-/Sites-horizon-master/default/dwe3c87ef1/Manuals/EFLG300-Manual.pdf#page=1)
respalda motor a popa y pata hacia ese lado. El mismo manual, pp. 1–2, indica
presentar la unidad, recortar la pata y hacer planos para los prisioneros.
Por eso se conserva la orientación de la unidad completa y se cambia la
longitud instalada, en vez de reflejar sólo la caja.

Se ensayaron giros completos alrededor de Z manteniendo los agujeros 30×30:

| Orientación | Resultado CAD |
|---|---|
| 0° (motor a popa) | Caja libre; rueda/caja sigue chocando al recoger |
| 90°/270° | Caja/F2 116 mm³ y caja/NBD2 opuesto 1930 mm³; no instalable sin cambiar estructura |
| 180° (motor a proa) | Caja/F2 449 mm³; tampoco elimina EM2 en la caja original |

La rueda conserva eje Y, que permite rodar longitudinalmente; girar la unidad
90° deja el neumático orientado para rodar de costado y además choca con F2 y
NBD2. La posición X del eje se mantiene en el offset reconstruido de 6 mm.
Mover la rueda para forzar holgura no está justificado: el croquis y las fotos
no dan el vector pivote–eje con la pata instalada/retraída ni el desplazamiento
del EFLG304. Esos datos reales —incluido el tope de retracción— son necesarios
para cerrar el barrido sin inventar una pata doblada o un eje en voladizo.

Las fuentes dimensionales son el
[croquis Horizon 25–46 Nose](https://s7d5.scene7.com/is/image/horizonhobby/GT_25-46_Nose?wid=1600),
el [manual E-flite](https://www.towerhobbies.com/on/demandware.static/-/Sites-horizon-master/default/dwe3c87ef1/Manuals/EFLG300-Manual.pdf)
y la [reseña MK del Curare](../../40_size_original/Curare_40_MK_oz6141_review_RM.pdf#page=2).
El croquis da la envolvente nominal y la reseña la rueda de nariz de 2″;
ninguna fuente fija el datum de pivote en este modelo ni la longitud de pata
instalada para este avión. El patrón 30×30, pasos, contorno exacto de caja,
posición/eje EFLG304, geometría de collarín y rango de dirección siguen siendo
reconstrucciones a verificar con la unidad real. El manual autoriza recortar la
pata, pero no aporta una longitud mínima que certifique el acortamiento de
12,5 mm, ni juego bajo carga. Hay que medir en la unidad real: (1) vector 3D
entre eje de giro y eje de rueda en ambas posiciones, (2) orientación del eje y
offset que permite el EFLG304, (3) largo útil de pata entre espiras, collarín y
eje, (4) volumen de motor, cable y tornillos, y (5) ángulo/tope real de
recogida. Presentar caja, pata, eje, buje, rueda y collarín antes de perforar
o encolar.

El brazo del CAD es una galga rígida en dirección neutra, no una corredera,
servo, cable o varillaje. El despeje de dirección girada, montaje físico,
resistencia del asiento y variaciones por compresión/carga no quedan probados
por la ausencia de intersecciones geométricas.
