"""Verificación offline: ejecutar con el Python de FreeCAD tras generar."""
import csv
from math import degrees
import sys
from xml.etree import ElementTree as ET

import FreeCAD as App
import Mesh
import Part
import ala
import bancada_tren


def check():
    doc = App.newDocument("VerificarAla")
    group = ala.build(doc)
    doc.recompute()
    solids = [o for o in doc.Objects if o.TypeId == "Part::Feature"]
    for obj in solids:
        assert obj.Shape.isValid() and obj.Shape.Volume > 0 and len(obj.Shape.Solids)==1, obj.Name

    for x0,x1,perfil in bancada_tren.perfiles(ala):
        puntos = [App.Vector(x0,bancada_tren.Y0+y,z) for y,z in perfil]
        bruto = Part.Face(Part.makePolygon(puntos+puntos[:1])).extrude(App.Vector(x1-x0,0,0))
        carril = doc.getObject(f"CarrilTren{round((x0+x1)/2)}D")
        assert carril.Shape.cut(bruto).Volume < .001, (carril.Name, "falta madera para el bisel")

    def clear(first,second):
        a,b = doc.getObject(first).Shape,doc.getObject(second).Shape
        if a.BoundBox.intersect(b.BoundBox):
            assert a.common(b).Volume < .001, (first,second)

    for side in "DI":
        for rib,(doubler,_) in zip(("W6","W7","W7","W8"),ala.DOUBLERS):
            a,b = (doc.getObject(n+side).Shape for n in (rib,doubler))
            area = sum(f.common(g).Area for f in a.Faces for g in b.Faces
                       if f.BoundBox.intersect(g.BoundBox))
            minimum = 1890 if rib == "W7" else 1900
            assert area>minimum and a.common(b).Volume<.001, (side,rib,doubler,area)
        for od in (12,8):
            for name in ("Raiz","W4","ApoyoUnion","W5","Vaina"+str(od),"TopeFondo"+str(od),
                         "LargueroSuperior","LargueroInferior","CarrilTren125","CarrilTren155"):
                clear("Tubo"+str(od),name+side)
            tube = doc.getObject("Tubo"+str(od))
            stop = doc.getObject("TopeFondo"+str(od)+side)
            assert "carbono" in tube.MaterialEspecificado
            assert abs(tube.Shape.distToShape(stop.Shape)[0]-.5)<.001
            sleeve = "Vaina"+str(od)+side
            for rib in ("Raiz","W4","ApoyoUnion"):
                clear(sleeve,rib+side)
                gap = doc.getObject(sleeve).Shape.distToShape(doc.getObject(rib+side).Shape)[0]
                assert abs(gap-.1)<.001, (sleeve,rib,gap)
        fasteners = ["PuenteRetencion"]+[n+side for n in (
            "AnclajeHaya","TornilloM3x16","TuercaAutofrenanteM3","ArandelaM3","TapaTuerca")]
        for i,name in enumerate(fasteners):
            for other in fasteners[:i]+["Tubo12","Tubo8","Raiz"+side,"W4"+side,"PielSuperior"+side,
                                       "AlmaContinua"+side,"SoporteTeton"+side,
                                       "LargueroSuperior"+side,"LargueroInferior"+side]:
                clear(name,other)
        # Bloque unido a los tres elementos portantes por superficies de contacto.
        block = doc.getObject("AnclajeHaya"+side).Shape
        for n in ("Raiz","W4","AlmaContinua"):
            # OCC puede clasificar el contacto de dos sólidos como vacío: verificar caras.
            area = sum(f.common(g).Area for f in block.Faces for g in doc.getObject(n+side).Shape.Faces
                       if f.BoundBox.intersect(g.BoundBox))
            assert area > 45, (n,area)
        clear("Flap"+side,"Aleron"+side)
        clear("CierreAccesoFilm","PielSuperior"+side)
        tongue = doc.getObject("LenguetaM4"+side)
        fixed = doc.getObject("WC4Centro"+side).Shape
        assert tongue in doc.getObject("Semiala"+side).Group
        clear(tongue.Name,"WC4Centro"+side)
        sign = 1 if side=="D" else -1
        bounds = tongue.Shape.BoundBox
        assert sorted((sign*bounds.YMin,sign*bounds.YMax)) == [1,23]
        assert (bounds.ZMin,bounds.ZMax) == (-1,1)
        axis = App.Vector(308,sign*12,-40)
        bore = Part.makeCylinder(2.25,80,axis)
        assert tongue.Shape.common(bore).Volume < .001 and fixed.common(bore).Volume < .001
        collar = Part.makeCylinder(2.5,.25,App.Vector(308,sign*12,1)).cut(bore)
        assert abs(fixed.common(collar).Volume-collar.Volume) < .001
        top = max((f for f in tongue.Shape.Faces if abs(f.CenterOfMass.z-1)<1e-6),
                  key=lambda f:f.Area)
        assert sum(top.common(f).Area for f in fixed.Faces) > 390
        access = Part.makeCylinder(5.5,39,axis)
        assert fixed.common(access).Volume < .001
        washer = Part.makeCylinder(4.5,.8,App.Vector(308,sign*12,-1.8)).cut(bore)
        seat = sum(f.common(g).Area for f in tongue.Shape.Faces for g in washer.Faces)
        assert abs(seat-ala.pi*(4.5**2-2.25**2)) < .001
        # Se conserva WC4 a ambos lados de la junta, en los ejes nuevo y antiguo.
        seam = Part.makeBox(4,.5,1,App.Vector(307,min(0,sign*.5),-.5))
        assert abs(fixed.common(seam).Volume-seam.Volume)<.001
        for name in ("SoporteTeton","BordeAtaque","FalsoAtaque"):
            clear("TetonHaya"+side,name+side)
    assert doc.getObject("LenguetaM4") is None
    assert abs(group.Shape.BoundBox.YLength-1450) < .01
    locked = doc.TornilloM3x16D.Shape.copy()
    locked.translate(App.Vector(0,1,0))
    assert locked.common(doc.PuenteRetencion.Shape).Volume > 1
    # Levantar tornillos y puente del ala ya fuera del fuselaje, antes de separar.
    for dz in (1,7,18):
        bridge = doc.PuenteRetencion.Shape.copy()
        bridge.translate(App.Vector(0,0,dz))
        for name in ("RaizD","RaizI","PielSuperiorD","PielSuperiorI"):
            assert bridge.common(doc.getObject(name).Shape).Volume < .001
    # Mover derecha en la dirección real de extracción, sin el puente.
    for displacement in (1,25,55,100):
        tongue = doc.LenguetaM4D.Shape.copy()
        tongue.translate(App.Vector(0,displacement,0))
        assert tongue.common(doc.WC4CentroI.Shape).Volume < .001
        for name in ("RaizD","W4D","ApoyoUnionD","Vaina12D","Vaina8D","TopeFondo12D","TopeFondo8D"):
            test = doc.getObject(name).Shape.copy()
            test.translate(App.Vector(0,displacement,0))
            for tube in (doc.Tubo12,doc.Tubo8):
                assert test.common(tube.Shape).Volume < .001

    # Medición independiente en vértices de los sólidos reales (no en sus parámetros).
    _,angle = ala.setup(ala.SLOPE)
    pose = App.Rotation(App.Vector(1,0,0),degrees(angle))
    # El plano mide el ala apoyada por la madera, antes de poner tornillos
    # y retráctiles. Una cabeza bajo el intradós no define el diedro.
    table = min(pose.multVec(v.Point).z for hand in "DI"
                for name in ("PielInferior","W14Puntera","BordeAtaque",
                             "WC4Centro","Flap","Aleron")
                for v in doc.getObject(name+hand).Shape.Vertexes)
    joint = doc.W13D.Shape.BoundBox.YMax
    skin,tip = doc.PielInferiorD.Shape,doc.W14PunteraD.Shape
    assert abs(skin.BoundBox.YMax-joint)<.001 and abs(tip.BoundBox.YMin-joint)<.001
    verts = [v.Point for shape in (skin,tip) for v in shape.Vertexes if abs(v.Point.y-joint)<.001]
    tip_clearance = min(pose.multVec(v).z for v in verts)-table
    assert abs(tip_clearance-55) < .4, tip_clearance
    # Cruce real contra el conjunto hermano integrado, no sólo cilindros ideales.
    sys.path.insert(0,str(ala.HERE.parent/"mandos"))
    import mandos
    mandos.build(doc,lower=ala.lower,hinge=ala.hinge,chord_z=ala.chord_z)
    for x,y,w,h in ala.HATCHES:
        for side,sign in (("D",1),("I",-1)):
            skin = doc.getObject("PielInferior"+side).Shape
            for u,v in ((1,0),(-1,0),(0,1),(0,-1)):
                for margin in (-.25,.25):
                    px,py = x+u*(w/2+margin),sign*(y+v*(h/2+margin))
                    probe = Part.makeLine(App.Vector(px,py,-45),App.Vector(px,py,45))
                    assert (skin.common(probe).Length>1) == (margin>0), (x,y,w,h,side,u,v)
    # Los cuatro agujeros de la EFLG330 deben quedar libres a través del
    # intradós; no sustituir por el centro del hueco ni por su envolvente.
    for side,sign in (("D",1),("I",-1)):
        skin = doc.getObject("PielInferior"+side).Shape
        for x in (125,155):
            for y in (212,235):
                probe = Part.makeLine(App.Vector(x,sign*y,-45),
                                      App.Vector(x,sign*y,45))
                assert skin.common(probe).Length < .001, (side,x,sign*y)
    gear = ala.calado_tren()
    join_parts = ["Tubo12","Tubo8","PuenteRetencion"] + [
        n+"D" for n in ("Vaina12","Vaina8","TopeFondo12","TopeFondo8",
                        "AnclajeHaya","TornilloM3x16","TuercaAutofrenanteM3","TapaTuerca","ArandelaM3")]
    gear_gap = min(gear.distToShape(doc.getObject(n).Shape)[0] for n in join_parts)
    assert gear_gap > 20
    leg = Part.makeBox(10,89,5,App.Vector(135,144,-19))
    for name in ("W6D","W15_refuerzoD"):
        assert leg.distToShape(doc.getObject(name).Shape)[0] >= 1.49
    servo_gap = float("inf")
    for name,_,_,_,_ in mandos.LAYOUT:
        for side in "DI":
            for piece,*_ in ala.parts():
                for item in ("Vaina","Mazo","ConectorTresVias"):
                    clear(name+side+item,piece+side)
            for item in ("Mazo","Vaina","ConectorTresVias"):
                for n in ("PielSuperior","PielInferior","Pasacables174","Pasacables186"):
                    clear(name+side+item,n+side)
        for n in join_parts:
            servo_gap = min(servo_gap,doc.getObject(name+"DServo"+mandos.SERVOS[name].model).Shape.distToShape(
                doc.getObject(n).Shape)[0])
            for obj in doc.getObject("Mando"+name+"D").Group:
                clear(obj.Name,n)
    # El eje de las bisagras es oblicuo. Ensayar también el punto conflictivo original.
    x,z = ala.hinge(59)
    pivot = App.Vector(x,59,z)
    x1,z1 = ala.hinge(60)
    axis = App.Vector(x1-x,1,z1-z)
    flap_gap = float("inf")
    for angle in list(range(41))+[32.3]:
        flap = doc.FlapD.Shape.copy()
        flap.rotate(pivot,axis,angle)
        gap = flap.distToShape(doc.LargueroTraseroD.Shape)[0]
        flap_gap = min(flap_gap,gap)
    assert flap_gap>.5,flap_gap
    # Comprueba los contornos de cada fichero y su índice de cantidades.
    with (ala.LASER/"indice.csv").open() as f:
        entries = list(csv.DictReader(f))
    expected = {(e["archivo"],e["pieza"]+"_"+e["mano"]) for e in entries}
    assert len(expected)==len(entries)
    tabs = [e for e in entries if e["pieza"]=="LenguetaM4"]
    assert sorted(e["mano"] for e in tabs)==["D","I"]
    webs = [e for e in entries if e["pieza"]=="AlmaContinua"]
    assert sorted(e["mano"] for e in webs)==["D","I"]
    assert not any(e["pieza"].startswith("Alma_") for e in entries)
    assert all(doc.getObject("AlmaContinua"+side) is not None for side in "DI")
    seen = set()
    for path in ala.LASER.glob("*.svg"):
        root = ET.parse(path).getroot()
        assert root.get("width").endswith("mm") and root.get("height").endswith("mm")
        for item in root:
            key = item.get("id")
            if key.startswith("LenguetaM4_"):
                polygon,circle = item
                points = [tuple(map(float,p.split(","))) for p in polygon.get("points").split()]
                xs,ys = zip(*points)
                assert (max(xs)-min(xs),max(ys)-min(ys)) == (22,20)
                assert (float(circle.get("cx"))-min(xs),float(circle.get("cy"))-min(ys),
                        float(circle.get("r"))) == (11,13,2.25)
            if key.startswith("Pano"):
                key = key[:-1]+"_"+key[-1]
            seen.add((path.name,key))
        shapes = set()
        for e in root.iter():
            if e.tag.endswith("polygon"):
                coords = [tuple(map(float,p.split(","))) for p in e.attrib["points"].split()]
                vs = [App.Vector(x,y,0) for x,y in coords]
                wire = Part.makePolygon(vs+vs[:1])
                face = Part.Face(wire)
                assert face.isValid() and face.Area > 1
                key = tuple(sorted(coords))
            elif e.tag.endswith("circle"):
                key = tuple(e.get(attr) for attr in ("cx","cy","r"))
            else:
                continue
            assert key not in shapes,(path,key)
            shapes.add(key)
    assert expected == seen, expected.symmetric_difference(seen)
    for path in (ala.HERE/"guias").glob("*.stl"):
        mesh = Mesh.Mesh(str(path))
        assert mesh.isSolid() and mesh.Volume > 0 and mesh.countComponents()==1
    print(f"{len(solids)} sólidos; {len(entries)} piezas láser; 3 STL cerrados. "
          f"Mesa–intradós W13/W14 CAD: {tip_clearance:.2f} mm (objetivo 55). "
          f"Unión–reserva de tren: {gear_gap:.2f} mm. Unión–caja servo: {servo_gap:.2f} mm. "
          f"Flap–larguero: {flap_gap:.2f} mm.")
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    check()
