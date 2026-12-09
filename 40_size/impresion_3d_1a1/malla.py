"""Exportación STL validada para sólidos locales de Curare (coordenadas en mm)."""

import os
import struct
import tempfile

import Mesh
import MeshPart


# La deflexión lineal limita el error de cuerda en superficies curvas; 0,10 mm
# al validar la caja permite dos veces esa deflexión más redondeo OCCT/STL.
DEFLEXION_LINEAL_MM = 0.05
DEFLEXION_ANGULAR_RAD = 0.15
TOLERANCIA_CAJA_MM = 0.10


def _binary_stl(path):
    with open(path, "rb") as stl:
        header = stl.read(84)
        if len(header) != 84:
            raise ValueError("STL incompleto")
        count = struct.unpack("<I", header[80:84])[0]
        if os.path.getsize(path) != 84 + 50 * count:
            raise ValueError("MeshPart no generó un STL binario válido")
        return count


def _check_bounds(shape, mesh):
    brep = shape.optimalBoundingBox(False)
    stl = mesh.BoundBox
    for axis in ("X", "Y", "Z"):
        lo, hi = getattr(brep, axis + "Min"), getattr(brep, axis + "Max")
        mlo, mhi = getattr(stl, axis + "Min"), getattr(stl, axis + "Max")
        if abs(lo - mlo) > TOLERANCIA_CAJA_MM or abs(hi - mhi) > TOLERANCIA_CAJA_MM:
            raise ValueError(
                "Escala/límites STL fuera de tolerancia en %s: "
                "BRep %.6f..%.6f mm, STL %.6f..%.6f mm"
                % (axis, lo, hi, mlo, mhi)
            )


def guardar(shape, path):
    """Escribe STL binario 1:1 mm; retorna triángulos y rechaza malla inválida."""
    if shape is None or shape.isNull() or not shape.isValid() or shape.Volume <= 0:
        raise ValueError("Se requiere un sólido BRep local válido y no vacío")
    solids = shape.Solids
    if len(solids) != 1 or not solids[0].isValid():
        raise ValueError("Se requiere un único sólido cerrado")
    path = os.path.abspath(os.fspath(path))
    mesh = MeshPart.meshFromShape(
        Shape=shape,
        LinearDeflection=DEFLEXION_LINEAL_MM,
        AngularDeflection=DEFLEXION_ANGULAR_RAD,
        Relative=False,
    )
    if mesh.CountFacets == 0:
        raise ValueError("MeshPart produjo una malla vacía")
    fd, temporary = tempfile.mkstemp(prefix=".malla-", suffix=".stl", dir=os.path.dirname(path))
    os.close(fd)
    try:
        mesh.write(temporary, "STL")
        count = _binary_stl(temporary)
        reopened = Mesh.Mesh(temporary)
        if reopened.CountFacets != count or not reopened.isSolid():
            raise ValueError("El STL reabierto no es un sólido cerrado")
        if reopened.hasNonManifolds():
            raise ValueError("El STL reabierto contiene aristas no-manifold")
        _check_bounds(shape, reopened)
        os.replace(temporary, path)
        return count
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
