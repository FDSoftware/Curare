# Contrachapado en W3 y W4 · comparación con CalculiX

[Alcance histórico: ala W4 de 232 mm](../Ala_W4.FCStd), copia fija que lee
[este generador](costillas.py). Estos resultados locales corresponden sólo
a esa geometría y a su unión antigua; no se deben extrapolar al nuevo montaje
de 684 mm ni a sus apoyos o unión. Los tramos de tubo de 500 mm mencionados
en el análisis de bayonetas no sirven como referencia para el montaje de
684 mm.

[Cuatro resultados en FreeCAD](Apoyos.FCStd) · [Tabla de ocho corridas](comparacion.csv) ·
[Generador](costillas.py) · [Cargas de las bayonetas](../README.md)

En el caso base de 3,5 kg y 6 g, **la placa de 1,5 mm reduce entre un
54 % y un 66 % el desplazamiento local de los alojamientos** en este
modelo de membrana. La vaina trasera se mueve más porque está más lejos
del larguero. La comparación es de rigidez, no de carga de rotura.

![W4 con placa: módulo del desplazamiento en metros](w4.png)

| Costilla y alojamiento | Fuerza aplicada a la madera | Sin placa | Con placa | Reducción |
|---|---:|---:|---:|---:|
| W3 delantero | +253,1 N | 0,148 mm | 0,050 mm | 66 % |
| W3 trasero | +66,0 N | 1,387 mm | 0,585 mm | 58 % |
| W4 delantero | −334,8 N | 0,095 mm | 0,032 mm | 66 % |
| W4 trasero | −87,3 N | 1,562 mm | 0,713 mm | 54 % |

Se informa el valor absoluto del desplazamiento vertical medio en el
perímetro de cada orificio, ponderado por longitud de arco, respecto a
los fondos fijos de las dos muescas de larguero. En la tabla CSV el signo
positivo corresponde al extradós. `FU_Nmm` suma fuerza por desplazamiento
en ambos perímetros (dos veces la energía elástica en el modelo lineal).
En FreeCAD ocultar el campo visible antes de activar otro. El mapa muestra
el módulo del vector de desplazamiento de cada nodo, no la media de la tabla;
las escalas de colores se ajustan por separado.

## Modelo y comprobaciones

- Geometría: cara plana local de cada costilla derecha de
  `Ala_W4.FCStd`, exportada desde FreeCAD a BREP. El eje Y del
  cálculo 2D corresponde a la altura de la costilla. Se usan los contornos
  de abedul de `costillas.py` y el centroide de cada triángulo para asignar
  la zona reforzada. Se aproxima el taladro de la placa por el de la balsa
  (Ø14,3/10,3); se omite el escalón radial de 0,10 mm.
- Tensión plana CPS6. Balsa de 2 mm, E = 3 GPa; contrachapado de 1,5 mm,
  E = 9 GPa; ambos isótropos con ν = 0,30. **Son supuestos**, no mediciones.
  En la región encolada se suma `E·t` con deformación común: 19 500 N/mm
  frente a 6000 N/mm de balsa sola. Se conserva el espesor de cálculo de
  2 mm con E equivalente de 9750 MPa. No permite leer la tensión individual
  de cada capa ni su flexión fuera del plano.
- Se invierte el signo de las fuerzas del [caso base](../resultados.csv)
  para aplicarlas a la madera. Se distribuyen en cada circunferencia completa
  con pesos de arista cuadrática 1:4:1. No se resuelven el contacto unilateral
  ni la presión real en las vainas. Cada par usa la misma malla y restricciones.
- Se verificaron fuerza y momento por reacciones. Sumas de reacción vertical:
  −319,16 N en W3 y +422,13 N en W4. Al pasar de tamaño máximo de 3 a
  1,5 mm los desplazamientos cambian hasta un 5,9 % respecto de la malla
  fina. Es sensibilidad de malla, no un límite de error garantizado.

La veta de la balsa, la rigidez del larguero, el epoxi, la piel y la unión
con el resto del ala pueden cambiar sustancialmente los valores absolutos.
No aplicar estos resultados a la variante de 684 mm: sus ejes y apoyos cambian.

Con Python de FreeCAD 1.1.4 y `gmsh` y `ccx` en el PATH, desde `60-size/`:

```sh
python3 fem/apoyos/costillas.py /ruta/nueva --gui
```

Usar una carpeta inexistente. Sin `--gui` se genera sólo el cálculo y su
CSV `resultados.csv` (publicado como `comparacion.csv`), sin abrir pantalla.
