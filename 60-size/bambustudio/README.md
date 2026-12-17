# Curare 60 Hybrid · prueba de armado 1:1 en P1S

[Abrir proyecto 3MF](Curare_60_P1S_1a1.3mf) · [Mapa numerado de las 33 planchas](mapa.html) · [Índice de piezas](planchas.csv) · [Consumo por plancha](consumo.csv)

En Bambu Studio, usar **Archivo → Abrir proyecto**. Mantener la escala al **100 %**
y el reparto guardado para que coincida con el mapa. En **Preparar** se ven los
tramos distribuidos en las camas; el proyecto también guarda las posiciones de
**Ensamblaje** del [avión](../Curare_60_assembly.FCStd).

Perfil: **Bambu Lab P1S**, boquilla de **0,4 mm**, Bambu PLA Basic, PEI texturizado,
capa de 0,20 mm, dos paredes, relleno del 15 %, detección de paredes delgadas y
soporte normal automático. El 3MF es editable. Laminar la plancha elegida con
el filamento y la placa que se vayan a usar.

## Por dónde empezar

![Plancha 01 con las doce piezas identificadas](primera.png)

1. **01 · 89 g, 2 h 17 min.** Probar las cuatro varillas en F4 y la lengüeta
   del tramo delantero del asiento en la U superior. Presentar los dos tramos
   del asiento a tope. Comprobar el poste, el patín, el fondo y los triangulares
   siguiendo el [detalle del talón y F4](../fuselaje/asientos.md).
2. **02 y 03.** Agregar los tramos 5 y 6 de cada costado, el tramo central
   del fondo, las dos S1 y las salidas interiores del estabilizador. Las tres
   primeras planchas suman **291 g y 6 h 27 min**. Para presentar además la
   deriva y el timón, buscar `Deriva` y `Timon` en las planchas 06 y 15.
3. **04 y 05.** Para probar la raíz del ala, las costillas W3 y W4 están
   enteras en diagonal, primero la izquierda y luego la derecha. Las 22
   costillas W3–W13 se imprimen enteras.

Identificar las piezas antes de levantarlas con el [mapa](mapa.html), que se
abre localmente en el navegador. `I` y `D` son izquierda y derecha en el
sentido de vuelo. `_t02de04` indica el segundo de cuatro tramos: del morro a
la cola para el fuselaje, de la raíz a la punta para cada semiala y mitad
del estabilizador, y de −Y a +Y para los dos tubos centrales.
Los cortes son planos, **sin solapes ni espigas añadidas**. Alinear las caras
de corte sobre una regla o plantilla y sujetarlas temporalmente por fuera.
Las medidas son nominales: comprobar en seco la holgura de impresión antes
de repetir un encastre. Las réplicas son para presentación en banco.

## Reparto y estimaciones de Studio

| Planchas | Contenido | Objetos imprimibles | PLA | Tiempo |
|---|---|---:|---:|---:|
| 01–03 | Prueba de cola y costados traseros | 21 | 291 g | 6 h 27 min |
| 04–28 | Resto de la estructura, semialas y mandos | 183 | 2312 g | 58 h 48 min |
| 29–30 | Dorso, cúpula y las dos mitades del capó | 6 | 687 g | 15 h 04 min |
| 31–32 | Réplicas de motor, tanque, bancada, tren, servos, radio y herrajes | 63 | 494 g | 12 h 11 min |
| 33 | Réplicas de los tubos y vainas, en vertical con borde exterior de 6 mm | 16 | 96 g | 4 h 22 min |

Para el **armazón abierto** usar 01–28 (204 objetos, 2,60 kg, 65 h 15 min).
Para la unión de las semialas usar los tubos y vainas reales o presentar
las réplicas de la 33. La maqueta completa suma **3,88 kg y 96 h 51 min**,
sin contar los cambios de plancha. Los tiempos se redondean por separado.

El proyecto conserva los **221 sólidos** de `../mallas/`. Se seccionaron
44 piezas largas para la P1S. De los 309 objetos resultantes, 289 se imprimen;
los otros 20 (`Epoxi…`) representan la película de adhesivo de 0,15 mm de
las vainas, visible con la impresión desactivada.

## Verificación y regeneración

Se reabrió y laminó el proyecto con Bambu Studio **02.08.01.55**. Se verificaron
las 33 planchas, los 289 identificadores con extrusión en primera capa y las
posiciones de ensamblaje contra los STL originales, con tolerancia de 0,001 mm
en sus vértices. El laminador devolvió éxito sin advertencias por plancha.
La consola registró mensajes internos `ZFiller` y un fallo de la ventana de
previsualización OSMesa en el entorno sin pantalla. Se comprobaron los G-code
generados; las vistas del mapa provienen de las mallas. Falta la prueba física.

Desde esta carpeta, con Python 3.12 y `numpy scipy trimesh manifold3d shapely
opencv-python-headless pillow`. Los comandos usan un directorio temporal nuevo
y los perfiles instalados en `~/.config/BambuStudio/system/BBL`:

```sh
kit=$(mktemp -d)
studio="$HOME/BambuStudio_ubuntu24.04-v02.08.01.55-20260715113557.AppImage"
export OPENBLAS_NUM_THREADS=1
python preparar.py "$kit"
python semilla.py "$studio" "$kit"
python distribuir.py "$kit"
python proyecto.py "$kit"
(
    cd "$kit" || exit 1
    "$studio" --datadir "$kit/config" --arrange 0 --orient 0 --slice 0 \
        --export-3mf "$kit/laminado.3mf" Curare_60_P1S_1a1.3mf
)
python verificar.py "$kit" "$kit/laminado.3mf"
python mapa.py "$kit"
```

Abrir `Curare_60_P1S_1a1.3mf` del directorio generado. `laminado.3mf` se usa
solo para contrastar geometría, recorridos y estimaciones.
