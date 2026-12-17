"""Diagnóstico antes/después de juntas del fuselaje en secciones transversales.

Ejecutar dentro del Python de FreeCAD:
    freecadcmd verificar_proa.py ANTES.FCStd DESPUES.FCStd

No considera defectos los huecos interiores de motor/tren/cabina ni los
alivios locales de NBD3: mide contacto entre piezas nominalmente contiguas.
Las estaciones u se expresan en píxeles del plano MK (150 dpi) y se
transforman al eje longitudinal inclinado del modelo.
"""
import argparse
import math
from pathlib import Path

import FreeCAD as App
import Part

MM = 25.4 / 150
ANGLE = math.radians(1)
LONGITUDINAL = App.Vector(math.cos(ANGLE), 0, math.sin(ANGLE))

# Sólo pares con junta estructural esperada. NBD1/NBD2 se unen en una cara
# terminal y por eso se mide con BRep completo, no como perfil coplanar.
SECTION_JOINTS = (
    ("NBU", "LateralI", (375, 400, 450, 500, 550, 600, 650, 750, 860)),
    ("NBU", "LateralD", (375, 400, 450, 500, 550, 600, 650, 750, 860)),
    ("LateralI", "NBD1", (400, 600, 860, 900, 915, 925, 930, 935, 940, 942)),
    ("LateralD", "NBD1", (400, 600, 860, 900, 915, 925, 930, 935, 940, 942)),
    ("Cabina", "LateralI", (875, 900, 925, 1200, 1500, 1728, 1743)),
    ("Cabina", "LateralD", (875, 900, 925, 1200, 1500, 1728, 1743)),
    ("NBD2I", "NBD3", (1728,)),
    ("NBD2D", "NBD3", (1728,)),
)
GLOBAL_JOINTS = (
    ("NBU", "F1"), ("NBD1", "F1"),
    ("LateralI", "F1"), ("LateralD", "F1"),
    ("LateralI", "NBD1"), ("LateralD", "NBD1"),
    ("NBD1", "NBD2I"), ("NBD1", "NBD2D"),
    ("NBD2I", "NBD3"), ("NBD2D", "NBD3"),
    ("NBU", "LateralI"), ("NBU", "LateralD"),
    ("Cabina", "LateralI"), ("Cabina", "LateralD"),
)


def cross_section(shape, u):
    """Une las curvas de una estación perpendicular al eje longitudinal."""
    offset = (u - 1768) * MM
    curves = shape.slice(LONGITUDINAL, offset)
    if not curves:
        curves = shape.slice(LONGITUDINAL, offset+.001) or shape.slice(LONGITUDINAL, offset-.001)
    return Part.makeCompound(curves) if curves else Part.Shape()


def face_contact_area(first, second):
    # OCC puede devolver un Shape vacío al hacer common entre dos sólidos que
    # sólo comparten caras. Intersectar las caras individualmente sí devuelve
    # los parches. El resultado es suma de parches; la cifra puede depender de
    # cómo se partieron las caras en el FCStd, por eso también se guardan los
    # perfiles de sección como medida longitudinal reproducible.
    total = 0.0
    for face_a in first.Faces:
        for face_b in second.Faces:
            if not face_a.BoundBox.intersect(face_b.BoundBox):
                continue
            patch = face_a.common(face_b)
            if not patch.isNull():
                total += patch.Area
    return total


def analyze(path):
    doc = App.openDocument(str(path))
    try:
        objects = {name: doc.getObject(name)
                   for pair in GLOBAL_JOINTS for name in pair}
        missing = sorted(name for name, obj in objects.items() if obj is None)
        if missing:
            raise ValueError(f"{path}: faltan piezas requeridas: {', '.join(missing)}")
        metrics = {}
        print(f"\nMODELO\t{path}")
        print("TIPO\tJUNTA\tESTACION_U\tCONTACTO_MM\tSEPARACION_MM\tAREA_CARA_MM2")
        for a, b, stations in SECTION_JOINTS:
            for u in stations:
                profile_a = cross_section(objects[a].Shape, u)
                profile_b = cross_section(objects[b].Shape, u)
                if profile_a.isNull() or profile_b.isNull():
                    length, separation = 0.0, float("nan")
                else:
                    length = profile_a.common(profile_b).Length
                    try:
                        separation = profile_a.distToShape(profile_b)[0]
                    except RuntimeError:
                        separation = float("nan")
                metrics[("section-contact", a, b, u)] = length
                metrics[("section-gap", a, b, u)] = separation
                gap_text = f"{separation:.3f}" if math.isfinite(separation) else "n/a"
                print(f"SECCION\t{a}/{b}\t{u}\t{length:.3f}\t{gap_text}\t")
        for a, b in GLOBAL_JOINTS:
            area = face_contact_area(objects[a].Shape, objects[b].Shape)
            distance = objects[a].Shape.distToShape(objects[b].Shape)[0]
            metrics[("global", a, b)] = area
            print(f"GLOBAL\t{a}/{b}\t-\t\t{distance:.3f}\t{area:.3f}")
        spinner = doc.getObject("ConoMK52")
        front_former = doc.getObject("F1")
        if spinner and front_former:
            clearance = spinner.Shape.distToShape(front_former.Shape)[0]
            if clearance <= 0:
                raise ValueError("El cono invade o toca F1")
            print(f"FUNCIONAL\tConoMK52/F1\tseparación intencional="
                  f"{clearance:.3f} mm; no cerrar esta luz")
        return metrics
    finally:
        App.closeDocument(doc.Name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("antes", type=Path, help="FCStd de referencia")
    parser.add_argument("despues", type=Path, help="FCStd candidato")
    args = parser.parse_args()
    before = analyze(args.antes.resolve())
    after = analyze(args.despues.resolve())
    print("\nCOMPARACION\tCLAVE\tANTES\tDESPUES\tDELTA\tAVISO")
    for key, old in before.items():
        new = after[key]
        if not math.isfinite(old) or not math.isfinite(new):
            old_text = f"{old:.3f}" if math.isfinite(old) else "n/a"
            new_text = f"{new:.3f}" if math.isfinite(new) else "n/a"
            print(f"CAMBIO\t{key}\t{old_text}\t{new_text}\tn/a\t")
            continue
        delta = new - old
        warning = ""
        if key[0] == "section-gap" and new > max(old + 0.5, 0.5):
            warning = "ABERTURA NUEVA/AUMENTADA; revisar sección"
        elif key[0] == "section-contact" and old > 0.1 and new <= 0.1:
            warning = "CONTACTO PERDIDO; revisar corte y tolerancia"
        elif key[0] == "global" and old > 0.1 and new <= 0.1:
            warning = "CONTACTO GLOBAL PERDIDO"
        print(f"CAMBIO\t{key}\t{old:.3f}\t{new:.3f}\t{delta:+.3f}\t{warning}")
    for mano in "ID":
        for a, b, estaciones in (("Lateral"+mano, "NBD1", (930, 935, 940)),
                                  ("NBU", "Lateral"+mano, (375, 400, 450, 500, 550, 600, 650))):
            for u in estaciones:
                gap = after[("section-gap", a, b, u)]
                if not math.isfinite(gap) or gap >= .05:
                    raise ValueError(f"Junta abierta: {a}/{b}, u={u}, {gap:.3f} mm")


if __name__ == "__main__":
    main()
