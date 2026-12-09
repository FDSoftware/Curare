"""Generar el FCStd y verificar la integridad del archivo antes de publicarlo."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import FreeCAD as App


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "freecad" / "Curare_40.FCStd"


def piezas(doc):
    return [obj for obj in doc.Objects if obj.isDerivedFrom("Part::Feature")]


def montar_tornillos_alares(doc):
    """Dos tornillos independientes unen las lengüetas con el receptor F8."""
    import Part
    vec = App.Vector
    grupo = doc.addObject("App::DocumentObjectGroup", "HerrajesF8")
    grupo.Label = "Fijación desmontable del ala · 2 × M4"
    x = 308

    def cilindro(r, z, h):
        return Part.makeCylinder(r, h, vec(x, 0, z))

    # Cara inferior de la lengüeta: Z=-1. El cuadradillo se apoya en F8B a Z=18.
    arandela = cilindro(4.5, -1.8, .8).cut(cilindro(2.15, -2, 1.2))
    tornillo = cilindro(3.6, -4.6, 2.8).fuse(cilindro(2, -1.8, 25))
    tornillo = tornillo.cut(Part.makeBox(8, 1, 1.2, vec(x-4, -.5, -4.7)))
    tuerca = Part.makeBox(7, 7, 3.2, vec(x-3.5, -3.5, 18)).cut(cilindro(2, 17.5, 4))
    for nombre, etiqueta, forma in (
        ("TornilloM4", "Tornillo de nailon M4 × 25", tornillo),
        ("ArandelaM4", "Arandela Ø9 × 0,8", arandela),
        ("TuercaM4", "Tuerca cuadrada M4 · 7 × 7 × 3,2", tuerca),
    ):
        for mano, y in (("D",12),("I",-12)):
            obj = doc.addObject("Part::Feature", nombre+mano)
            obj.Label, obj.Shape = etiqueta+" · "+mano, forma
            obj.Placement = App.Placement(vec(0,y,0), App.Rotation())
            grupo.addObject(obj)
            if obj.ViewObject:
                obj.ViewObject.ShapeColor = (.87, .87, .82) if nombre == "TornilloM4" else (.47, .49, .50)


def presentar(doc):
    """Abrir con un panel revestido y el otro descubierto para ver los sistemas."""
    import FreeCADGui as Gui

    materiales = (
        (("Tubo",), (0.16, 0.17, 0.19)),
        (("Vaina", "Tuerca", "Arandela", "Tornillo"), (0.44, 0.49, 0.51)),
        (("Flap", "Aleron"), (0.91, 0.70, 0.36)),
        (("Piel",), (0.90, 0.79, 0.61)),
        (("CarrilTren",), (0.61, 0.40, 0.23)),
        (("Raiz", "ApoyoUnion", "Lengueta", "PuenteRetencion", "W4", "W15", "W16", "W17", "W18",
          "CajaTren"), (0.69, 0.47, 0.28)),
    )
    for obj in doc.Ala.Group + doc.SemialaD.Group + doc.SemialaI.Group:
        if obj.isDerivedFrom("Part::Feature"):
            color = next((rgb for prefijos, rgb in materiales
                          if obj.Name.startswith(prefijos)), (0.82, 0.66, 0.43))
            obj.ViewObject.ShapeColor = color
    for unidad in doc.Mandos.Group:
        for obj in unidad.Group:
            pieza = obj.Name.removeprefix(unidad.Name.removeprefix("Mando"))
            color = (0.56, 0.59, 0.63)   # herrajes y varilla
            if pieza.startswith(("Servo", "Orejas", "Conector")):
                color = (0.18, 0.22, 0.26)
            elif pieza.startswith(("Tapa", "Marco", "Tacos", "Horn")):
                color = (0.79, 0.61, 0.39)
            elif pieza.startswith("Mazo"):
                color = (0.81, 0.31, 0.09)
            obj.ViewObject.ShapeColor = color
    doc.PielSuperiorD.ViewObject.Visibility = False
    vista = Gui.activeDocument().activeView()
    vista.setAnimationEnabled(False)
    vista.setCameraOrientation(App.Rotation(App.Vector(), App.Vector(0, 0, 1),
                                           App.Vector(-1.2, 1.0, 1.25), "ZYX"))
    vista.fitAll()


def verificar(doc):
    doc.recompute()
    objetos = piezas(doc)
    if not objetos:
        raise ValueError("El ensamblaje no contiene geometría")
    for obj in objetos:
        if obj.Shape.isNull() or not obj.Shape.isValid() or obj.Shape.Volume <= 0 or "Invalid" in obj.State:
            raise ValueError(f"Geometría inválida: {obj.Name} ({obj.Label})")
    return {obj.Name: obj.Label for obj in objetos}


def guardar(doc, destino):
    control = verificar(doc)
    with TemporaryDirectory(dir=destino.parent) as trabajo:
        candidato = Path(trabajo) / destino.name
        doc.saveAs(str(candidato))
        with ZipFile(candidato) as archivo:
            if archivo.testzip() is not None:
                raise ValueError("El FCStd contiene datos dañados")
            contenido = ET.fromstring(archivo.read("Document.xml"))
            entradas = set(archivo.namelist())
            for nombre, etiqueta in control.items():
                item = contenido.find(f"./ObjectData/Object[@name='{nombre}']/Properties")
                referencia = item.find("Property[@name='Shape']/Part")
                if (item.find("Property[@name='Label']/String").get("value") != etiqueta
                        or referencia.get("file") not in entradas):
                    raise ValueError(f"Pieza no guardada: {nombre}")
        os.replace(candidato, destino)
    return len(control)


def guardar_fuselaje(avion, destino):
    """Copiar el grupo verificado, incluidos los soportes del tren."""
    doc = App.newDocument("FuselajeCurare40")
    try:
        doc.Label = "Curare 40 · fuselaje y empenaje"
        grupo = doc.copyObject(avion.FuselajeEmpenaje, True)
        if {o.Name for o in grupo.Group} != {o.Name for o in avion.FuselajeEmpenaje.Group}:
            raise ValueError("Faltan piezas al copiar el fuselaje")
        if App.GuiUp:
            import FreeCADGui as Gui
            doc.recompute()
            grupo.ViewObject.Visibility = True
            for obj in (doc.LateralD, doc.RefuerzoD, doc.Cabina):
                obj.ViewObject.Visibility = False
            vista = Gui.activeDocument().activeView()
            vista.viewAxonometric()
            vista.fitAll()
        return guardar(doc, destino)
    finally:
        App.closeDocument(doc.Name)


def generar(destino=DEFAULT_OUTPUT, destino_fuselaje=None):
    import importlib

    destino = Path(destino).resolve()
    if destino_fuselaje is not None:
        destino_fuselaje = Path(destino_fuselaje).resolve()
        if destino_fuselaje == destino:
            raise ValueError("La salida del fuselaje debe ser distinta del avión")
    doc = App.newDocument("Curare40")
    doc.Label = "Curare 40 · ensamblaje"
    try:
        for nombre in ("fuselaje", "ala", "mandos"):
            sys.path.insert(0, str(ROOT / nombre))
            try:
                modulo = importlib.import_module(nombre)
                previas = {obj.Name for obj in doc.Objects}
                modulo.build(doc)
                if not any(obj.Name not in previas for obj in piezas(doc)):
                    raise ValueError(f"{nombre} no añadió piezas")
            finally:
                sys.path.remove(str(ROOT / nombre))
        montar_tornillos_alares(doc)
        sys.path.insert(0, str(ROOT / "tren"))
        try:
            import tren
            tren.build(doc)
        finally:
            sys.path.pop(0)
        if App.GuiUp:
            doc.recompute()
            presentar(doc)
        cantidad = guardar(doc, destino)
        if destino_fuselaje is not None:
            n = guardar_fuselaje(doc, destino_fuselaje)
            print(f"Fuselaje guardado y comprobado: {n} objetos geométricos.")
        return cantidad
    finally:
        if doc and doc in App.listDocuments().values():
            App.closeDocument(doc.Name)


if __name__ == "__main__":
    # En consola autónoma se inicia Qt para conservar colores y cámaras en el FCStd.
    if not App.GuiUp:
        from PySide6.QtWidgets import QApplication
        import FreeCADGui
        qt = QApplication.instance() or QApplication([])
        FreeCADGui.showMainWindow()
    cantidad = generar(*sys.argv[1:])
    print(f"FCStd guardado y comprobado: {cantidad} objetos geométricos.")
