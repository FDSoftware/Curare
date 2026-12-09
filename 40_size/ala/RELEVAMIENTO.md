# Ala Curare 40 · reconstrucción para prototipo

## Qué se pudo medir

Origen documental: `40_size_original/Curare_40_MK_oz6141.pdf`, lámina única, raster 7098 × 4872 a 150 ppp (0,16933 mm/px nominal). Planta invertida respecto a la vista lateral. El cajetín declara 1450 mm y 39 dm². Para la **planta** se orientó la raíz según la cuerda y se normalizó la distancia centro–punta a 725 mm: sin normalizar, la semienvergadura del escaneo resulta aproximadamente 730 mm. No es una plancha de troquel: se redondearon las estaciones, y la precisión de construcción no es la de los decimales de exportación. La planta nominal reconstruida sin el flap opcional suma 38,17 dm².

| Referencia | Observación | Uso en el modelo |
|---|---|---|
| Perfil en vista lateral, cuerda BA cerca de (1768,4105) a (3650,≈4125), px del original | Cuerda proyectada ≈319 mm. La línea de vuelo no es la cuerda; aparece **+1°**. | Cuerda raíz 320; tabla `ROOT` de ordenadas superior e inferior relativas a su propia cuerda. |
| Sección D–D/W7 (raster girado 180°, recorte X=4300…6150, Y=3430…3890) | Cuerda de la sección dibujada ≈288 mm; BA y BF alrededor de (93,240) y (1796,234) dentro del recorte. Espesor máximo ≈16 %; las dos caras no son idénticas. | Tabla `DD` de 15 ordenadas por cara. En planta la cuerda adoptada en W7 es 281 mm: se conserva la forma relativa de la sección, sin imponer su escala local a toda el ala. |
| W4–W13 y extremo W14 | Costillas discontinuas por el dibujo superpuesto. W7 lleva largueros, falsa nariz, apoyo trasero y tren en la sección. La puntera tiene detalle transversal de redondeo. | Interpolar raíz–W7; prolongar la familia W7 hasta W13. Reducción de espesor y recorte del BA más allá de W13 **reconstruidos**. No hay perfiles completos individuales W4–W13, identificación NACA ni torsión numérica verificables. Se adoptó torsión cero. |
| Planta | BA a ≈82 en W13; bisagra ≈289 en raíz y 263 en W13. Flap opcional dibujado sobre la zona interior del alerón original, con mayor cuerda. | Se excluye el alerón de esa zona: fijo 0–58, flap 59–209, alerón 210–698,7. BF de flap a 50,8 detrás del eje de bisagra. Biseles y juegos propuestos. |
| Reseña `Curare_40_MK_oz6141_review_RM.pdf`, p. 1, «The wing» y continuación en columna derecha | Semialas armadas planas y **pegadas**, con dos refuerzos de ply de 1/8″. Perfil casi simétrico, chapas 3/32″, flaps 6 × 2″ en balsa 3/4″, versión ensayada con tren fijo. | No es evidencia de tubos originales. Modelo rediseñado de dos semialas; se conserva la opción de retráctil dibujada y se adoptan los **2 mm** de revestimiento rotulados en el plano. |

### Diedro: control reproducible

En el detalle **V-FORM / DIHEDRAL** del plano, la flecha de 55 mm toca el **intradós en la unión con el taco redondeado**, con la semiala opuesta apoyada en la mesa. La estación se identifica por las piezas: W13 tiene 2 mm y está centrada en |Y|=699; en su cara exterior, **|Y|=700**, termina la piel y empieza W14. El canto tallado está 25 mm más afuera. La profundidad bajo la cuerda es 27,14 mm en raíz, 16,19 en la unión y apenas 0,96 en el canto.

Se gira el conjunto hasta apoyar la envolvente inferior izquierda (contacto nominal en raíz y alrededor de |Y|=625). Para obtener los 55 mm en la unión derecha se requiere **1,397° de diedro por panel**, con giro adicional de 2,211° para apoyarlo en mesa. La subida de cuerda respecto a raíz es **17,07 mm en la unión** y 17,68 en el extremo. Son resultados de los perfiles reconstruidos, no ángulos rotulados en el plano. `verificar.py` toma la mesa del sólido girado y mide el intradós donde coinciden la piel y W14 con la cara exterior de W13: **55,00 mm en FreeCAD**.

**Registro anterior:** al imponer los 55 mm en |Y|=725 se obtenían 0,732° por panel y 9,27 mm de subida de cuerda en el canto (54,98 mm de despeje en el CAD discretizado). Esa pendiente sólo daba **38,78 mm en la unión** según el perfil.

## Despiece y materiales

[`indice.csv`](../laser/ala/indice.csv) identifica pieza, mano, espesor, dirección de veta y posición en el SVG. Incluye ambos lados. Cada SVG está en mm, sin compensación de kerf; sus grupos identifican las piezas sin grabar nombres dentro de los cortes. Para el taller usar [la distribución por tablero](../laser/tableros/).

| Familia | Cantidad total | Material y preparación |
|---|---:|---|
| Raíz, W4, apoyo de unión a 88 | 6 | Abedul 3 mm: reciben las vainas y llevan los alojamientos de los largueros. Rediseño. |
| W5–W13 | 18 | Balsa 2 mm propuesta, veta a cuerda. Las escotaduras reciben listones 5 × 10. |
| W15–W18 | 8 | Duplicadores de abedul de 1,5 mm: uno en W6, dos en W7 (uno por cara) y uno en W8 de cada semiala. Alinear sus muescas con las de las costillas antes de encolar. |
| Carriles del EFLG330 | 4 | Abedul de 9 mm, 147 mm de largo entre W6 y W8. Los dos de cada semiala reciben la brida desde el intradós; ver [mecanizados después del corte](../laser/TABLEROS.md#tren-retráctil-triciclo-e-flite-eflg330-seleccionado). |
| [Alma continua ranurada](ALMA_CONTINUA.md) | 2 | Una por semiala en abedul de 3 mm. Cortar sin empalmes de una plancha de 920 × 600 mm, con la veta de cara a lo largo de la pieza. Presentar las costillas en seco y comprobar la escuadra con los dos listones de 5 × 10 antes de encolar. |
| Lengüetas M4 D/I | 2 | Abedul 20 × 22 × 2; veta de cara transversal al avión. Encolar una en cada WC4 con el centro Ø4,5 a 13 mm del canto delantero y 11 mm de los laterales. |
| Topes de fondo | 4 | Abedul 3 mm, dos 22 × 22 y dos 18 × 18; pegados a toda la huella útil en la cara exterior del apoyo a 88, con fondo a 89,5. Colocar después de retirar mandriles. |
| Puente de retención y tapas de tuerca | 1 + 2 | Puente de abedul 50 × 15 × 3, desmontable, veta de cara transversal al avión. Dos pasos Ø3,2. Dos tapas pegadas de abedul 14 × 14 × 1,5 con paso Ø4 bajo los bloques de anclaje. |
| Paños de piel | 12 | Balsa 2 mm, tres por cara y panel. Los paños se entregan **con margen**, arcando aproximadamente la sección; encolar y ajustar uniones sobre el ala. No calar ventanas en plano: transferir sobre la piel conformada. |

Antes de cerrar la caja del tren, pasar el taco largo sobre los cantos de costillas y duplicadores con los dos largueros presentados. El CAD de la piel interpola el perfil entre estaciones; en W6–W8 queda un pequeño sobrematerial en los cantos de los brutos, distinto del rebaje para el paso del mecanismo.

**Listones, macizos y herrajes que no pasan como cortes planos terminados:**

- Cuatro largueros 5 × 10 y dos falsos BA de balsa de 3 mm, dos BA de balsa de 7, dos largueros traseros de balsa de 10: longitudes brutas ≈710 mm, cepillar a sección. Dos bloques de puntera W14 (uno por mano; bruto propuesto 210 × 27 × 35, X × Y × Z), dos centros WC4 y cuatro carriles de tren. WC1/WC2/WC3/WC5 del kit pegado y el pozo central de servos **no** se copiaron como piezas ficticias: cambian con la unión y el mando individual.
- **Dos flaps** de balsa de 19,05 de espesor y **dos alerones** en bruto de balsa de 16 (propuesto). `plantillas_macizos_mandos.svg` da las cuatro siluetas en planta a 1:1 para sierra. En la sección, punta del bisel a X=eje+0,8, vértice superior a +3,3 e inferior a **+5,6**. Conservar los juegos laterales. El calado de tren abierto en W6 y su duplicador W15 tiene flancos X=133,5/146,5, dos radios de 1,5 y techo Z=−10,5; la pata prevista ocupa X=135…145, Y=144…233, Z=−19…−14. Encolar el duplicador sobre W6, manteniendo continuidad del puente de madera sobre el hueco. Aún se necesita el retráctil físico para verificar su barrido completo, rueda, accionamiento y esfuerzos de aterrizaje.
- **Dos tubos de carbono/epoxi** Ø12/10 y Ø8/6 × 178, extremos escuadrados y desbarbados. Cuatro vainas de vidrio/epoxi, Ø14/12,2 y Ø10/8,2 × 89,5 (dos por tipo). Encolar exterior de vainas con epoxi estructural a las tres costillas portantes por lado y añadir filetes continuos donde haya acceso. Mantener limpios los diámetros interiores. Fondos de abedul apoyados contra la cara exterior del último soporte: limitan el desplazamiento axial sin apretar el carbono; cada tubo centrado deja 0,5 mm en cada extremo. Ambas barras salen enteras por raíz al separar los paneles. Seleccionar tubos de procedencia conocida y comprobar diámetros, laminado y carga admisible con el proveedor.
- **Retención positiva entre paneles:** los dos M3 × 16 pasan por el puente y dos arandelas Ø7/3,2 × 0,5; se roscan a tuercas M3 autofrenantes (entrecaras 5,5, alto 4). Cada bloque de haya apoya entre caras de raíz y W4 (Y absoluto 3…34,5), desde el dorso del alma hasta X=111 y desde Z=3 a 15. Encolar con epoxi a ambas costillas y al alma. Taladrar Ø3,3 a través del bloque, fresar por debajo cavidad hexagonal de 5,7 entrecaras y 4,1 de profundidad; insertar la tuerca con el freno hacia abajo y pegar la tapa inferior de 1,5 sin contaminar la rosca. El apriete asienta el puente sobre **madera dura**. El material del puente y la sección reducida de la raíz requieren prueba de carga. La película de acceso y los cuatro pasacables blandos protegen el cierre y el cableado; no portan carga estructural.
- Dos tetones longitudinales de haya Ø6 × 61 y dos soportes de madera dura de 12 × 12. Atrás, dos tornillos de ala RC de nylon M4 × 25 paso 0,7 y dos arandelas Ø9 × 0,8, una fijación por panel al bloque F8 del fuselaje. Ver [INTERFAZ.md](INTERFAZ.md) para asientos, accesos y extracción.

## Útiles STL

Imprimir **dos copias de cada STL**, mm, escala 100 %. Los útiles no son piezas de vuelo. Comprobar los pasos con el mandril real antes de pegar. Una base de tablero nivelada corresponde a Z=−40; trazar X=0 y el centro Y=0.

| STL en `guias/` | Colocación |
|---|---|
| `alineador_dos_mandriles_x2.stl` | Colocar las dos guías fuera de los apoyos nuevos, p. ej. Y≈±105, al montar en seco **antes de instalar W5, las pieles y los topes de fondo**. Cara corta delantera en X=105. Pasos Ø12,3 y Ø8,3; centros a 40 sobre la base. Usar mandriles largos rectos en las dos guías y vainas, encolar las vainas a los apoyos con desmoldeo en los mandriles; retirar mandriles y guías por el extremo libre. |
| `cuna_Y36_x2.stl`, `cuna_Y699_x2.stl` | Una por lado y estación. Borde delantero de la cuna en X=45,11 y 108,13 respectivamente; el apoyo sigue el intradós entre 13 y 68 % de cuerda. Centrar el espesor de contacto en ±36 y ±699; si se construye sin revestir, interponer 2 mm de piel de muestra. Evitar forzar la estructura para que toque el útil. |

## Reproducción y límites

Desde la raíz del proyecto, con Python de FreeCAD (`FreeCAD`, `Part`, `Mesh`, `MeshPart`):

```sh
python3 40_size/ala/ala.py
python3 40_size/ala/verificar.py
python3 40_size/mandos/aterrizaje.py
```

`build(doc)` inserta el grupo; ejecutar como script regenera SVG, CSV y STL. El despiece alar tiene 59 piezas láser y tres útiles STL. `verificar.py` comprueba, entre otras interfaces, el paso Ø4,5 de WC4, el apoyo de la arandela en Z=−1, la continuidad de madera junto al antiguo eje central, la retirada del puente y los cuatro mazos.

El barrido de mandos de 0 a 40° (pasos de 1°) da **0,613 mm** mínimos entre flap y larguero, **0,797 mm** al alerón y **0,917 mm** al centro fijo. A 40° hay **0,000 mm³** de volumen común flap/larguero; el [modelo cinemático con el Corona DS843MG](../mandos/README.md) requiere 37,081° de servo. Los alojamientos no compensan automáticamente alabeo de la madera, contracción de impresión, adhesivo ni ancho real de corte. No se hicieron corte de prueba, impresión física, medición de kit, análisis de cargas, ciclo físico de servos/tren ni ensayo de vuelo.
