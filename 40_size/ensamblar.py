"""Reconstruir las bases FreeCAD y el montaje que las enlaza (unidades: mm)."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import FreeCAD as App

HERE = Path(__file__).resolve().parent
MODULOS = (("FuselajeEmpenaje", "Fuselaje"), ("Ala", "Ala"), ("Mandos", "Mandos"),
           ("HerrajesF8", "Herrajes"), ("TrenEFLG330", "Tren"))
MASTER = "Curare_40.FCStd"


def construir(doc):
    import ala
    import cono
    import fuselaje
    import mandos
    import montaje
    import tren

    fuselaje.build(doc)
    cono.montar(doc)
    ala.build(doc)
    mandos.build(doc)
    montaje.montar_tornillos_alares(doc)
    tren.build(doc)  # instala también los carriles físicos en el fuselaje
    doc.recompute()
    if App.GuiUp:
        montaje.presentar(doc)


def piezas(doc):
    return {obj.Name: obj for obj in doc.Objects if obj.isDerivedFrom("Part::Feature")}


def copiar_grupo(base, grupo):
    # Los grupos de documento normales, dentro de App::Part, incorporan sus
    # miembros por segunda vez. Cada subgrupo se convierte en un contenedor 3D.
    nodo = base.addObject("App::Part", grupo.Name)
    nodo.Label = grupo.Label
    for fuente in grupo.Group:
        if fuente.isDerivedFrom("Part::Feature"):
            hijo = base.copyObject(fuente, False)
        else:
            hijo = copiar_grupo(base, fuente)
        nodo.addObject(hijo)
        if App.GuiUp:
            # La pose retraída y sus marcas se conmutan por grupo. Dejar
            # visibles sus hijos para que aparezcan al activar el contenedor.
            hijo.ViewObject.Visibility = (grupo.Name in ("TrenArriba", "CrucesArriba")
                                          or fuente.ViewObject.Visibility)
    return nodo


def vista(doc):
    if App.GuiUp:
        import FreeCADGui as Gui
        camara = Gui.getDocument(doc.Name).activeView()
        camara.setAnimationEnabled(False)
        camara.setCameraOrientation(App.Rotation(App.Vector(), App.Vector(0,0,1),
                                                 App.Vector(-1.2,1,1.25), "ZYX"))
        camara.fitAll()


def guardar_bases(origen, carpeta):
    piezas_origen = piezas(origen)
    for obj in piezas_origen.values():
        if obj.Shape.isNull() or not obj.Shape.isValid() or obj.Shape.Volume <= 0:
            raise ValueError(f"Sólido inválido: {obj.Name}")
    asignadas = set()
    master = App.newDocument("CurareMontado")
    master.Label = "Curare 40 · ensamblaje"
    # FreeCAD necesita una ruta de origen para crear enlaces relativos.
    provisional = carpeta/"Inicio.FCStd"
    master.saveAs(str(provisional))
    for grupo, nombre in MODULOS:
        base = App.newDocument(nombre)
        raiz = copiar_grupo(base, origen.getObject(grupo))
        base.recompute()
        for clave, obj in piezas(base).items():
            if clave in asignadas or clave not in piezas_origen:
                raise ValueError(f"Pieza duplicada o renombrada al copiar {nombre}: {clave}")
            asignadas.add(clave)
            original = piezas_origen[clave]
            if ((obj.Placement.Base-original.Placement.Base).Length > 1e-6 or
                    not obj.Placement.Rotation.isSame(original.Placement.Rotation, 1e-9) or
                    abs(obj.Shape.Volume - original.Shape.Volume) > .001):
                raise ValueError(f"La copia de {clave} cambió de posición o volumen")
        vista(base)
        base.saveAs(str(carpeta/(nombre + ".FCStd")))
        enlace = master.addObject("App::Link", nombre)
        enlace.LinkedObject = raiz
        enlace.Label = nombre
    if asignadas != piezas_origen.keys():
        raise ValueError(f"Piezas sin asignar: {piezas_origen.keys() - asignadas}")
    master.recompute()
    vista(master)
    master.saveAs(str(carpeta/MASTER))
    provisional.unlink()


def verificar(carpeta):
    """Abrir el maestro en frío y resolver los enlaces en su ubicación real."""
    import Part
    master = App.openDocument(str(carpeta/MASTER), True)
    inventario = {}
    def solidos_visibles(obj):
        if not obj.Visibility:
            return 0
        if obj.isDerivedFrom("Part::Feature"):
            return len(obj.Shape.Solids)
        return sum(solidos_visibles(hijo) for hijo in obj.Group)

    for nodo, nombre in MODULOS:
        enlace = master.getObject(nombre)
        base = enlace.LinkedObject.Document
        if Path(base.FileName).resolve() != carpeta/(nombre+".FCStd"):
            raise ValueError(f"Enlace fuera de la carpeta del ensamblaje: {nombre}")
        if not enlace.Placement.isIdentity() or "Invalid" in enlace.State:
            raise ValueError(f"Enlace desplazado o inválido: {nombre}")
        grupo = piezas(base)
        if not grupo or any(o.Shape.isNull() for o in grupo.values()):
            raise ValueError(f"Base incompleta: {nombre}")
        forma = Part.getShape(enlace)
        if enlace.LinkedObject.Name != nodo or forma.isNull():
            raise ValueError(f"El enlace no presenta la base {nombre}")
        if len(forma.Solids) != solidos_visibles(enlace.LinkedObject):
            raise ValueError(f"Piezas visibles omitidas o duplicadas en {nombre}")
        if nombre == "Tren":
            if (base.TrenArriba.Visibility or not base.TrenAbajo.Visibility
                    or not all(o.Visibility for o in base.TrenArriba.Group)):
                raise ValueError("Las poses del tren no están listas para conmutarse")
        inventario[nombre] = len(grupo)
    print("Bases enlazadas:", inventario, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=HERE/"modelo",
                        help="Carpeta nueva para el maestro y sus cinco bases")
    parser.add_argument("--verificar", action="store_true", help="Sólo reabrir el montaje")
    args = parser.parse_args()
    destino = args.salida.resolve()
    if not args.verificar and destino.exists():
        parser.error(f"La salida ya existe: {destino}. Usa --salida con una carpeta nueva.")
    if not App.GuiUp:
        from PySide6.QtWidgets import QApplication
        import FreeCADGui as Gui
        qt = QApplication.instance() or QApplication([])
        Gui.showMainWindow()
    anteriores = set(App.listDocuments())

    def cerrar():
        nuevos = [k for k in App.listDocuments() if k not in anteriores]
        for key in sorted(nuevos, key=lambda k: not any(o.TypeId == "App::Link"
                                                        for o in App.getDocument(k).Objects)):
            if key in App.listDocuments():
                App.closeDocument(key)

    try:
        if args.verificar:
            verificar(destino)
            return
        sys.path[:0] = [str(HERE/p) for p in ("ala", "fuselaje", "mandos", "tren")]
        destino.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=destino.parent) as tmp:
            carpeta = Path(tmp)/"bases"
            carpeta.mkdir()
            origen = App.newDocument("Construccion")
            construir(origen)
            guardar_bases(origen, carpeta)
            cerrar()
            # Cambiar de nombre antes de reabrir detecta rutas absolutas o rotas.
            traslado = Path(tmp)/"montaje"
            carpeta.rename(traslado)
            verificar(traslado)
            cerrar()
            traslado.rename(destino)
    finally:
        cerrar()


if __name__ == "__main__":
    main()
