"""Verificación integrada de F4/F5/F6/F7 en FreeCAD o en un FCStd final."""
from pathlib import Path
import sys

import FreeCAD as App
import Part


def verificar(doc):
    group = doc.getObject("FuselajeEmpenaje")
    assert group is not None, "Falta FuselajeEmpenaje"

    def shape(key):
        obj = doc.getObject(key)
        assert obj is not None, f"Falta {key}"
        assert obj.Shape.isValid() and len(obj.Shape.Solids) == 1 and obj.Shape.Volume > 0, (
            key, obj.Shape.isValid(), len(obj.Shape.Solids), obj.Shape.Volume)
        return obj.Shape

    def gap(a, b):
        return shape(a).distToShape(shape(b))[0]

    def contact(a, b):
        return sum(f.common(g).Area for f in shape(a).Faces for g in shape(b).Faces
                   if f.BoundBox.intersect(g.BoundBox))

    assert gap("F4", "LateralI") < .01 and gap("F4", "LateralD") < .01
    assert shape("F4").common(shape("LateralI")).Volume < .001
    assert shape("F4").common(shape("LateralD")).Volume < .001
    for hand in "ID":
        assert contact("F4", "Lateral" + hand) > 1, ("asiento lateral F4", hand)
    assert gap("F4", "F11") < .01, "F4 debe apoyar en F11"
    assert shape("F4").common(shape("F11")).Volume < .001
    for key in ("F8A", "F8B", "F8C"):
        assert shape("F4").common(shape(key)).Volume < .001, key
    for key in ("VarillaFusDireccion", "VarillaFusProfundidad"):
        rod = shape(key)
        assert shape("F4").common(rod).Volume < .001, ("paso", key)
        normal = doc.F4.LaserNormal
        axis_origin = normal * ((3650 - 1768) * (25.4 / 150))
        for face in rod.Faces:
            cyl = face.Surface
            if not isinstance(cyl,Part.Cylinder) or abs(cyl.Radius-2.5)>.001:
                continue
            if not face.BoundBox.XMin < axis_origin.x < face.BoundBox.XMax:
                continue
            direction,point = cyl.Axis,cyl.Center
            center = point + direction * (
                (axis_origin.dot(normal) - point.dot(normal)) / direction.dot(normal))
            if abs(center.y) < 23:
                tunnel = Part.makeCylinder(4.5, 30, center - direction * 15, direction)
                assert shape("F4").common(tunnel).Volume < .001, ("Ø9 mandos", key)
                break
        else:
            raise AssertionError(("no se encontró el eje del mando", key))

    for key in ("F6", "F7"):
        obj = doc.getObject(key)
        assert obj and obj in group.Group, key
        assert gap(key, "PisoCabina") < .01, (key, "piso")
        assert shape(key).common(shape("PisoCabina")).Volume < .001, (key, "piso")
        assert shape(key).common(shape("Cabina")).Volume < .001, (key, "cubierta")
        assert shape(key).common(shape("F5")).Volume < .001, (key, "F5")
        assert gap(key, "Cabina") > .05, (key, "holgura cubierta")
        assert gap(key, "F5") > .05, (key, "holgura F5")
        for prop in ("LaserNormal", "LaserAxis1", "LaserAxis2"):
            assert hasattr(obj, prop), (key, prop)
        normal = getattr(obj, "LaserNormal")
        assert (normal.z > .35 if key=="F6" else normal.z < -.35), (key,normal)
        depths = [v.Point.dot(normal) for v in shape(key).Vertexes]
        assert abs(max(depths)-min(depths)-3) < .001, key
        a1, a2 = getattr(obj, "LaserAxis1"), getattr(obj, "LaserAxis2")
        assert abs(normal.Length - 1) < 1e-6
        assert abs(a1.Length - 1) < 1e-6 and abs(a2.Length - 1) < 1e-6
        assert abs(normal.dot(a1)) < 1e-6 and abs(normal.dot(a2)) < 1e-6
        assert abs(a1.dot(a2)) < 1e-6
        planar = [face for face in shape(key).Faces if face.Area > 1e-5]
        assert planar and all(isinstance(face.Surface, Part.Plane) for face in planar), key
        print(key, "láser: normal", tuple(round(x, 6) for x in normal),
              "eje1", tuple(round(x, 6) for x in a1),
              "eje2", tuple(round(x, 6) for x in a2),
              "contacto piso", round(contact(key, "PisoCabina"), 2), "mm²;",
              "luz cubierta/F5", round(gap(key, "Cabina"), 3),
              round(gap(key, "F5"), 3), "mm")

    assert shape("F5").common(shape("Cabina")).Volume < .001
    assert any(isinstance(f.Surface,Part.Cylinder) and abs(f.Surface.Radius-4)<.001
               for f in shape("F5").Faces), "Falta el paso Ø8 de F5"
    assert shape("F7").common(shape("F5")).Volume < .001
    print("F5/cubierta: distancia", round(gap("F5", "Cabina"), 3),
          "mm, volumen común 0; F7/F5", round(gap("F7", "F5"), 3), "mm")
    for hand in "ID":
        assert contact("F5", "Lateral" + hand) > 1, ("arraigo F5", hand)
    assert contact("F5", "F11") > 1, "arraigo F5/F11"
    print("F4: arco único válido; apoyos laterales/F11; mandos, F8 y tornillos libres")
    print("F5: arraigo lateral/F11; sin penetración de cubierta")
    print("F6/F7: sólidos únicos, contacto real con piso, libres de cubierta/F5")


def main():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1]).resolve()
        doc = App.openDocument(str(path))
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from fuselaje import build

        doc = App.newDocument("VerificarCuadernas")
        build(doc)
    doc.recompute()
    verificar(doc)
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    main()
