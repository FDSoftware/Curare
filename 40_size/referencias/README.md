# Lectura de las fuentes

- [Ala](ala.pdf): planta de un panel, sección D–D, detalle de diedro y secuencia de montaje. Se ha girado la hoja 180° para que las leyendas se lean de pie.
- [Fuselaje y empenaje](fuselaje_y_empenaje.pdf): planta, alzado, secciones A–A/B–B/C–C, deriva, timón y estabilizador con sección E–E. Se mantienen juntos para poder relacionar el asiento del ala y el del estabilizador con el eje del fuselaje.

Los dos son **recortes del plano**, no archivos de corte. [El original](../../40_size_original/Curare_40_MK_oz6141.pdf) contiene una imagen de 7098 × 4872 píxeles a 150 ppp en una hoja. Los recortes conservan esa misma imagen y la escala de página. Imprimir al 100 %, sin «ajustar a página»; entre las rayas de la barra añadida deben medirse 100 mm. La barra comprueba la impresión, no corrige posibles deformaciones del escaneo.

El cajetín indica **1450 mm** de envergadura, **1250 mm** de longitud, **39 dm²**, **2,3–2,5 kg** y motor **40 SR / 6,5 cc**. El detalle `DIHEDRAL` indica **55 mm con el panel opuesto apoyado en la mesa**. No confundirlo con el detalle `ANHEDRAL` del estabilizador. La sección D–D representa un corte concreto, no una colección de plantillas de todas las costillas.

La [reseña de Steve Polkinghorne, *Radio Modeller*, octubre de 1982](../../40_size_original/Curare_40_MK_oz6141_review_RM.pdf) describe en su primera página las piezas troqueladas, los dos refuerzos centrales de contrachapado y el mando concéntrico de flaps y alerones. Su ejemplar llevaba tren fijo. La segunda página muestra las fotos del montaje y cita recorridos de su ejemplar: **alerones ¼″ por lado; flaps ⅝″ por lado** acoplados al elevador, y **40°** de flap para aterrizaje. La reseña describe un montaje particular; si un espesor expresado en pulgadas difiere de la llamada métrica del plano, conservar ambas procedencias.

Para reproducir los recortes, con Python y `pypdf`:

```sh
python 40_size/referencias/separar_plano.py
```
