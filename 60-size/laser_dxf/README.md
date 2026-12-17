# Curare 60 Hybrid · DXF por plancha

**Un kit del montaje 55AX, escala 1:1 en mm.** Se distribuyeron las 128 referencias
de la cotización en 165 recortes identificados. Hay 28 DXF, uno por plancha,
incluidos cuatro opcionales del dorso. Los espesores corresponden al material
de partida, no al MDF usado para estimar el precio.

[Mapa de planchas](planchas.png) · [Inventario por grabado](piezas.csv) ·
[Guía de empalmes](empalmes.png)

## Preparar la madera

| Carpeta | Formato útil X × Y (mm) | Planchas | Recortes |
|---|---:|---:|---:|
| `balsa_2mm` | 900 × 80 | 5 | 36 |
| `balsa_3mm` | 900 × 80 | 1 | 8 |
| `balsa_5mm` | 900 × 80 | 8 | 22 |
| `balsa_6mm` | 900 × 80 | 1 | 2 |
| `balsa_8mm` | 900 × 80 | 2 | 11 |
| `balsa_10mm` | 900 × 80 | 4 | 21 |
| `balsa_12mm` | 900 × 80 | 5 | 9 |
| `contrachapado_abedul_1p5mm` | 300 × 110 | 1 | 6 |
| [`contrachapado_3mm`](contrachapado_3mm/contrachapado_3mm_n01.dxf) | 900 × 600 | 1 | 50 |

La balsa sigue el formato de Atelier Artística de la guía de compras. Veta en
X, paralela al lado largo. Elegir balsa dura para la tabla de 3 mm por los cuatro
largueros de estabilizador. El contrachapado de 3 mm ocupa una sola plancha
con 900 × 600 mm útiles de la placa de 920 × 600. La columna `material_original`
conserva la referencia de las 18 piezas de abedul, 7 de álamo y 3 de liviano.
En la misma plancha se cortan las 22 láminas de los siete apoyos siguientes.
Al elegir una sola madera, comprobar su resistencia en las placas del tren y
las fijaciones del ala, y el peso añadido en el fuselaje.

## Laminados de 3 mm

Agrupar por los tres primeros dígitos del grabado. El cuarto indica la capa.
Encolar las caras planas, prensar y medir después del curado. Calibrar el
espesor final repartiendo el rebaje entre ambas caras exteriores.

| Grupo I / D | Pieza | Capas por pieza | Espesor nominal → final | Acabado |
|---|---|---:|---|---|
| 109 / 125 | Regletas de la bandeja baja | 2 | 6 → 5 mm | Copiar la curva de los refuerzos. |
| 110 / 126 | Carriles del tren de proa | 3 | 9 → 9 mm | Comprobar 22 mm libres entre caras. |
| 111 / 127 | Anclajes del puente M3 | 4 | 12 → 10 mm | Alinear los pasos Ø3. Ya calibrado el taco, abrir desde arriba la cajera ciega Ø5 de 8 mm de profundidad. |
| 128 | Apoyo F8 | 4 | 12 → 10 mm | Alinear los dos pasos Ø4,5 a 24 mm entre centros. |

El espesor real de la placa y las líneas de cola afectan el resultado. Validar
el laminado, la fijación del tren y la retención de los insertos antes de volar.

## Operaciones de láser

- Importar en milímetros, sin ajustar a página ni centrar cada pieza por separado.
  El origen es la esquina inferior izquierda. La plancha no lleva un marco de corte.
  Hay 2 mm o más entre piezas y al borde, salvo el fondo 085 de 78 mm en
  `balsa_5mm_n08.dxf`: queda **1 mm por canto**. Comprobar el ancho útil.
- **GRABADO** (rojo): grabar superficialmente las áreas de los dígitos de 3 mm.
  **CENTRO_CIEGO** (azul): marcar cinco cruces del capó, sin atravesar la madera.
  **CORTE** (negro/blanco): cortar primero los huecos y luego el exterior.
  Ajustar la compensación de ancho de corte en el CAM tras probar un retal.
- Abrir la columna `grabado` como texto para conservar los ceros. Los primeros
  tres dígitos remiten al inventario de `compras/Curare_60_estimacion_laser_2026-12-17.zip`.
  El cuarto identifica una banda o una capa cuando hay varias. I/D se leen en
  sentido de vuelo. `X_mm`, `Y_mm` localizan la esquina inferior izquierda de
  la envolvente en la plancha. Para reconstruir los empalmes, deshacer el giro
  indicado y situar esa esquina en `armado_X_mm`, `armado_Y_mm` del conjunto.

## Armado y límites del despiece

- Las 22 W y 14 S se conservan enteras. En W3–W7 y sus refuerzos los círculos
  de Ø2 son pilotos: terminar Ø14,3 y Ø10,3 con el diedro presentado. Mantener
  los cuatro largueros de ala de 800 mm continuos. Comprobar sus secciones
  con las ranuras reales y las muescas del estabilizador con el listón de 6,5 mm.
- Costados: tres bandas de arriba abajo, cada una con proa y cola. Izquierda:
  `0251 + 0261`, `0252 + 0262`, `0253 + 0263`. Derecha: `0511 + 0521`,
  `0512 + 0522`, `0513 + 0523`. Girar 0523 media vuelta. La unión recupera
  el alzado tras recortar el capó y el escape, **1179,62 × 156,43 mm**.
  Validar en seco las juntas oblicuas, su refuerzo y la curvatura del fuselaje.
  Los DXF no incorporan la compensación elástica del curvado.
- Se usa F4 enteriza, bandeja baja, F1 con calado y capó impreso sin F0.
  Ajustar en el montaje las cajeras de los costados, F8, bandeja, asientos
  y biseles. Los pasos de los tetones en F2 se taladran al presentar el ala.
- **Brutos propuestos:** las siluetas de piezas 3D y los listones requieren
  tallado, inglete o calibrado según `preparacion`. Revisar antes de cortar
  los códigos 076–128, en particular el puente superior de 2,5 mm.
  El abedul de las raíces es una propuesta.
  El fondo 085 sigue las dos pendientes longitudinales; comprobar el canal
  del tren y la salida del escape. Para el remate 094 comprobar el espesor
  real: la envolvente orientada del CAD ronda 8,05 mm frente a 8 nominales.
- Puntas de ala 090/093: laminar 10 + 10 + 6 y perfilar a 25,4 mm. Asiento
  078: dos capas de 10. Deriva 079 y timón 095: unir por el canto según la guía.
  **Dorso opcional:** `balsa_12mm_n02` a `n05` son ocho mitades para formar
  un bruto de cuatro capas de 12 mm, por parejas 0801–0802 hasta 0807–0808.
  Si se construye hueco, omitir esos cuatro DXF; `n01` contiene el marco trasero.
- No hay perfiles definidos de balsa de 1 mm en este inventario. Faltan
  los desarrollos de los revestimientos y la confirmación de las piezas de
  hoja 5 ajenas al montaje, incluidas las placas Hoop Pine y monturas de servo.
  No se duplican las dos posibles falsas narices de hoja 6. El ajuste físico
  y la resistencia de los empalmes siguen pendientes.

## Regeneración desde el repositorio

Con Python 3.12, fuente DejaVu Sans, `ezdxf`, `numpy`, `shapely`, `scipy`,
`trimesh`, `rectpack` y `pillow`, ejecutar desde `60-size/laser_dxf/`:

```sh
python -B generar.py /ruta/nueva
```

Se usan los SVG, las mallas, el reparto de costillas y los códigos de compras
del directorio `60-size/`. El generador reabre cada DXF y comprueba unidades,
contornos, huecos, separaciones, marcas y correspondencia con el despiece.
