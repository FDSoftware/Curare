"""Respuesta local de W3 y W4 en su plano. FreeCAD, Gmsh y CalculiX; N, mm, MPa."""
import csv
import math
import os
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Part

ROOT = Path(__file__).resolve().parents[2]

E_BALSA, E_PLACA = 3000., 9000.
ESPESOR_PLACA = 1.5
V = App.Vector


def mallar(carpeta, w, cara, h):
    cara.exportBrep(str(carpeta/"perfil.brep"))
    with (carpeta/"gmsh.log").open("w") as log:
        subprocess.run(["gmsh", "-2", "perfil.brep", "-clmax", str(h), "-order", "2",
                        "-format", "msh2", "-o", "perfil.msh"], cwd=carpeta, check=True,
                       stdout=log, stderr=subprocess.STDOUT)
    texto = (carpeta/"perfil.msh").read_text().splitlines()
    ini = texto.index("$Nodes")+2
    nodos = {}
    for fila in texto[ini:texto.index("$EndNodes")]:
        n,x,y,z = fila.split()
        assert abs(float(z)) < 1e-6
        nodos[int(n)] = float(x), float(y)
    agujeros = sorted((e.Curve.Center.x, e.Curve.Center.y, e.Curve.Radius)
                      for e in cara.Edges if isinstance(e.Curve, Part.Circle) and e.isClosed())
    assert len(agujeros) == 2
    # Fondos de las dos muescas de 5 mm, en las coordenadas de la costilla.
    apoyos = [e for e in cara.OuterWire.Edges if 5 < e.Length < 5.03 and 76 < e.CenterOfMass.x < 90]
    assert len(apoyos) == 2
    fijos, pesos = set(), [{}, {}]
    grupos = {"BALSA":[], "DOBLE":[]}
    alto = {3: 12.70, 4: 10.93}[w]
    bajo = -13.58
    placa = [(60,bajo+4),(70,bajo),(182,bajo),(192,bajo+4),
             (192,alto-4),(182,alto),(70,alto),(60,alto-4)]
    def dentro(x,y):
        return all((b[0]-a[0])*(y-a[1]) >= (b[1]-a[1])*(x-a[0])
                   for a,b in zip(placa,placa[1:]+placa[:1]))
    for fila in texto[texto.index("$Elements")+2:texto.index("$EndElements")]:
        datos = list(map(int,fila.split()))
        ids = datos[3+datos[2]:]
        if datos[1] == 9:
            a,b,c = (nodos[i] for i in ids[:3])
            assert (b[0]-a[0])*(c[1]-a[1]) > (b[1]-a[1])*(c[0]-a[0])
            centro = [(x+y+z)/3 for x,y,z in zip(a,b,c)]
            grupos["DOBLE" if dentro(*centro) else "BALSA"].append(ids)
        elif datos[1] == 8:
            puntos = [nodos[i] for i in ids]
            for e in apoyos:
                if all(e.BoundBox.XMin-1e-5 <= x <= e.BoundBox.XMax+1e-5 and
                       abs(y-e.CenterOfMass.y) < .005 for x,y in puntos):
                    fijos.update(ids)
            for peso,(x,y,r) in zip(pesos,agujeros):
                if all(abs(math.dist(p,(x,y))-r)<1e-5 for p in puntos):
                    arco = 2*r*math.asin(math.dist(*puntos[:2])/(2*r))
                    for i,factor in zip(ids,(1,1,4)):
                        peso[i] = peso.get(i,0)+arco*factor/6
    for peso,(_,_,r) in zip(pesos,agujeros):
        total = sum(peso.values())
        assert abs(total-2*math.pi*r)<1e-4 and not fijos.intersection(peso)
        for i in peso:
            peso[i] /= total
    assert all(grupos.values()) and len(fijos) >= 10
    return nodos, grupos, fijos, pesos


def resolver(d, fuerzas, con_placa, nodos, grupos, fijos, pesos):
    d.mkdir()
    # Espesor común de cálculo 2 mm; misma deformación plana y mismo Poisson.
    e = E_BALSA+(E_PLACA*ESPESOR_PLACA/2 if con_placa else 0)
    with (d/"apoyo.inp").open("w") as f:
        f.write("*HEADING\nCurare 60 - N mm MPa\n*NODE\n")
        for n,(x,y) in nodos.items():
            f.write(f"{n},{x:.9f},{y:.9f},0\n")
        j = 0
        for grupo,els in grupos.items():
            f.write(f"*ELEMENT,TYPE=CPS6,ELSET={grupo}\n")
            for el in els:
                j += 1
                f.write(",".join(map(str,[j]+el))+"\n")
            modulo = e if grupo=="DOBLE" else E_BALSA
            f.write(f"*MATERIAL,NAME={grupo}\n*ELASTIC\n{modulo},0.30\n")
            f.write(f"*SOLID SECTION,ELSET={grupo},MATERIAL={grupo}\n2.\n")
        for nombre,ns in (("FIJO",fijos),("PASO",set(pesos[0])|set(pesos[1]))):
            f.write(f"*NSET,NSET={nombre}\n")
            for n in sorted(ns):
                f.write(f"{n}\n")
        f.write("*BOUNDARY\nFIJO,1,2\n*STEP\n*STATIC\n*CLOAD\n")
        for fuerza,peso in zip(fuerzas,pesos):
            for n,p in peso.items():
                f.write(f"{n},2,{fuerza*p:.12g}\n")
        f.write("*NODE PRINT,NSET=FIJO\nRF\n*NODE PRINT,NSET=PASO\nU\n*NODE FILE,OUTPUT=2D\nU\n*END STEP\n")
    with (d/"ccx.log").open("w") as log:
        subprocess.run(["ccx","apoyo"],cwd=d,stdout=log,stderr=subprocess.STDOUT,
                       env=dict(os.environ,OMP_NUM_THREADS="2"),check=True)
    log = (d/"ccx.log").read_text()
    assert "Job finished" in log and "*ERROR" not in log and "*WARNING" not in log, d
    valores = {}
    for fila in (d/"apoyo.dat").read_text().splitlines():
        campos = fila.split()
        if campos and campos[0].isdigit():
            valores[int(campos[0])] = float(campos[1]), float(campos[2])
    reaccion = sum(valores[i][1] for i in fijos)
    par = sum(nodos[i][0]*valores[i][1]-nodos[i][1]*valores[i][0] for i in fijos)
    par += sum(f*sum(nodos[i][0]*p for i,p in peso.items()) for f,peso in zip(fuerzas,pesos))
    assert abs(reaccion+sum(fuerzas)) < .01 and abs(par)<1, (reaccion,par)
    u = [sum(valores[i][1]*p for i,p in peso.items()) for peso in pesos]
    trabajo = sum(f*t for f,t in zip(fuerzas,u))
    assert trabajo > 0
    return [len(nodos),j,*fuerzas,reaccion,*u,trabajo]


def guardar(out):
    import Fem
    import ObjectsFem
    from PySide6.QtWidgets import QApplication
    import FreeCADGui as Gui
    qt = QApplication.instance() or QApplication([])
    Gui.showMainWindow()
    import FemGui
    from feminout import importCcxFrdResults as frd

    doc = App.newDocument("Apoyos")
    for w in (3,4):
        for caso in ("sin","con"):
            analisis = ObjectsFem.makeAnalysis(doc)
            analisis.Label = f"W{w} · {caso} placa de abedul"
            resultado = frd.importFrd(str(out/f"W{w}_1.5"/caso/"apoyo.frd"),analisis,
                                      result_name_prefix=f"W{w}_{caso}_")
            assert resultado.Mesh.FemMesh.FaceCount and resultado.DisplacementLengths
            campo, = analisis.getObjectsOfType("Fem::FemPostPipeline")
            campo.Label = f"W{w} {caso} placa · desplazamiento"
            campo.ViewObject.DisplayMode = "Surface"
            campo.ViewObject.Field = "Displacement Magnitude"
            campo.ViewObject.updateColorBars()
            campo.Visibility = w == 4 and caso == "con"
    doc.recompute()
    Gui.updateGui()
    for obj in doc.Objects:
        if obj.TypeId in ("Fem::FemMeshObjectPython", "Fem::FemResultObjectPython"):
            obj.Visibility = False
    vista = Gui.activeDocument().activeView()
    vista.setCamera("#Inventor V2.1 ascii\nOrthographicCamera { position 146 0 500 "
                    "orientation 0 0 1 0 height 350 focalDistance 500 }")
    Gui.updateGui()
    doc.saveAs(str(out/"Apoyos.FCStd"))


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    with (ROOT/"fem/resultados.csv").open() as f:
        base = {int(r["D_mm"]):r for r in csv.DictReader(f) if r["caso"]=="base"}
    doc = App.openDocument(str(ROOT/"fem/Ala_W4.FCStd"))
    with (out/"resultados.csv").open("w") as f:
        tabla = csv.writer(f,lineterminator="\n")
        tabla.writerow("costilla,h_mm,placa,nodos,elementos,F12_N,F8_N,R_N,U12_mm,U8_mm,FU_Nmm".split(","))
        for w,campo in ((3,"Fa_N"),(4,"Fb_N")):
            fuerzas = [-float(base[d][campo]) for d in (12,8)]
            pieza = doc.getObject(f"W{w}D").Shape
            cara = max(pieza.Faces,key=lambda f:f.Area)
            cara.translate(V(0,-cara.CenterOfMass.y,0))
            cara.rotate(V(),V(1,0,0),-90)
            if cara.normalAt(0,0).z < 0:
                cara.reverse()
            for h in (3.,1.5):
                carpeta = out/f"W{w}_{h:g}"
                carpeta.mkdir()
                malla = mallar(carpeta,w,cara,h)
                for placa in (False,True):
                    fila = resolver(carpeta/("con" if placa else "sin"),fuerzas,placa,*malla)
                    print(w,h,placa,fila)
                    tabla.writerow([w,h,int(placa),*[round(v,7) for v in fila]])
    App.closeDocument(doc.Name)
    if "--gui" in sys.argv:
        guardar(out)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
