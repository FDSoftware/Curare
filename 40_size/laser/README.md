# Preparación del corte

Para el taller usar **[los SVG por tablero](tableros/)** y su [inventario](tableros/piezas.csv). Importar a **1:1 en milímetros**, sin «ajustar a página». Los [formatos de madera y las excepciones por tamaño](TABLEROS.md) están documentados. Las carpetas `ala/`, `fuselaje/` y `mandos/` son las fuentes de esos tableros: cortar un juego u otro, nunca los dos. Los tubos, casquillos, varillas, herrajes y listones comerciales no se obtienen cortando una silueta en balsa.

Los paños inferiores salen con sobremedida. El hueco de cada tren EFLG330 se transfiere **después de conformar la piel**, con la [plantilla en planta a 1:1](../ala/calado_principales_1a1.svg). La plantilla no es una pieza del lote láser.

**Probar antes del lote.** En un retal de cada material y espesor real, cortar [el cupón](calibracion/cupon.svg) por la línea central, sin compensación en el CAM. La trayectoria exterior es de 100 × 20 mm y el cuadrado interior de 10 × 10 mm; cortar primero el cuadrado. Conservar el cuadrado extraído y medir, en el mismo eje, su ancho y el del hueco. La mitad de la diferencia es una estimación del ancho de corte. Repetir en el otro eje. Aplicar la compensación en el CAM una sola vez y comprobar con una pieza que realmente deba encastrar.

La [referencia de madera para Aerostar](catalogo/README.md) contiene el surtido publicado de tablas y varillas. La [guía de compras](TABLEROS.md) incluye los **siete servos Corona y la madera** en [un mismo CSV](tableros/compra.csv); la [preparación de cada tablero](tableros/preparacion.csv) indica dónde calibrar el espesor o unir tablas por el canto. La barra de los PDF de referencia sirve para comprobar una impresora. El cupón sirve para comprobar la importación y el corte en el material del taller.
