"""Small NBD3 cheek extensions for the rear opening beneath the wing leading edge."""


def aplicar(nbd3, f3_cutter, bordes_de_ataque):
    """Close the side-projected opening using fuselage.build's existing cutters.

    ``f3_cutter`` is the full original F3 plus its existing 0.5 mm translated
    allowance. ``bordes_de_ataque`` is ``(leading_mold, leading_mold_i)``.
    The cheek is fused into NBD3, not made as a separate part.
    """
    import FreeCAD as App
    import Part

    # Side-projection opening: X=-3.718..5.702, Z=-16.742..-3.002 mm.
    # Extend the lower vertex by 0.8 mm to key into the existing wedge. The
    # upper tip is shortened 0.36 mm; measured clearance to each leading mold
    # is checked below rather than inferred from an unrelated opening area.
    points = [
        App.Vector(-3.718, 0, -17.542),
        App.Vector(-3.718, 0, -3.002),
        App.Vector(5.342, 0, -3.002),
    ]
    profile = Part.Face(Part.makePolygon(points + points[:1]))

    cheeks = []
    for sign in (-1, 1):
        y0, y1 = sign * 18.5, sign * 32.56
        cheek = profile.extrude(App.Vector(0, y1 - y0, 0))
        cheek.translate(App.Vector(0, y0, 0))
        cheeks.append(cheek)

    addition = cheeks[0].fuse(cheeks[1]).removeSplitter()

    # Use the complete cutter already constructed by fuselaje.build(doc), so
    # the original F3 and its translated stand-off are both excluded.
    addition = addition.cut(f3_cutter).removeSplitter()
    assert addition.common(f3_cutter).Volume < 0.001
    for leading_mold in bordes_de_ataque:
        gap = addition.distToShape(leading_mold)[0]
        assert addition.common(leading_mold).Volume < 0.001 and gap > 0.1, gap
        addition = addition.cut(leading_mold).removeSplitter()

    # The cheeks start at the battery corridor boundary; assert they do not
    # steal any of its volume (the central access remains 37 mm wide).
    battery_access = Part.makeBox(45, 37, 90, App.Vector(4, -18.5, -30))
    assert addition.common(battery_access).Volume < 0.001

    result = nbd3.fuse(addition).removeSplitter()
    if not result.isValid() or len(result.Solids) != 1:
        raise ValueError("El remate debe quedar unido al sólido NBD3")
    return result
