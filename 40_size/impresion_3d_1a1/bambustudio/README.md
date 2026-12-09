# Curare 40 · proyectos para Bambu Lab P1S a escala 1:1

| Abrir en Bambu Studio | Planchas del archivo | Piezas | PLA y tiempo estimados |
|---|---|---:|---|
| [Estructura base](Curare_40_P1S_01-33_Estructura_base.3mf) | 01–09 semiala derecha y puente común; 10–18 semiala izquierda; 19–33 fuselaje y empenaje fijo | 199 | 2,95 kg · 101 h 47 min |
| [Servos y tren](Curare_40_P1S_01-05_Servos_y_tren.3mf) | 01 siete servos; 02 tren principal; 03 tren de nariz; 04–05 fijaciones | 68 | 142 g · 3 h 54 min |

Para imprimir sólo el armazón, abrir el primer archivo con **Archivo → Abrir proyecto**. Contiene costillas, largueros, bordes fijos, uniones alares, carriles estructurales, cuadernas y proa. No contiene pieles de las alas, superficies móviles, mandos, cubierta transparente, electrónica, galgas ni útiles. Los tubos de carbono, tetones y tornillería de unión del ala son piezas físicas de montaje: no se han colocado réplicas en el proyecto de estructura.

Los **24 tramos de larguero** apoyan en su cara lateral ancha. `LargueroSuperiorD_t01de04.stl` está en la plancha **09** y apoya en **1.780 mm²**. Se comprobó en el G-code que los 24 comienzan en la primera capa y no requieren trayectorias de soporte. Las cuñas enterizas `NBD1` y `NBD3` están en las planchas **33** y **29**; `GuiaRadioMedia` y `GuiaRadioTrasera`, en las **25** y **26**.

El segundo archivo es independiente. Las siete réplicas de servo corresponden a dos alerones, dos flaps, gas, dirección y profundidad. Se imprime una sola pose del tren: **12 piezas** del tren principal y **7 de nariz**. Las **42 fijaciones** de servos y tren se separan en dos planchas opcionales si se dispone de los herrajes reales. Son galgas para verificar montaje y espacio; no reproducen el funcionamiento de los equipos.

**Impresión:** P1S, boquilla de 0,4 mm, PLA Basic, capa de 0,20 mm y placa PEI texturizada. Los soportes automáticos quedan habilitados para las piezas que los necesiten. Imprimir cada plancha elegida una vez, sin autoorganizar ni reescalar. Ambos archivos se laminaron en Bambu Studio 02.08.01.55 y se verificaron las trayectorias de las 267 piezas; no se hizo una impresión física.

[Índice por pieza](planchas.csv) · [cantidades, tiempos y material por plancha](resumen_planchas.csv). La numeración comienza en 1 **en cada proyecto**. Referencia de los STL: `Curare_40.FCStd`, SHA-256 `8daf73415b50bb26da346da3a4aac2dd28e9e41d32957af1e41c0ea8921d90ba`.
