"""Montar los perfiles del Hybrid en FreeCAD. X hacia la cola, Y transversal."""
import csv
import math
from pathlib import Path
import sys
from xml.etree import ElementTree

import FreeCAD as App
import Part


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from trazados import contorno
from ala.perfiles import perfiles_ala

V = App.Vector

# Extremos de las líneas de la cara interior W3…W13 en la planta de la hoja 1,
# coordenada vertical en puntos PDF (transformación de página ya aplicada).
ESTACIONES = [
    (1215.25, 412.47), (1191.82, 422.16), (1168.38, 431.85),
    (1144.95, 441.54), (1121.52, 451.23), (1098.08, 460.92),
    (1074.64, 470.61), (1051.21, 480.30), (1027.77, 489.99),
    (1004.34, 499.68), (980.90, 509.38),
]


# Hoja 1, vista frontal de montaje: un intradós sobre la mesa, el opuesto
# levantado 75 mm EN W13, no en el extremo redondeado del taco. Restituir
# primero la línea media del panel apoyado, que baja por el afinamiento.
ALZADA_MESA = 75
DISTANCIA_W13 = 788.5  # canto exterior: 36,5 + 10 × 75 + 2
GIRO_PANEL = math.degrees(math.asin(ALZADA_MESA / DISTANCIA_W13)) / 2
PENDIENTE_EJE_EN_MESA = 26.22469 / 2228.81764  # Δ vertical / Δ transversal en el trazo


def costillas(doc):
    from ala.union import perforar
    perfiles = perfiles_ala()
    path = ElementTree.parse(HERE / "W3.svg").find("{*}path")
    perfiles["W3"] = Part.Face(contorno(path, lambda x, y: V(x-1, 0, 25.012-y)))
    filas = []
    for mano, signo in (("I", -1), ("D", 1)):
        grupo = doc.addObject("App::Part", f"Semiala{mano}")
        grupo.Label = f"Semiala {mano}"
        grupo.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), signo * GIRO_PANEL))
        for i, (delante, _) in enumerate(ESTACIONES):
            nombre = f"W{i+3}"
            perfil = perfiles[nombre]
            caja = perfil.optimalBoundingBox(False)
            y = 36.5 + 75 * i
            x = (ESTACIONES[0][0] - delante) * 25.4 / 72
            pieza = perfil.extrude(V(0, signo * 2, 0))
            pieza.translate(V(x, signo*y, -(y+1)*PENDIENTE_EJE_EN_MESA))
            if i <= 4:
                pieza = perforar(pieza, grupo.Placement)
            assert pieza.isValid() and len(pieza.Solids) == 1
            objeto = grupo.newObject("Part::Feature", nombre + mano)
            objeto.Shape = pieza
            objeto.Label = f"{nombre} {mano} · balsa 2 mm"
            if mano == "D":
                filas.append((nombre, 2, 2, f"{caja.XLength:.2f}", f"{caja.ZLength:.2f}",
                              f"{y+1:.1f}", "6 (perfil); 1 (estación)"))
    doc.recompute()
    return filas


def iniciar_gui():
    # Sin proveedores de vista el FCStd puede abrirse con los grupos ocultos.
    from PySide6.QtWidgets import QApplication
    import FreeCADGui as Gui
    qt = QApplication.instance() or QApplication([])
    if not App.GuiUp:
        Gui.showMainWindow()
    return qt


def guardar(doc, salida):
    import FreeCADGui as Gui
    doc.recompute()
    Gui.updateGui()
    vista = Gui.activeDocument().activeView()
    # Orientar sin animación: el guardado ocurre antes del bucle de eventos.
    orientacion = App.Rotation(V(0, 1, 0), V(0, 0, 1), V(1, 0.75, 0.8), "ZXY")
    eje = orientacion.Axis
    vista.setCamera("#Inventor V2.1 ascii\nOrthographicCamera { "
                    f"orientation {eje.x} {eje.y} {eje.z} {orientacion.Angle} }}")
    vista.fitAll()
    Gui.updateGui()
    doc.saveAs(str(salida))
    App.closeDocument(doc.Name)


def generar(salida, tabla=None):
    from ala import fijacion
    from ala.union import identificar, piezas
    qt = iniciar_gui()
    doc = App.newDocument("Curare60Hybrid")
    filas = costillas(doc)
    grupos = ("Desmontables", "Guias", "FijacionAla", "ReceptorF8", "HerrajesF8")
    for nombre, partes in zip(grupos, piezas(doc.W7D.Shape)+fijacion.piezas()):
        conjunto = doc.addObject("App::DocumentObjectGroup", nombre)
        for n, solido in partes.items():
            obj = conjunto.newObject("Part::Feature", n)
            obj.Shape = solido
            identificar(obj, n)
            fijacion.identificar(obj, n)
            obj.ViewObject.ShapeColor = (.15, .18, .2) if n.startswith("Carbono") else (.28, .68, .7)
            if n.startswith("RefuerzoW"):
                obj.ViewObject.ShapeColor = (.71, .36, .15)
            if n.startswith("Epoxi"):
                obj.ViewObject.ShapeColor = (.94, .77, .22)
            if n.startswith("Vaina"):
                obj.ViewObject.Transparency = 55
            if nombre in fijacion.COLORES:
                obj.ViewObject.ShapeColor = tuple(c/255 for c in bytes.fromhex(fijacion.COLORES[nombre]))
            obj.ViewObject.show()
    for grupo in (doc.SemialaI, doc.SemialaD):
        grupo.ViewObject.show()
        for pieza in grupo.Group:
            pieza.ViewObject.show()
    guardar(doc, salida)
    prueba = App.openDocument(str(salida))
    assert len(prueba.SemialaI.Group) == len(prueba.SemialaD.Group) == 11
    assert len(prueba.HerrajesF8.Group) == 6
    for i in range(3, 14):
        izquierda, derecha = (prueba.getObject(f"W{i}{m}") for m in "ID")
        assert abs(izquierda.Shape.Volume - derecha.Shape.Volume) < 1e-5
        for obj in (izquierda, derecha):
            assert obj.Shape.isValid() and len(obj.Shape.Solids) == 1
            assert obj.ViewObject.Visibility
    assert prueba.SemialaI.ViewObject.Visibility and prueba.SemialaD.ViewObject.Visibility
    assert abs(prueba.SemialaD.Placement.Rotation.Angle - math.radians(GIRO_PANEL)) < 1e-6
    App.closeDocument(prueba.Name)
    if tabla:
        with tabla.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(("costilla","cantidad_total","espesor_mm","largo_perfil_mm",
                        "alto_perfil_mm","estacion_centro_panel_mm","hoja"))
            w.writerows(filas)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("salida", type=Path)
    cli.add_argument("--tabla", type=Path, help="Guardar también las medidas de corte")
    args = cli.parse_args()
    generar(args.salida.resolve(), args.tabla)
