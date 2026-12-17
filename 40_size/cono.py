"""Envolvente exterior del cono comercial MK de 52 mm, separado de F1."""
from math import degrees, radians, tan

import FreeCAD as App
import Part

from fuselaje import ANGLE, MM, side


def montar(doc):
    # (u, semidiámetro en píxeles): alzado, desde el vértice hasta el
    # centro del plato inclinado. La cota impresa Ø52 prevalece sobre la tinta.
    lecturas = ((46, 0), (49, 20), (55, 34), (65, 47), (80, 61),
                (110, 83), (150, 105), (200, 127), (250, 143),
                (280, 150), (322, 157))
    v = App.Vector
    perfil = [v((u-322)*MM, 0, 26*radio/157) for u, radio in lecturas]
    curva = Part.BSplineCurve()
    curva.interpolate(perfil)
    seccion = Part.Wire([curva.toShape(), Part.makeLine(perfil[-1], v()),
                         Part.makeLine(v(), perfil[0])])
    forma = Part.Face(seccion).revolve(v(), v(1, 0, 0), 360)
    # La bancada coloca el centro de taladros en (672,3817), Y=-14 px.
    # Prolongar ese eje hasta el plato, incluidos los dos ángulos de empuje.
    dx = 322-672
    centro = v(*side(322, 3817-dx*tan(radians(2)), (-14-dx*tan(radians(1.5)))*MM))
    giro = (App.Rotation(v(0,1,0), -degrees(ANGLE)) *
            App.Rotation(v(0,0,1), -1.5) * App.Rotation(v(0,1,0), -2))
    obj = doc.addObject("Part::Feature", "ConoMK52")
    obj.Label = "Cono MK Ø52 · envolvente según plano"
    obj.Shape = forma
    obj.Placement = App.Placement(centro, giro)
    doc.FuselajeEmpenaje.addObject(obj)
    if obj.ViewObject:
        obj.ViewObject.ShapeColor = (.78, .79, .81)
    assert forma.isValid() and len(forma.Solids) == 1
    assert obj.Shape.distToShape(doc.F1.Shape)[0] > 0
