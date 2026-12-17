"""Flexión estática de las bayonetas del Hybrid. Unidades: N, mm, MPa."""
import argparse
import csv
import math
import os
from pathlib import Path
import subprocess

import FreeCAD as App
import Fem
import ObjectsFem
import Part
from feminout import importCcxFrdResults as frd


def geometria():
    ala = App.openDocument(str(Path(__file__).resolve().with_name("Ala_W4.FCStd")))
    tubos = []
    for nombre in ("Carbono12", "Carbono8"):
        forma = ala.getObject(nombre).Shape
        caja = forma.BoundBox
        d = round(caja.XLength, 6)
        interior = round(math.sqrt(d*d-4*forma.Volume/(math.pi*caja.YLength)), 6)
        assert abs(caja.YMin+caja.YMax) < 1e-6 and abs(caja.ZLength-d) < 1e-6
        tubos.append((caja.Center.x, caja.Center.z, d, interior, caja.YMax))
    # Estaciones nominales del plano (antes de inclinar las costillas).
    apoyos = [o.Shape.BoundBox.Center.y for o in (ala.GuiaDobleD, ala.W3D, ala.W4D)]
    App.closeDocument(ala.Name)
    return tubos, apoyos


def resolver(destino, tubos, a, b, fuerza, momento, modulo, nivel):
    """Medios tubos empotrados en Y=0. Dos resultantes equivalentes por tubo."""
    destino.mkdir()
    nodos, elementos, cargas, datos = {}, [], {}, []
    inercia = [math.pi*(d**4-di**4)/64 for _, _, d, di, _ in tubos]
    fb = (momento-a*fuerza)/(b-a)
    fa = fuerza-fb
    for (x, z, d, di, largo), i in zip(tubos, inercia):
        fraccion = i/sum(inercia)
        base = len(nodos)
        # Malla anular C3D20R: radio, eje Y, ángulo. Compartir la costura.
        ny = [0.]
        cortes = sorted({0., a, 18., b, largo})
        for y0, y1 in zip(cortes, cortes[1:]):
            n = math.ceil((y1-y0)/4)*nivel
            ny.extend(y0+(y1-y0)*j/(2*n) for j in range(1, 2*n+1))
        nt = 12*nivel
        indices = {}

        def nodo(r, j, k):
            clave = r, j, k % (2*nt)
            if clave not in indices:
                radio = di/2+(d-di)*r/(4*nivel)
                t = math.pi*clave[2]/nt
                num = len(nodos)+1
                indices[clave] = num
                nodos[num] = (x+radio*math.cos(t), ny[j], z+radio*math.sin(t))
            return indices[clave]

        for j in range(0, len(ny)-1, 2):
            for k in range(0, 2*nt, 2):
                for r in range(0, 2*nivel, 2):
                    caras = []
                    for h in (k, k+2, k+1):
                        caras.append([nodo(r+u, j+v, h) for u, v in
                                      ((0, 0), (2, 0), (2, 2), (0, 2))])
                    medios = [nodo(r+u, j+v, h) for h in (k, k+2)
                              for u, v in ((1, 0), (2, 1), (1, 2), (0, 1))]
                    elementos.append(caras[0]+caras[1]+medios+caras[2])
        # Carga lineal en la circunferencia exterior, pesos cuadráticos 1:4:1.
        for y, f in ((a, fa), (b, fb)):
            j = ny.index(y)
            for k in range(2*nt):
                cargas[nodo(2*nivel, j, k)] = f*fraccion*(2 if k % 2 else 1)/(3*nt)
        datos.append((d, i, fraccion, range(base+1, len(nodos)+1), largo, z))
    with (destino/"tubos.inp").open("w") as archivo:
        def linea(s):
            print(s, file=archivo)

        linea("*HEADING\nCurare 60 - N mm MPa\n*NODE")
        for num, (x, y, z) in nodos.items():
            linea(f"{num},{x:.9f},{y:.9f},{z:.9f}")
        linea("*ELEMENT,TYPE=C3D20R,ELSET=TUBOS")
        for num, e in enumerate(elementos, 1):
            linea(",".join(map(str, [num]+e[:15]))+",")
            linea(",".join(map(str, e[15:])))
        linea("*MATERIAL,NAME=EQUIVALENTE\n*ELASTIC")
        linea(f"{modulo},0.30\n*SOLID SECTION,ELSET=TUBOS,MATERIAL=EQUIVALENTE")
        linea("*NSET,NSET=RAIZ")
        for num, (_, y, _) in nodos.items():
            if y == 0:
                linea(num)
        linea("*BOUNDARY\nRAIZ,1,3\n*STEP\n*STATIC\n*CLOAD")
        for num, f in cargas.items():
            linea(f"{num},3,{f:.12g}")
        linea("*NODE PRINT,NSET=RAIZ\nRF\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    with (destino/"ccx.log").open("w") as log:
        subprocess.run(["ccx", "tubos"], cwd=destino, stdout=log, stderr=subprocess.STDOUT,
                       env=dict(os.environ, OMP_NUM_THREADS="2"), check=True)
    texto = (destino/"ccx.log").read_text()
    assert "Job finished" in texto and "*ERROR" not in texto, destino
    reacciones = {}
    for linea in (destino/"tubos.dat").read_text().splitlines():
        campos = linea.split()
        if campos and campos[0].isdigit():
            reacciones[int(campos[0])] = tuple(map(float, campos[1:]))
    resultado, = frd.read_frd_result(str(destino/"tubos.frd"))["Results"]
    filas = []
    for d, i, p, ids, largo, centro in datos:
        # Mx = -z Fy en la sección fija. Verificar cada tubo por separado.
        raiz = [n for n in ids if nodos[n][1] == 0]
        rf = sum(reacciones[n][2] for n in raiz)
        rm = -sum((nodos[n][2]-centro)*reacciones[n][1] for n in raiz)
        assert abs(rf+p*fuerza) < .001 and abs(rm+p*momento) < .1, (rf, rm)
        control = [resultado["stress"][n][1] for n in ids if nodos[n][1] == 18
                   and abs(abs(nodos[n][2]-centro)-d/2) < 1e-6]
        m18 = fa*max(a-18, 0)+fb*(b-18)
        teorica = p*m18*d/(2*i)
        assert len(control) == 2 and min(control) < 0 < max(control)
        assert max(abs(abs(s)/teorica-1) for s in control) < .04, (control, teorica)
        punta = [resultado["disp"][n].z for n in ids if nodos[n][1] == largo]
        flecha = sum(punta)/len(punta)
        viga = p*sum(f*y*y*(3*largo-y) for f, y in ((fa, a), (fb, b)))/(6*modulo*i)
        assert abs(flecha/viga-1) < .05, (flecha, viga)
        pico = max(ids, key=lambda n: abs(resultado["stress"][n][1]))
        filas.append([destino.name, int(d), len(elementos), modulo, a, b, p*fa, p*fb, rf,
                      rm/1000, p*momento*d/(2*i), teorica, min(control), max(control), viga, flecha,
                      abs(resultado["stress"][pico][1]), nodos[pico][1]])
        print(f"{destino.name} Ø{d:g}: Syy(18) = ±{max(control):.2f} MPa, Uz = {flecha:.3f} mm")
    return filas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    parser.add_argument("--e-gpa", type=float, required=True)
    parser.add_argument("--masa", type=float, default=3.5)
    parser.add_argument("--g", type=float, default=6.)
    parser.add_argument("--gui", action="store_true", help="Guardar también la vista de tensiones")
    args = parser.parse_args()
    assert all(math.isfinite(v) and v > 0 for v in (args.e_gpa, args.masa, args.g))
    carpeta = args.destino.resolve()
    carpeta.mkdir(parents=True, exist_ok=False)
    tubos, (guia, w3, w4) = geometria()
    fuerza = args.masa*9.80665*args.g/2
    momento = fuerza*4*812.8/(3*math.pi)
    filas = []
    e = args.e_gpa*1000
    for nombre, a, nivel, seleccion, modulo in (
            ("gruesa", w3, 1, tubos, e), ("base", w3, 2, tubos, e),
            ("guia", guia, 2, tubos, e), ("solo12", w3, 2, tubos[:1], e),
            ("flex20", w3, 2, tubos, 20000), ("flex30", w3, 2, tubos, 30000)):
        filas.extend(resolver(carpeta/nombre, seleccion, a, w4, fuerza, momento, modulo, nivel))
    for gruesa, fina in zip(filas[:2], filas[2:4]):
        for j in (12, 13, 15):
            assert abs(gruesa[j]/fina[j]-1) < .02, (gruesa, fina)
    with (carpeta/"resultados.csv").open("w") as archivo:
        tabla = csv.writer(archivo, lineterminator="\n")
        tabla.writerow("caso,D_mm,elementos_totales,E_MPa,a_mm,b_mm,Fa_N,Fb_N,Rz_N,Mx_Nm,"
                       "nominal_raiz_MPa,viga_18_MPa,Syy_min_18_MPa,Syy_max_18_MPa,"
                       "Uz_viga_116_mm,Uz_FEM_116_mm,pico_abs_Syy_MPa,Y_pico_mm".split(","))
        for fila in filas:
            tabla.writerow([round(v, 6) if isinstance(v, float) else v for v in fila])
    if args.gui:
        from PySide6.QtWidgets import QApplication
        import FreeCADGui as Gui
        app = QApplication.instance() or QApplication([])
        Gui.showMainWindow()
        import FemGui
    doc = App.newDocument("Bayonetas")
    analisis = ObjectsFem.makeAnalysis(doc)
    analisis.Label = f"Flexión · {args.masa:g} kg · {args.g:g} g · E equivalente {args.e_gpa:g} GPa"
    res = frd.importFrd(str(carpeta/"base/tubos.frd"), analisis)
    res.Label = "W3–W4 · medios tubos · eje longitudinal Y"
    doc.recompute()
    res.Mesh.Visibility = False
    if args.gui:
        vista = doc.Pipeline_Results.ViewObject
        vista.DisplayMode = "Surface"
        vista.Field = "Stress yy component"
        vista.updateColorBars()
        Gui.activeDocument().activeView().viewAxonometric()
        Gui.activeDocument().activeView().fitAll()
        Gui.updateGui()
    doc.saveAs(str(carpeta/"Bayonetas.FCStd"))


if __name__ == "__main__":
    main()
