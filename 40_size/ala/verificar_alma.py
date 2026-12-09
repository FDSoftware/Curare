"""Verificación CAD del alma montada y sus superficies de asiento."""
from math import hypot

import FreeCAD as App
from FreeCAD import Vector
import Part

import ala
import alma


def _boxes_overlap(a,b):
    eps = 1e-6
    return (a.XMin <= b.XMax + eps and a.XMax + eps >= b.XMin and
            a.YMin <= b.YMax + eps and a.YMax + eps >= b.YMin and
            a.ZMin <= b.ZMax + eps and a.ZMax + eps >= b.ZMin)


def _face_area(a,b,y_band=None):
    """Area from common(face, face), optionally clipped to a span bay."""
    area = 0.0
    clip = None
    if y_band:
        y0,y1 = y_band
        clip = Part.makeBox(500,y1-y0,100,Vector(-100,y0,-50))
    for face_a in a.Faces:
        for face_b in b.Faces:
            if not _boxes_overlap(face_a.BoundBox,face_b.BoundBox):
                continue
            shared = face_a.common(face_b)
            for face in shared.Faces:
                if face.Area > 1e-7:
                    if clip:
                        face = face.common(clip)
                    area += face.Area
    return area


def check():
    doc = App.newDocument("VerificarAlmaCurare40")
    web = alma.forma(ala)
    assert web.isValid() and web.Volume > 0 and len(web.Solids) == 1
    print("alma-solid", flush=True)

    # The laser profile is one closed piece and fits the ordered 920 x 600 stock.
    contour = alma.perfil(ala)
    wire = Part.makePolygon([Vector(u, z, 0) for u, z in contour] +
                            [Vector(contour[0][0], contour[0][1], 0)])
    face = Part.Face(wire)
    assert wire.isClosed() and face.isValid() and face.Area > 1000
    us, zs = zip(*contour)
    assert max(us) - min(us) < alma.STOCK[0]
    assert max(zs) - min(zs) < alma.STOCK[1]
    print("laser-profile", flush=True)

    # Build exactly the production parts. `parts()` already returns notched
    # ribs; never feed those profiles through perfil_costilla a second time.
    slots = alma.ranuras(ala)
    assert [slot[0] for slot in slots] == list(ala.NAMES)
    pieces = {name: (y,t,poly,holes) for name,y,t,wood,poly,holes in ala.parts()
              if name in ala.NAMES}
    assert len(pieces) == len(ala.NAMES)

    def wire(y,poly):
        points = [Vector(x,y,z) for x,z in poly]
        return Part.makePolygon(points + points[:1])

    def tube(x,y,z,r,length):
        return Part.makeCylinder(r,length,Vector(x,y,z),Vector(0,1,0))

    ribs = {}
    for name in ala.NAMES:
        y,t,poly,holes = pieces[name]
        rib = Part.Face(wire(y-t/2,poly)).extrude(Vector(0,t,0))
        for x,z,r in holes:
            rib = rib.cut(tube(x,y-t,z,r,2*t))
        assert rib.isValid() and len(rib.Solids) == 1, name
        ribs[name] = rib
        contact = rib.common(web)
        assert contact.Volume < .02, (name, "overlap", contact.Volume)
        area = _face_area(rib,web)
        assert area > .1, (name, "no hay contacto", area)
    print("rib-interlocks", flush=True)
    stations = alma.loft_stations(ala)
    assert tuple(alma._ys(ala)) == stations
    assert set(alma.LOFT_STATIONS).issubset(stations)
    assert tuple(alma.LOFT_STATIONS) == (0,110,257,443,625,699,ala.TIP_JOINT_Y)

    def rail(face):
        sections = [wire(y,ala.alma_spar_band(y,face)) for y in stations]
        solid = Part.makeLoft(sections,True,True)
        assert solid.isValid() and len(solid.Solids) == 1
        return solid

    rails = {"superior": rail(0), "inferior": rail(1)}
    print("rail-solids", flush=True)
    centers = [(1.5 if i == 0 else y, 3 if i <= 2 else 2)
               for i, y in enumerate(ala.STATIONS)]
    minimum_ratio = 1.0
    maximum_planing = 0.0
    for y in stations:
        a, b = ala.spar(y), ala.spar(y) + 5
        bottom, top = alma._levels(ala, y)
        maximum_planing = max(
            maximum_planing,
            *(abs(ala.surf(x, y, 0) - 12 - top) for x in (a, b)),
            *(abs(ala.lower(x, y) + 12 - bottom) for x in (a, b)))
    # Test both support rails and every rib bridge in production cross-sections.
    for rail_name, rail_shape in rails.items():
        total_contact = web.common(rail_shape)
        assert total_contact.Volume < .02, (rail_name, total_contact.Volume)
        for (left, left_t), (right, right_t) in zip(centers, centers[1:]):
            y0, y1 = left + left_t / 2, right - right_t / 2
            assert y1 > y0
            area = _face_area(web,rail_shape,(y0,y1))
            expected = alma._width(ala) * (y1-y0)
            ratio = area / expected
            minimum_ratio = min(minimum_ratio, ratio)
            assert ratio > .95, (rail_name, left, right, area, expected)
        for name,rib in ribs.items():
            seat = rib.common(rail_shape)
            assert seat.Volume < .02, (name, rail_name, "solape", seat.Volume)
            area = _face_area(rib,rail_shape)
            assert area > .1, (name, rail_name, "sin asiento", area)

    slope = (ala.spar(625) - ala.spar(0)) / 625
    actual_thickness = alma._width(ala) / hypot(1, slope)
    assert abs(actual_thickness - alma.THICKNESS) < 1e-9, actual_thickness
    rear0, rear625, rear699 = (alma.x_trasera(ala, y) for y in (0, 625, 699))
    assert abs(rear0 - (ala.spar(0) + 5)) < .001
    assert abs(rear625 - (ala.spar(625) + 5)) < .001
    assert abs(rear699 - (ala.spar(699) + 5)) < .001
    old_tip = 82 + .256 * (ala.edges(699)[1] - ala.edges(699)[0])
    tail_adjustment = ala.spar(699) - old_tip
    assert 3.0 < tail_adjustment < 3.4, tail_adjustment

    print(f"Alma montada: {len(slots)} costillas con contacto, cero volumen común; "
          f"ambos listones con apoyo por vano ≥{minimum_ratio:.1%}; "
          f"espesor normal {actual_thickness:.3f} mm; cepillado máximo "
          f"{maximum_planing:.2f} mm; eje Y699 ajustado {tail_adjustment:.2f} mm.")
    doc.addObject("Part::Feature", "Alma").Shape = web
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    check()
