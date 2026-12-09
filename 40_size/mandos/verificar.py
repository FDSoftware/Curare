"""Ejecutar con Python de FreeCAD desde cualquier directorio."""
from pathlib import Path
import xml.etree.ElementTree as ET

import FreeCAD as App
import Part
from aterrizaje import verificar as verificar_aterrizaje
import mandos as m

V = App.Vector
doc = App.newDocument()
m._wing.build(doc)
group = m.build(doc)
doc.recompute()
assert len(group.Group) == 4
for right,left in zip(group.Group[::2], group.Group[1::2]):
    for a,b in zip(right.Group,left.Group):
        assert a.Shape.isValid() and b.Shape.isValid() and a.Shape.Volume > 0
        assert abs(a.Shape.Volume - b.Shape.Volume) < 1.e-5
        assert abs(a.Shape.BoundBox.YMax + b.Shape.BoundBox.YMin) < 1.e-6

for name,x,y,_,stations in m.LAYOUT:
    servo = m.SERVOS[name]
    assert sum(servo.model in o.Label for o in doc.Objects)==2
    shapes = {o.Name.removeprefix(name+"D"): o.Shape
              for o in doc.getObject("Mando"+name+"D").Group}
    skin = doc.getObject("PielInferiorD").Shape
    for fixed in ("Tapa","Marco"):
        assert shapes[fixed].common(skin).Volume < 1.e-5, (name,fixed)
    movable = doc.getObject(name+"D").Shape
    for n in range(1,len(stations)+1):
        assert shapes[f"Bisagra{n}"].common(movable).Volume > 50, (name,n)
    for wire in ("Mazo","Vaina"):
        for fixed in ("Tapa","Marco","Tacos","Tornillos","Orejas","TornillosServo"):
            assert shapes[wire].common(shapes[fixed]).Volume < 1.e-5, (name,wire,fixed)
    assert shapes["Mazo"].common(doc.PielSuperiorD.Shape).Volume < 1.e-5
    assert shapes["Mazo"].common(shapes["Servo"+servo.model]).Volume < 1.e-5, name
    # Remove cover screws and release the external clevis. Vertical withdrawal
    # preserves XY throughout the stroke, including while crossing the skin.
    tray = Part.makeCompound([shapes[k] for k in ("Servo"+servo.model,"Orejas","Eje","Resalte",
                              "Brazo","Tacos","TornillosServo")])
    _,_,w,h = next(v for v in m._wing.HATCHES if v[:2]==(x,y))
    for shape in (tray,shapes["Tapa"]):
        box = shape.BoundBox
        assert box.XMin>x-w/2 and box.XMax<x+w/2 and box.YMin>y-h/2 and box.YMax<y+h/2
    gap = min(tray.translated(V(0,0,-dz)).distToShape(shapes["Marco"])[0] for dz in range(26))
    # Every intermediate point is within 0.5 mm of a sample.
    assert gap > .5 and tray.distToShape(doc.PielSuperiorD.Shape)[0] > 8
    assert tray.translated(V(0,0,-25)).BoundBox.ZMax < shapes["Marco"].BoundBox.ZMin
    print(f"{name}: extracción vertical 25 mm; luz mínima muestreada al marco {gap:.2f} mm")
    # Recover the exact arm journal and clevis pin from the neutral CAD.
    seat = m.seat_placement(App,m.lower,x,y)
    rot = seat.Rotation
    center = seat.multVec(servo.journal(V))
    pin = seat.multVec(servo.journal(V)-V(0,0,servo.radius))
    axis = rot.multVec(V(0,1,0))
    hx,hz = m.hinge(pin.y)
    pivot = V(hx,pin.y,hz)
    hx1,hz1 = m.hinge(pin.y+1)
    h_axis = V(hx1-hx,1,hz1-hz)
    horn = V(0,0,-18)
    length = (pin-pivot-horn).Length
    neutral_link = pivot+horn-pin
    outputs = []
    lo_servo,hi_servo = (-30,35) if name=="Flap" else (-35,40)
    for angle in range(lo_servo,hi_servo+1):
        move = App.Rotation(axis,angle)
        p = center+move.multVec(pin-center)
        arm = shapes["Brazo"].copy()
        arm.rotate(center,axis,angle)
        for fixed in ("Tapa","Marco","Orejas","TornillosServo","Servo"+servo.model,"Resalte"):
            assert arm.distToShape(shapes[fixed])[0] > .2, (name,angle,fixed)
        # Rigid rod with swivelling ends: choose near-neutral assembly branch.
        def error(theta):
            h = pivot+App.Rotation(h_axis,theta).multVec(horn)
            return (p-h).Length-length
        lo,hi = -60.,60.
        assert error(lo)*error(hi) <= 0
        for _ in range(35):
            mid = (lo+hi)/2
            if error(mid)*error(lo) <= 0:
                hi = mid
            else:
                lo = mid
        h = pivot+App.Rotation(h_axis,mid).multVec(horn)
        direction = h-p
        direction.normalize()
        rod = Part.makeCylinder(1,length-12,p+direction*6,direction)
        for fixed in ("Tapa","Marco"):
            assert rod.common(shapes[fixed]).Volume < 1.e-6, (name,angle,fixed)
        moved = movable.copy()
        moved.rotate(pivot,h_axis,mid)
        swing = App.Rotation(neutral_link,h-p) if angle else App.Rotation()
        motion = App.Placement(p-swing.multVec(pin),swing)
        for label in ("HorquillaServo","HorquillaHorn"):
            clevis = shapes[label].copy()
            clevis.Placement = motion.multiply(clevis.Placement)
            for target in (shapes["Tapa"],shapes["Marco"],moved):
                assert clevis.distToShape(target)[0] > .2, (name,angle,label)
        neighbours = ("LargueroTraseroD","AleronD","WC4CentroD") if name=="Flap" else (
                     "LargueroTraseroD","FlapD","W14PunteraD")
        for key in neighbours:
            assert moved.distToShape(doc.getObject(key).Shape)[0] > .2, (name,angle,key)
        outputs.append(mid)
    print(f"{name}: entre pasadores {length:.2f} mm; salida {min(outputs):.1f}..{max(outputs):.1f}°")

for thickness, counts in [(2,(12,20)),(3,(8,16))]:
    path = Path(m.__file__).resolve().parents[1]/"laser"/"mandos"/f"abedul_{thickness}mm.svg"
    root = ET.parse(path).getroot()
    assert root.get("viewBox") == "0 0 272 84" and root.get("width") == "272mm"
    assert tuple(len(root.findall(".//{*}"+tag)) for tag in ("polygon","circle")) == counts
    cuts = list(root.findall(".//{*}polygon")) + list(root.findall(".//{*}circle"))
    assert len({(e.tag,tuple(e.attrib.items())) for e in cuts}) == len(cuts)
    for group_svg in root:
        faces = []
        for e in group_svg:
            if e.tag.endswith("polygon"):
                pts = [V(*map(float,xy.split(",")),0) for xy in e.get("points").split()]
                wire = Part.makePolygon(pts+pts[:1])
            else:
                wire = Part.Wire([Part.makeCircle(float(e.get("r")),V(float(e.get("cx")),
                                                   float(e.get("cy")),0))])
            face = Part.Face(wire)
            if faces:
                assert faces[0].common(face).Area >= face.Area-1.e-6
                assert faces[0].OuterWire.distToShape(face)[0] > .01
            assert all(hole.distToShape(face)[0] > .01 for hole in faces[1:]), group_svg.get("id")
            faces.append(face)
print("4 grupos válidos y simétricos; SVG 1:1, contornos cerrados sin duplicados.")
verificar_aterrizaje(doc)
