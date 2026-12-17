# O.S. MAX-55AX con E-3071 · envolvente de interferencias

Con el Python de FreeCAD, desde este directorio:

```python
from ax55 import piezas
motor = piezas()
```

`motor["AX55_motor"]` y `motor["AX55_E3071"]` son dos sólidos `Part.Shape`
en **mm**, ya enfrentados por la brida. Aplicar la misma transformación a
ambos. El origen es el centro de la cara del plato donde apoya la hélice.
**+X** va hacia la tapa trasera, **+Z** hacia la culata y **+Y** hacia el
escape (a la izquierda mirando de frente desde la hélice, culata arriba).
La aguja sale por −Y. No hay incidencia ni desplazamiento al fuselaje.

## Capó impreso desmontable

En el [montaje](../Curare_60_assembly.FCStd) el motor está de lado.
**La mitad naranja sale hacia la culata (+Y).** La azul queda sujeta al
costado izquierdo con tres tornillos propios. El capó no sostiene el motor.

| Cerrado | Tapa retirada y accesos |
|---|---|
| ![Capó montado](proa.png) | ![Aguja en verde y cuatro ejes de llave en naranja](servicio.png) |

1. Con el motor parado y frío, sacar por la derecha los dos M2,5 × 6 del
   costado y los dos M2,5 × 10 de las orejas del frente, arriba y abajo
   del cono. Los dos casquillos delanteros permanecen en la mitad azul.
2. Desplazar la tapa naranja lateralmente, sin girarla ni tirar hacia
   la hélice. La abertura inferior deja pasar el escape. En el CAD se
   puede sacar sin mover el motor, el E-3071 ni el cono.
3. Para un desmontaje completo, quitar después los tres M2,5 × 6 de la
   mitad izquierda y retirarla hacia −Y.

![Tapa separada 95 mm](despiece.png)

En [OpenSCAD](../Curare_60_assembly.scad) usar `vista="proa"` y mover
`extraer_tapa` de 0 a 95 mm. `vista="servicio"` oculta la tapa y sus
cuatro tornillos. `mostrar_accesos` dibuja los cilindros ensayados:

| Acceso con la mitad azul instalada | Trayectoria ensayada |
|---|---|
| Aguja | Ø10 × 55 mm desde la punta estimada, siguiendo su eje. |
| Prensores superiores | Llave Ø3 × 90 mm, posterior recta y anterior inclinada 9,8°. Quedan 0,74 mm al motor en la anterior. |
| Prensores inferiores | El E-3071 bloquea la entrada recta. Inclinar 18,3° hacia delante y hacia atrás respectivamente: quedan 0,88 mm al escape. |

Los [resultados](servicio.csv) son geométricos. Se comprobó la salida
de las siete cabezas, 23 desplazamientos por mitad (cada 2 mm hasta 40,
luego 50, 65 y 85 mm) y los cinco accesos. **Confirmar la cabeza real y
el ángulo útil de la llave de bola**: el cilindro comprueba el paso del
vástago, no el encastre ni el par admisible. Si hace falta una llave recta
para el apriete final de los inferiores, hay que retirar el silenciador.

### Impresión y adaptación del fuselaje

- Una unidad de cada STL, en mm y a escala 100 %: [izquierdo](../impresion/CapoIzquierdo.stl)
  (136 × 37 × 99) y [servicio](../impresion/CapoServicio.stl) (113 × 37 × 99).
  Ya apoyan sobre el semianillo frontal. `mallas/` usa la orientación de montaje.
- [Generador FreeCAD](capo.py): pared nominal de 1,8 mm por sección, frente
  de 2 mm, junta central de 0,4 mm salvo en las orejas y 0,5 mm hasta el
  remate fijo. Holguras estáticas de la tapa naranja: **1,55 mm al motor,
  6,33 al escape y 3,04 al cono**. Comprobar movimiento sobre los calces,
  refrigeración y resistencia del material al calor, combustible y aceite.
- OrcaSlicer 2.5.1 laminó ambas mallas cerradas juntas sin avisos en una
  cama virtual de 256 × 256 mm: boquilla 0,4, capa 0,2, cuatro perímetros,
  borde de 6 mm y soportes normales automáticos a 40°. Volumen estimado
  40,4 cm³ para las piezas más 10,7 cm³ de soportes. Es una prueba de
  geometría; falta probar impresión, encaje y vibraciones.
- Omitir F0. Cortar ambos costados y el panel superior en **X = −222**
  (estación 188,03 del alzado). Conservar el remate hasta el marco de
  cabina. En X = −215, los centros de los casquillos quedan en Z = 54 y
  99 a ambos lados y Z = 16 sólo a la izquierda. Rebajar los asientos
  exteriores hasta |Y| = 34 y presentar los casquillos Ø4 × 4 en los
  alojamientos ciegos Ø4,2. Probar antes la retención en la balsa.

## Bancada antivibratoria Peak Model 46AX/55AX

![Envolvente de la bancada en OpenSCAD](bancada.png)

Seleccionada según la primera foto y la descripción del usuario, *Aircraft
model shock absorbing metal engine mount … OS 46AX 55AX*. El [modelo
paramétrico](bancada.py) representa el ajuste que se necesita para conservar
la posición del plato. Es provisional: faltan cotas de los apoyos comprimidos,
el dorso y el perfil de fundición. En OpenSCAD elegir `bancada` para verla sola
o `motor` para verla con el O.S.

| Dato del anuncio | Aplicación en el montaje |
|---|---|
| Aluminio fundido arenado, 60 de ancho × 50 de alto | Con el motor de lado son 60 en vertical y 50 transversales antes de aplicar las incidencias. |
| Patrón de cortafuegos 30 × 40 | Al girar 90°, 40 transversales y 30 verticales en la cara de F1. Los cuatro ejes atraviesan ambas chapas de 3 mm en la presentación. F1 queda sin perforar. |
| Prensores a 37; orejas de hasta 32 | Las orejas del modelo miden unos 29 de largo. Los cuatro tornillos pasan por fuera de sus extremos. |
| Luz entre brazos de 34 | El cárter de 36 no entra entre brazos al ras del eje. La posición de los calces es crítica. |

Para el cárter cilíndrico simplificado de radio 18, el desnivel mínimo entre
la cara inferior de las orejas y la arista interior del aluminio es
`√(18² − 17²) = 5,92 mm` **a contacto**, sin holgura. Con 6 mm quedan
apenas 0,03 mm; con los **7 mm supuestos** en el CAD quedan 0,385 mm en
estático. No son cotas de las gomas del vendedor ni un margen dinámico
validado. Medir esa altura bajo apriete, el ancho libre a la altura del
cárter y la forma de los apoyos. Un bisel o un perfil distinto cambia la cuenta.

En coordenadas del motor, la cara anterior del cortafuegos está a **107,21 mm
del plato**. Para centrar los prensores en X = 60,4 deben quedar a 65,31 y
28,31 mm de esa cara, medidos hacia la hélice. Verificar estas distancias y
la posición del eje respecto al patrón antes de trasladar los agujeros.
La base se representa con 8 mm de espesor, esquinas R10 y centro en Z local
= +3 mm. Con esa hipótesis queda a 1,16 mm del refuerzo izquierdo; si se
centra en Z = 0, la misma envolvente lo invade. Los brazos, calces, prensas,
pernos y diámetros de agujero son aproximaciones; no usar como plantilla.

## Referencias del motor

La **cara inferior de las dos orejas está en Z = 0**, a nivel del eje
según el alzado. En el modelo abarcan X = 45,9…74,9 y Z = 0…6.
El ancho nominal del cárter es 36. Los cuatro agujeros propios del motor
(no los de los prensores) son paralelos a Z, en **X = 51,65 y 69,15;
Y = ±22**. Son las coordenadas deducidas al centrar el patrón en el
cilindro. Comprobar apoyo, holguras y taladros con el motor antes de cortar.

## Qué está acotado

Fuente principal: O.S. Engines, [manual MAX-55AX, ref. 15612](https://www.os-engines.co.jp/english/line_up/engine/air/aircraft/img/manual/15612.pdf),
p. 4, *Three View Drawing* y *Engine Parts List* (carburador 40K,
silenciador E-3071). Cotas impresas, en mm salvo indicación:

| Referencia | Cota |
|---|---|
| Punta del eje → plato → centro del cilindro → extremo trasero | 27,2 + 60,4 + 25 = 112,6 |
| Rosca de hélice | UNF 1/4-28, representada lisa Ø6,35 |
| Ancho con orejas / sin orejas; patrón longitudinal × transversal | 51 / 36; 17,5 × 44 |
| Eje → fondo / techo de culata; saliente de bujía | 18,5 / 72,6; 3 |
| Semiancho de culata | 21 |
| Centro del carburador delante del cilindro / sobre el eje | 37,1 / 28,5 |
| Aguja en planta | 42,5° respecto de la transversal; referencia de longitud 36 |
| Escape: borde inferior / centro de brida sobre el eje | 31,7 / 36,7 |
| E-3071: diámetro, divergencia hacia +Y, alcance posterior desde el cilindro | 38; 4°; 106,5 |

El dibujo indica 48 hasta el costado interior del silenciador en planta.
Se aproximó su eje a Y = 48 + 19 en la estación del cilindro. El Ø3,2 de
los taladros procede de la [ficha comercial de Lindinger](https://www.lindinger.at/de/RC-Flugzeuge/RC-Flugzeug-Antriebe-Verbrenner/Motoren/OS-MAX-55AX-40K-mit-Schalldaempfer-E-3071/66039),
no de una cota del plano de O.S.

## Aproximaciones y límites

Se estimaron de las vistas el espesor y largo de las orejas, el plano de
apoyo, los perfiles del cárter, plato, aletas y tapa, la inclinación de la
admisión, el arranque de la aguja, la palanca y los racores. También son
aproximados el plano de unión Y = 21, el colector, la altura y conicidad
del E-3071 y la orientación de su salida giratoria. Se representa una sola
posición, sin barrido de mandos, prolongador de aguja, tubos, hélice,
arandela, tuerca ni cono. No se añadió margen de montaje o térmico.

Extremos de los sólidos en el sistema local, redondeados a 0,1 mm:

| Clave | X | Y | Z |
|---|---|---|---|
| `AX55_motor` | −27,2…85,4 | −42,1…25,5 | −18,5…75,6 |
| `AX55_E3071` | 27,3…166,9 | 21…97,0 | 25,5…65,2 |

## Calados del Hybrid 60

Etapa previa al [capó impreso](#capó-impreso-desmontable) y al
[fondo abierto](../tren/README.md#soporte-bajo-y-tanque-de-350-cc).
La plantilla F0 y la franja sobre la aguja sólo corresponden a la versión
de madera anterior. En la actual el panel del motor se retira por completo.

Desde `60-size/`, con el Python de FreeCAD, antes de ajustar las pestañas:

```python
from fuselaje import montaje as fus
from motor import ajuste

originales = fus.estructura() | fus.complementos()
piezas = originales.copy()
ajuste.ajustar(piezas)
```

`ajustar` reemplaza seis entradas del diccionario. Conserva la referencia
`originales`, los SVG Hybrid y la posición `fus.PLATO`. Para generar las seis
**plantillas SVG 1:1** y las [cuatro adaptaciones del montaje](../README.md#fuselaje-y-piezas-para-láser)
en `motor/calados/`, ejecutar `python3 -m motor.ajuste`
desde `60-size/`, o llamar a `ajuste.plantillas(directorio)`.

Imprimir al 100 %, sin adaptar a página. Gris: pieza de referencia; rojo:
perímetro de la herramienta. **Retirar sólo la intersección del rojo con la
madera**. Son plantillas de trazado, no recorridos de láser. En los laterales
se muestra sólo la proa, en alzado; el fondo es una proyección en planta,
no un desarrollo de la superficie inclinada.

- `CostadoD` y `RefuerzoD`: mismo recorte abierto por abajo, estaciones
  107–268 de la hoja 1. Registrar por el perfil y las ranuras de F1. En
  el refuerzo sólo se rebaja el borde inferior. Se conservan las ranuras.
- `F0`: ampliar el hueco existente con un círculo Ø31 centrado en el
  registro de la cuaderna; conservar los extremos del óvalo original.
- `F1a` y `F1b`: mismo rebaje inferior derecho. En Y,Z locales de la
  cuaderna, seguir Y=19 desde abajo hasta Z=−26 y biselar hasta (27, −17).
- `FondoProa`: desde el frente (estación 210) dejar el canto derecho en
  Y=20 hasta 225, abrir hasta Y=27 en 268 y volver al canto exterior.

Holguras estáticas en mm, medidas entre sólidos antes de ajustar encastres:

| Pieza | Motor | E-3071 |
|---|---:|---:|
| CostadoD | 1,22 | 2,13 |
| RefuerzoD | 8,01 | 4,10 |
| F0 | 2,04 | 34,32 |
| F1a | 21,81 | 3,27 |
| F1b | 24,81 | 3,61 |
| FondoProa | 56,46 | 3,12 |

En el costado quedan unos **1,08 mm de balsa sobre la aguja** y **1,29 mm
bajo la ranura inferior de F1**. Son zonas frágiles. Comprobar con la pieza
real la salida y el acceso a la aguja, el giro del escape y la separación
en caliente. El cálculo no incluye vibración, tolerancias ni ancho de corte.
