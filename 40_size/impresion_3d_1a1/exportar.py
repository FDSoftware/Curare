"""Kit de presentación P1S. Ejecutar con el Python de FreeCAD sobre el FCStd guardado."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import FreeCAD as App
import Mesh
import Part
from dividir import dividir
from malla import guardar


ROOT = Path(__file__).resolve().parents[1]
LIMITE = 210.0
V = App.Vector
GRUPOS = ("FuselajeEmpenaje", "Ala", "Mandos", "HerrajesF8", "TrenAbajo")
CAMPOS = ("stl","cantidad","grupo","objeto","etiqueta","uso","cuerpo","tramo",
          "x_mm","y_mm","z_mm","triangulos","origen_x","origen_y","origen_z",
          "qx","qy","qz","qw")


def objetos(grupo):
    for obj in grupo.Group:
        if obj.isDerivedFrom("Part::Feature"):
            yield grupo.Name, obj
        elif hasattr(obj, "Group"):
            yield from objetos(obj)


def categoria(grupo, nombre):
    if nombre.startswith("Reserva"):
        return "galgas/electronica", "envolvente de instalación"
    if grupo == "TrenAbajo":
        return "galgas/tren_desplegado", "réplica de tren; usar mecanismo real para recorrido"
    if (grupo == "HerrajesF8" or any(s in nombre for s in
            ("Tornillo","Tuerca","Arandela","PletinaMotor","Varilla","CamisaGas",
             "Servo","Bisagra","Horquilla","Conector","Mazo")) or
            nombre.startswith(("Tubo","TetonHaya"))):
        return "galgas/"+grupo, "réplica dimensional; sustituible por componente real"
    return "estructura/"+grupo, "pieza de montaje"


def orientar(s):
    """Apoyar una cara exterior plana amplia sin poner vertical una tira larga."""
    b = s.optimalBoundingBox(False)
    medidas = (b.XLength, b.YLength, b.ZLength)
    eje = medidas.index(min(medidas))
    vertical = V(0,0,1)
    rot_base = App.Rotation((V(1,0,0),V(0,1,0),vertical)[eje], vertical)
    for f in sorted((f for f in s.Faces if isinstance(f.Surface, Part.Plane)),
                    key=lambda f:-f.Area):
        normal = f.normalAt(0,0)
        rot = App.Rotation(normal,V(0,0,-1))
        orientada = s.copy()
        orientada.Placement = App.Placement(V(),rot).multiply(s.Placement)
        bb = orientada.optimalBoundingBox(False)
        if (bb.ZLength <= max(8,1.5*min(medidas)) and
                abs(rot.multVec(f.CenterOfMass).z-bb.ZMin)<.03):
            return orientada,rot
    orientada = s.copy()
    orientada.Placement = App.Placement(V(),rot_base).multiply(s.Placement)
    return orientada,rot_base


def cuerpos(obj):
    solids = obj.Shape.Solids
    if len(solids) == 1 or obj.Name.startswith("Pata"):
        # En el CAD las dos ramas y el muelle son tres cuerpos de referencia.
        return solids
    union = solids[0].multiFuse(solids[1:]).removeSplitter()
    if not union.isValid() or not union.Solids:
        if all(s.isValid() and s.Volume > 0 for s in solids):
            return solids
        raise ValueError(f"{obj.Name}: unión de los cuerpos inválida")
    return union.Solids


def exportar_objeto(dest, grupo, obj):
    carpeta, uso = categoria(grupo, obj.Name)
    directorio = dest/carpeta
    directorio.mkdir(parents=True,exist_ok=True)
    filas = []
    solidos = cuerpos(obj)
    for i, s in enumerate(solidos,1):
        orientada, rot = orientar(s)
        caja = orientada.optimalBoundingBox(False)
        if LIMITE < max(caja.XLength,caja.YLength) <= 1.415*LIMITE:
            diagonal = App.Rotation(V(0,0,1),45)
            alternativa = orientada.copy()
            alternativa.Placement = App.Placement(V(),diagonal).multiply(orientada.Placement)
            b = alternativa.optimalBoundingBox(False)
            if max(b.XLength,b.YLength,b.ZLength) <= LIMITE:
                orientada,rot = alternativa,diagonal.multiply(rot)
        tramos = list(dividir(orientada, LIMITE))
        diferencia = abs(sum(t.Volume for t in tramos)-s.Volume)
        if not tramos:
            raise ValueError(f"{obj.Name}: corte vacío")
        if diferencia > max(.01,s.Volume*1e-5):
            # OCC integra las superficies curvas de cada lado por separado.
            # Comprobar los restos reales, sin confundir integración con hueco.
            falta = orientada.cut(tuple(tramos)).Volume
            sobra = sum(t.cut(orientada).Volume for t in tramos)
            if max(falta,sobra) > .01:
                raise ValueError(f"{obj.Name}: tras el corte faltan {falta} y sobran {sobra} mm³")
        for j,t in enumerate(tramos,1):
            bb = t.optimalBoundingBox(False)
            size = (bb.XLength,bb.YLength,bb.ZLength)
            if max(size) > LIMITE+.02:
                raise ValueError(f"{obj.Name}: excede el límite de impresión {size}")
            origen = V(bb.XMin,bb.YMin,bb.ZMin)
            local = t.copy()
            local.translate(-origen)
            sufijo = (f"_c{i:02}" if len(solidos)>1 else "") + (
                f"_t{j:02}de{len(tramos):02}" if len(tramos)>1 else "")
            path = directorio/(obj.Name+sufijo+".stl")
            caras = guardar(local,path)
            inversa = rot.inverted()
            filas.append((path.relative_to(dest).as_posix(),1,grupo,obj.Name,obj.Label,uso,i,j,
                          *(round(k,4) for k in size),caras,
                          *(round(k,6) for k in inversa.multVec(origen)),
                          *(round(k,10) for k in inversa.Q)))
    return filas


def generar(archivo, dest):
    doc = App.openDocument(str(archivo.resolve()))
    firma = hashlib.sha256(archivo.read_bytes()).hexdigest()
    cache = dest/".progreso"
    cache.mkdir(parents=True,exist_ok=True)
    marca = cache/"origen.txt"
    if marca.exists() and marca.read_text()!=firma:
        raise ValueError("Elegir un directorio nuevo: hay piezas de otro FCStd")
    marca.write_text(firma)
    filas, fallos, incluidos = [], [], set()
    try:
        for grupo in GRUPOS:
            for padre,obj in objetos(doc.getObject(grupo)):
                if obj.Name in incluidos:
                    raise ValueError(f"Pieza duplicada: {obj.Name}")
                incluidos.add(obj.Name)
                registro = cache/(obj.Name+".json")
                try:
                    if registro.exists():
                        rows = json.loads(registro.read_text())
                        if not all((dest/r[0]).is_file() for r in rows):
                            raise ValueError("Faltan archivos de la exportación previa")
                    else:
                        rows = exportar_objeto(dest,padre,obj)
                        registro.write_text(json.dumps(rows,ensure_ascii=False))
                    filas.extend(rows)
                except Exception as exc:
                    fallos.append(f"{obj.Name}: {exc}")
                    print("ERROR",fallos[-1],flush=True)
        esperados = {obj.Name for obj in doc.Objects if obj.isDerivedFrom("Part::Feature")}
        excluidos = {o.Name for g in (doc.TrenArriba,doc.CrucesArriba) for o in g.Group}
        assert incluidos == esperados-excluidos
        if fallos:
            raise ValueError("\n".join(fallos))
        for p in sorted((ROOT/"ala/guias").glob("*.stl")):
            m = Mesh.Mesh(str(p))
            assert m.isSolid()
            b = m.BoundBox
            size = (b.XLength,b.YLength,b.ZLength)
            assert max(size) <= LIMITE
            m.translate(-b.XMin,-b.YMin,-b.ZMin)
            ruta = dest/"utiles"/p.name
            ruta.parent.mkdir(exist_ok=True)
            m.write(str(ruta))
            filas.append((ruta.relative_to(dest).as_posix(),2,"Útiles",p.stem,p.stem,
                          "útil de montaje; imprimir dos",1,1,*size,m.CountFacets,
                          b.XMin,b.YMin,b.ZMin,0,0,0,1))
        paths = {r[0] for r in filas}
        reales = {p.relative_to(dest).as_posix() for p in dest.rglob("*.stl")}
        if len(paths) != len(filas) or paths != reales:
            raise ValueError(f"STL sin correspondencia con el índice: {paths ^ reales}")
        with (dest/"piezas.csv").open("w",newline="",encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(CAMPOS)
            w.writerows(filas)
        (dest/"origen.txt").write_text(f"Curare_40.FCStd  SHA-256: {firma}\n"
                                      f"{len(incluidos)} objetos físicos y envolventes.\n"
                                      f"{len(filas)} STL distintos, incluidos los 3 útiles.\n"
                                      f"Pose subida y volúmenes de cruce omitidos: {len(excluidos)}.\n")
        print((dest/"origen.txt").read_text())
    finally:
        App.closeDocument(doc.Name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino",type=Path,help="Directorio dedicado; usar uno nuevo si cambia el generador")
    parser.add_argument("--avion",type=Path,default=ROOT/"freecad/Curare_40.FCStd")
    args = parser.parse_args()
    generar(args.avion,args.destino)
