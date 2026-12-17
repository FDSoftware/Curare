"""Costillas W4…W13 a partir de los contornos de la hoja 6."""
from pathlib import Path
import sys
from xml.etree import ElementTree

import FreeCAD as App
import Part


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from trazados import contorno


def perfiles_ala():
    """Return W4…W13 as Part.Faces in XZ (front x=0, chord midline z=0)."""
    root = ElementTree.parse(HERE / "perfiles.svg").getroot()
    profiles = {}
    for group in root.findall("{*}g"):
        name = group.get("id")
        path = group.find("{*}path")
        # SVG crece hacia abajo; el alojamiento del tren debe abrir al intradós.
        # La traslación del grupo en el SVG sólo distribuye las piezas en papel.
        wire = contorno(path, lambda x, y: App.Vector(x, 0, -y))
        face = Part.Face(wire)
        if not face.isValid() or face.Area <= 0:
            raise ValueError(f"Invalid wing profile {name}")
        if name in ("W5", "W6") and face.CenterOfMass.z <= 0.1:
            raise ValueError(f"{name}: el rebaje del tren no está en el intradós")
        profiles[name] = face
    expected = {f"W{i}" for i in range(4, 14)}
    if profiles.keys() != expected:
        raise ValueError(f"Expected {sorted(expected)}, got {sorted(profiles)}")
    return profiles
