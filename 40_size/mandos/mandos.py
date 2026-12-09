"""Mandos Curare 40. API: build(doc, lower=..., hinge=..., chord_z=...). mm."""
from importlib.util import module_from_spec, spec_from_file_location
from math import atan, degrees
from pathlib import Path
import xml.etree.ElementTree as ET
from typing import NamedTuple


# name, hatch centre x, positive station, conduit x, hinge stations
LAYOUT = (("Flap", 204, 146, 186, (68, 132, 199)),
          ("Aleron", 194, 443, 174, (229, 367, 520, 681)))


_spec = spec_from_file_location("curare_wing_geometry",
                                Path(__file__).resolve().parents[1] / "ala" / "ala.py")
_wing = module_from_spec(_spec)
_spec.loader.exec_module(_wing)
lower, hinge, chord_z = _wing.lower, _wing.hinge, _wing.chord_z


# Profiles in local mm: outer loop first, remaining closed loops are holes.
def rect(x, y, w, h):
    return [(x, y), (x+w, y), (x+w, y+h), (x, y+h)]


class Servo(NamedTuple):
    model: str
    length: float
    width: float
    height: float
    mass: float
    teeth: int
    lead: int
    shaft_x: float
    arm_y: float
    radius: float

    def journal(self,V):
        return V(self.shaft_x,self.arm_y,2+self.width/2)


SERVOS = {"Flap": Servo("DS843MG",23,9,23,8.5,15,190,6.5,14,18),
          "Aleron": Servo("DS239HV",30,10,34.5,22,21,215,9,20,16)}


def hatch(name):
    servo = SERVOS[name]
    _,_,w,h = _wing.HATCHES[0 if name=="Flap" else 1]
    w,h = w-.6,h-.6
    screws = [(sx*(w/2-3),sy*(h/2-3)) for sx in (-1,1) for sy in (-1,1)]
    lid = [rect(-w/2,-h/2,w,h),rect(servo.shaft_x-11.5,servo.arm_y-2,23,4)]
    a,b = w/2-2,h/2-1.5
    opening = [(-a+6,-b),(a-6,-b),(a,-b+6),(a,b-6),(a-6,b),(-a+6,b),
               (-a,b-6),(-a,-b+6)]
    ring = [rect(-w/2-4,-h/2-4,w+8,h+8),opening]
    return (screws, lid+[(x,y,1.1) for x,y in screws],
            ring+[(x,y,.75) for x,y in screws])
HORN = [[(-2,-16), (-2,-20), (1,-21), (18,-5), (18,1),
         (6,1), (6,-5)], (0,-18,.85)]


def export_svg(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for thickness in (2,3):
        root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                          width="272mm", height="84mm", viewBox="0 0 272 84")
        for i,name in enumerate(("Flap","Flap","Aleron","Aleron")):
            _,lid,ring = hatch(name)
            parts = [(lid,34,31),(HORN,32,80)] if thickness==2 else [(ring,34,32)]
            for profile, dx, dy in parts:
                group = ET.SubElement(root,"g",id=f'{name}_{"DI"[i%2]}_{dy}')
                for loop in profile:
                    style = dict(fill="none", stroke="black")
                    style["stroke-width"] = "0.1"
                    if isinstance(loop, tuple):
                        x, y, r = loop
                        ET.SubElement(group, "circle", cx=str(dx+67*i+x),
                                      cy=str(dy+y), r=str(r), **style)
                    else:
                        points = " ".join(f"{dx+67*i+x},{dy+y}" for x,y in loop)
                        ET.SubElement(group, "polygon", points=points, **style)
        ET.indent(root)
        ET.ElementTree(root).write(directory / f"abedul_{thickness}mm.svg",
                                   encoding="utf-8", xml_declaration=True)


def seat_placement(App, lower, x, y):
    # A rigid plywood hatch must bridge the curved skin, not cut through it.
    dx = (lower(x+28,y)-lower(x-28,y))/56
    dy = (lower(x,y+23)-lower(x,y-23))/46
    w,h = next((w,h) for cx,cy,w,h in _wing.HATCHES if (cx,cy)==(x,y))
    mx,my = int(w/2)+6,int(h/2)+6
    z = max(lower(x+i,y+j)-dx*i-dy*j
            for i in range(-mx,mx+1,2) for j in range(-my,my+1,2))
    V = App.Vector
    rot = App.Rotation(V(0,1,0), -degrees(atan(dx))).multiply(
        App.Rotation(V(1,0,0), degrees(atan(dy/(1+dx*dx)**.5))))
    return App.Placement(V(x,y,z+.25),rot)


def build(doc, lower=lower, hinge=hinge, chord_z=chord_z):
    """Callbacks use |Y|; lower(x,y) -> skin Z; hinge(y) -> (X,Z).

    Returns one group in the supplied FreeCAD document. Recompute/save by caller.
    """
    import FreeCAD as App
    import Part
    V = App.Vector
    group = doc.addObject("App::DocumentObjectGroup", "Mandos")

    def plate(profile, thickness):
        def solid(loop):
            if isinstance(loop, tuple):
                x,y,r = loop
                return Part.makeCylinder(r, thickness, V(x,y,0))
            pts = [V(x,y,0) for x,y in loop]
            return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(V(0,0,thickness))
        shape = solid(profile[0])
        for hole in profile[1:]:
            shape = shape.cut(solid(hole))
        return shape

    def bar(a, b, r):
        d = b-a
        return Part.makeCylinder(r, d.Length, a, d)

    for name, x, y, conduit, stations in LAYOUT:
        base = seat_placement(App, lower, x, y)
        servo = SERVOS[name]
        screws_xy,lid,ring = hatch(name)
        journal = servo.journal(V)
        arm_pin = journal-V(0,0,servo.radius)
        pin = base.multVec(arm_pin)
        hx, hz = hinge(pin.y)
        end = V(hx,pin.y,hz-18)

        for side in (1, -1):
            key = name + ("D" if side == 1 else "I")
            unit = doc.addObject("App::DocumentObjectGroup", "Mando"+key)
            group.addObject(unit)

            def add(label, shape, local=False):
                if local:
                    shape.Placement = base.multiply(shape.Placement)
                if side == -1:
                    shape = shape.mirror(V(0,0,0), V(0,1,0))
                obj = doc.addObject("Part::Feature", key + label)
                obj.Shape = shape
                unit.addObject(obj)
                return obj

            add("Tapa", plate(lid, 2), True)
            frame = plate(ring, 3)
            frame.translate(V(0,0,2))
            add("Marco", frame, True)
            body = add("Servo"+servo.model,Part.makeBox(servo.length,servo.height,servo.width,
                       V(-servo.length/2,-servo.height/2,2)),True)
            body.Label = f"{key} · Corona {servo.model} · {servo.mass:g} g · 6,0 V regulados"
            body.addProperty("App::PropertyMass","MasaCatalogo")
            body.MasaCatalogo = f"{servo.mass} g"
            blocks = []
            screws = []
            ears = []
            if name=="Flap":
                # Slotted transverse tabs, screws along local -Y into hardwood posts.
                for sign in (-1,1):
                    cx = sign*14.8
                    x0 = -17.5 if sign<0 else 11.5
                    lug = Part.makeBox(6,2,7,V(x0,6,3)).cut(
                        bar(V(cx,6,6.5),V(cx,8,6.5),1.15))
                    lug = lug.cut(Part.makeBox(2.7,2,2.3,V(min(cx,sign*17.5),6,5.35)))
                    ears.append(lug)
                    blocks.append(Part.makeBox(5.5,7,9,V(cx-2.75,-1,2)).cut(
                        bar(V(cx,-1,6.5),V(cx,6,6.5),.75)))
                    screws.append(bar(V(cx,0,6.5),V(cx,8,6.5),.95))
                    screws.append(bar(V(cx,8,6.5),V(cx,9,6.5),2))
            else:
                # Three flat ears in the DS239HV photo: two beside gearbox, one below.
                for cx,cy,w,h in ((-18,11,6,10),(18,11,6,10),(0,-20.25,10,6)):
                    lug = Part.makeBox(w,h,2,V(cx-w/2,cy-h/2,6))
                    slot = rect(cx-1.2,cy-2.5,2.4,5) if cx else rect(cx-2.5,cy-1.2,5,2.4)
                    hole = plate([slot],2)
                    hole.translate(V(0,0,6))
                    ears.append(lug.cut(hole))
                    blocks.append(Part.makeBox(w,h,4,V(cx-w/2,cy-h/2,2)).cut(
                        Part.makeCylinder(.75,4,V(cx,cy,2))))
                    screws.append(Part.makeCylinder(.95,6,V(cx,cy,2)))
                    screws.append(Part.makeCylinder(2,1,V(cx,cy,8)))
            add("Orejas",Part.makeCompound(ears),True)
            add("TornillosServo",Part.makeCompound(screws),True)
            screws = []
            for sx,sy in screws_xy:
                screws.append(Part.makeCylinder(.95,5,V(sx,sy,0)))
            add("Tacos", Part.makeCompound(blocks), True)
            add("Tornillos", Part.makeCompound(screws), True)
            spindle = bar(V(journal.x,servo.height/2,journal.z),journal+V(0,1,0),2)
            add("Resalte",bar(V(journal.x,servo.height/2,journal.z),
                              journal-V(0,1.3,0),3.8),True)
            add("Eje", spindle, True)
            hub = bar(journal-V(0,1,0),journal+V(0,1,0),3)
            arm = Part.makeBox(3,2,servo.radius+2,arm_pin+V(-1.5,-1,-2))
            arm = arm.fuse(hub).cut(bar(arm_pin-V(0,1,0),arm_pin+V(0,1,0),.85))
            add("Brazo",arm,True).Label = f"{key} · brazo Corona {servo.teeth}T R{servo.radius}"
            horn = plate(HORN, 2)
            horn.rotate(V(0,0,0),V(1,0,0),90)
            horn.translate(V(hx,pin.y+1,hz))
            add("Horn", horn)
            # Schematic clevises, their cross pins pass through the drilled holes.
            along = end-pin
            along.normalize()
            for label, p, d in (("HorquillaServo",pin,along),
                                ("HorquillaHorn",end,-along)):
                jaws = [bar(p+V(0,k,0),p+d*6+V(0,k,0),.7) for k in (-1.8,1.8)]
                jaws.extend([bar(p+V(0,-2.5,0),p+V(0,2.5,0),.8),
                             bar(p+d*6+V(0,-1.8,0),p+d*6+V(0,1.8,0),1)])
                add(label,Part.makeCompound(jaws))
            add("VarillaM2", bar(pin+along*6,end-along*6,1))
            for n, station in enumerate(stations,1):
                a,za = hinge(station-4)
                b,zb = hinge(station+4)
                p,q = V(a,station-4,za),V(b,station+4,zb)
                leaves = []
                for offset in (-10,1):
                    corners = [p+V(offset,0,-.4),q+V(offset,0,-.4),
                               q+V(offset+9,0,-.4),p+V(offset+9,0,-.4)]
                    leaves.append(Part.Face(Part.makePolygon(corners+corners[:1])).extrude(V(0,0,.8)))
                add(f"Bisagra{n}", bar(p,q,1.25).multiFuse(leaves))
            # Straight removable lead trunk, no connector has to pass through it.
            p = V(conduit,12,chord_z(12))
            q = V(conduit,y-32,chord_z(y-32))
            add("Vaina", bar(p,q,3).cut(bar(p,q,2.4)))
            bend = V(conduit,y-27,chord_z(y-27))
            lead_y = -servo.height/2+5
            entry = base.multVec(V(servo.length/2,lead_y,journal.z))
            # Open 270° service loop above the removable tray; reserve is
            # arc minus chord, independently of the extension length to the root.
            loop_start = base.multVec(V(-14,0,19))
            loop_mid = base.multVec(V(-4+10*(.5**.5),10*(.5**.5),19))
            loop_end = base.multVec(V(-4,-10,19))
            loop_path = Part.Wire([Part.Arc(loop_start,loop_mid,loop_end).toShape()])
            loop_section = Part.Wire([Part.makeCircle(1.4,loop_start,
                                          base.Rotation.multVec(V(0,1,0)))])
            elbow_case = base.multVec(V(servo.length/2+4,lead_y,15))
            gland = base.multVec(V(servo.length/2+4,lead_y,journal.z))
            segments = [bar(p,q,1.4),bar(q,bend,1.4),bar(bend,loop_start,1.4),
                        loop_path.makePipeShell([loop_section],True,False),
                        bar(loop_end,elbow_case,1.4),bar(elbow_case,gland,1.4),bar(gland,entry,1.4)]
            # Quarter bend from the spanwise tube into the root-bay upper exit.
            elbow = V(conduit,8,p.z+4)
            mid = V(conduit,12-4*(.5**.5),p.z+4-4*(.5**.5))
            path = Part.Wire([Part.Arc(p,mid,elbow).toShape()])
            section = Part.Wire([Part.makeCircle(1.4,p,V(0,1,0))])
            segments.append(path.makePipeShell([section],True,False))
            connector_z = _wing.surf(conduit,8,0)+12
            segments.append(bar(elbow,V(conduit,8,connector_z),1.4))
            add("Mazo", Part.makeCompound(segments))
            add("ConectorTresVias", Part.makeBox(8,4,6,V(conduit-4,6,connector_z))).Label = (
                f"{key} · señal / +6,0 V / masa")
    return group


if __name__ == "__main__":
    export_svg(Path(__file__).resolve().parents[1] / "laser" / "mandos")
