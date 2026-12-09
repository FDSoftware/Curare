# Principales E-flite EFLG330 en el Curare 40

`principales.formas(angulo, diametro, ancho)` devuelve ocho `Part.Shape` en coordenadas del avión, sin crear objetos ni guardar archivos. Las claves son `CajaPrincipalD`, `PataPrincipalD`, `EjePrincipalD`, `RuedaPrincipalD` y sus reflejos con sufijo `I`. El ángulo es común: **0° abajo, 90° adentro**. Ejemplo para la [Du-Bro 225SL candidata](../laser/TABLEROS.md): `formas(90, 57.15, 19.8)`. La rueda es su envolvente cilíndrica con un paso de eje; no se han descontado hombros redondeados para ganar holgura.

## Cotas publicadas y aproximaciones

- [Croquis Horizon, principales 25–46](https://s7d5.scene7.com/is/image/horizonhobby/GT_25-46_Main?wid=1600): caja de **71,5 mm** de largo, altura máxima **25**, cuerpo de **16** de ancho y brida de **33 × 40**. Los cuatro agujeros pasantes son **Ø3,2**, a **23** entre centros a lo largo de la caja y **30** a través. El croquis acota **Ø4 en el alambre de la pata**; las interrupciones del dibujo impiden deducir su largo de fábrica.
- [Manual E-flite, instalación §§2–5](https://www.towerhobbies.com/on/demandware.static/-/Sites-horizon-master/default/dwe3c87ef1/Manuals/EFLG300-Manual.pdf#page=2): presentar, determinar posición de eje, **cortar la pata** y limar dos planos para sujetar el eje ajustable EFLG304. La rueda se retiene con collarín. **No da un diámetro del eje de rueda** ni su largo útil: el eje y el agujero Ø4 del CAD son supuestos, no una segunda cota del manual.
- Son aproximados el hombro del motor, espesor de brida (2,5), boca de giro, posición del muñón, muelle (dos vueltas, radio medio 6, avance total 9) y separación eje–rueda. No se modelan electrónica, tornillos ni collarín. La rama inferior queda 9 mm hacia la punta respecto del muñón. Con el pivote en Z=−3,5, el encuentro del muelle está en Z=−26,5: la rama superior conserva **23 mm** y la rama larga hasta el eje mide **58,5 mm**. El eje desplegado se conserva en Z=−85 mm. La cota no determina una longitud de corte de la pata real; ajustar el extremo después de presentarla. Si la pata de serie no reproduce ese desplazamiento lateral, el montaje exige otra geometría de pata o soporte; el manual no prescribe redoblar el muelle ni demuestra que esa adaptación sea posible.

## Registro y actitud

En mm: X hacia cola, Y positivo a derecha, Z arriba. La caja D ocupa `X=120…160`, `Y=207…278,5`, `Z=−14,5…+10,5`; el motor apunta a la punta y las bridas siguen los carriles en Y. Los ejes de tornillo están en `X=125/155`, `Y=212/235`. El pivote supuesto `(140; 224; −3,5)` es paralelo a X. La cara superior de la brida asienta en Z=−12 mm, 4,5 mm sobre la bancada anterior; no se desplazan los tornillos. La rueda queda hacia la raíz respecto de la pata: su cara exterior queda a 4 mm del centro del alambre. Al retraer, el eje de rueda pasa de transversal a vertical y sus caras quedan paralelas al plano XY.

| 225SL Ø57,15 × 19,8 | Centro de rueda D (X; Y; Z) | Resultado |
|---|---|---|
| Abajo | (140; 219,1; −85) | Sin cambio: pata alargada 4,5 mm para conservar el eje. Trocha 438,2; suelo nominal Z=−113,575 con el avión nivelado, sin compresión. |
| Guardado | (140; 142,5; +1,4) | Caras Z=−8,5 y +11,3. El pozo de rueda queda Ø68; comprobar su margen muestreado y el giro con el conjunto real. |

La nariz debe tocar el mismo plano para reproducir esa actitud: la altura calculada aquí no comprueba incidencia de rodaje ni despeje de hélice bajo carga.

## Por qué se cambian los soportes del ala

En la versión anterior, los carriles ocupaban X=118…126 y 158…166: los centros estaban a **40 mm** entre sí contra **30 mm** del patrón. El agujero en X=125 invadía el borde del primer carril; el de X=155 caía fuera del segundo. La abertura terminaba en |Y|=248 y el cuerpo llegaba a 278,5. En ese montaje la carcasa intersectaba **W7 (448 mm³), W16 (336 mm³) y la piel inferior (217 mm³)** en cada semiala.

En el pozo anterior de Ø60, la **pata** invadía la piel desde **65°**; a 90° había **3,412 mm³ por lado** de volumen común. La rueda **225SL** pasó a sólo **0,094 mm a 76,5°** del borde. Por eso se conservó la posición del pivote y se revisaron tanto la sujeción como la plantilla de la piel. No se verificaron deformación de la cubierta, tolerancias del montaje ni recorrido continuo bajo carga.

## Montaje que contiene el FCStd

- Los carriles de abedul de 9 mm unen W6 y W8; W7 lleva un duplicador en cada cara. Las superficies de la brida y los dos carriles apoyan en **551,86 mm² por principal** en Z=−12; la cara inferior de brida queda en Z=−14,5. Hay cuatro taladros Ø3,2 por mano, en los mismos ejes X=125/155, |Y|=212/235: conservar sin cambios el patrón X/Y. Cada arandela Ø6,4 × 0,5 se apoya contra brida entre Z=−15 y −14,5; cada cabeza toca su cara inferior en Z=−15. La cabeza DIN 920 mide Ø4 × 1,92 (extiende hasta Z=−16,92); las otras seis, Ø5,5 × 2,5 (hasta Z=−17,5). El vástago M3×16 nace en Z=−15. Las tuercas M3 quedan en los alojamientos hexagonales superiores; asegurarlas antes de cerrar sin contaminar la rosca.
- Para copiar el rebaje del muelle al carril delantero, conservar el canto X=120,5 y medir el ancho hacia +X. En estaciones |Y| **188 / 194 / 203 / 206 / 208 / 209 / 210 / 211 / 212 / 213 mm**, los anchos son **9 / 2 / 2 / 4,5 / 6 / 6,5 / 7,6 / 8,2 / 8,6 / 9 mm**. Unir las marcas en recta y conservar los 9 mm fuera de ese tramo. El carril posterior no lleva ese alivio. El mínimo de **2 mm de madera** requiere una prueba de carga; el CAD comprueba geometría.
- En el eje delantero interior (X=125, |Y|=212) se usa un **M3×16 de cabeza reducida DIN 920**, Ø4 × 1,92 mm máximo, con arandela Ø6,4 × 0,5. No sustituir por la cabeza Ø5,5 de los otros seis tornillos: entra en el recorrido del muelle. Con los herrajes subidos a contacto con la brida y la rama larga corregida a 58,5 mm, el mínimo muelle–arandela/DIN 920 es **0,231 mm a 58°** en ambos lados; galgarlo con el conjunto real antes de encolar.
- Con la pata desplegada, desconectar el cable y retirar desde abajo los cuatro tornillos y arandelas. En las poses de extracción comprobadas, caja, pata, eje y rueda bajan **45 mm** sin cruce con la semiala, manteniendo las tuercas en su sitio. El cable flexible y los collarines reales no forman parte de esta prueba.
- El barrido de piel para la **225SL** cada 0,5° da **1,075 mm mínimos a 74,5°** en ambos lados, con el pozo local ampliado a Ø68. Extracción comprobada 45 mm con la pata abajo. La verificación física de carga, tolerancias, cable flexible y collarines sigue pendiente.
