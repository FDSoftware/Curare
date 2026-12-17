"""Herrajes F8 y presentación de los módulos Curare 40."""
import FreeCAD as App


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
    """Asignar los materiales del ala y sus mandos; ambas cubiertas visibles."""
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
    doc.PielSuperiorD.ViewObject.Visibility = True
