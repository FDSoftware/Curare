"""Peak Model 46AX/55AX antivibratoria. Envolvente condicional, no plantilla de taladro."""
import Part

from motor.ax55 import C, V, X

# Anuncio: ancho, alto, luz, paso de prensores, patrón en el cortafuegos.
ANCHO, ALTO, LUZ = 60, 50, 34
PASO, PATRON = 37, (30, 40)
# Hipótesis de presentación, a medir en el soporte real comprimido.
CALCE = 7
CENTRO_Z = 3
ESPESOR_BASE = 8


def piezas(plato, f1):
    """Mantener el plato de hélice y apoyar el dorso sobre la cara anterior de F1."""
    frente = f1.copy()
    frente.Placement = plato.inverse()*frente.Placement
    fondo = frente.optimalBoundingBox(False).XMin-ESPESOR_BASE
    base = Part.makeBox(ESPESOR_BASE, ANCHO, ALTO, V(fondo, -ANCHO/2, CENTRO_Z-ALTO/2))
    base = base.makeFillet(10, [e for e in base.Edges if e.BoundBox.XLength > 7])
    for y in (-PATRON[0]/2, PATRON[0]/2):
        for z in (-PATRON[1]/2, PATRON[1]/2):
            # Diámetro ilustrativo; no perforar F1 a partir de esta envolvente.
            base = base.cut(Part.makeCylinder(2, ESPESOR_BASE+2, V(fondo-1, y, CENTRO_Z+z), X))
    partes = {"BaseBancada": base}
    for lado, signo in (("Sup", -1), ("Inf", 1)):
        y = signo*(ANCHO+LUZ)/4
        ancho = (ANCHO-LUZ)/2
        brazo = Part.makeBox(fondo-38.4, ancho, 12, V(38.4, y-ancho/2, -CALCE-12))
        partes["CalceBancada"+lado] = Part.makeBox(30, 10, CALCE, V(C-15, y-5, -CALCE))
        prensa = Part.makeBox(44, 10, 5, V(C-22, y-5, 6))
        for nombre, x in (("Del", C-PASO/2), ("Tras", C+PASO/2)):
            taladro = Part.makeCylinder(1.6, 34, V(x, y, -21))
            brazo = brazo.cut(taladro)
            prensa = prensa.cut(taladro)
            vastago = Part.makeCylinder(1.5, 27, V(x, y, -16))
            partes["PernoBancada"+lado+nombre] = vastago.fuse(Part.makeCylinder(3, 2.5, V(x, y, 11)))
        partes["Bancada"+lado] = brazo
        partes["PrensaBancada"+lado] = prensa
    for forma in partes.values():
        forma.Placement = plato*forma.Placement
    return partes


def verificar(p, plato):
    def contacto(a, b):
        comunes = Part.makeCompound(p[a].Faces).common(Part.makeCompound(p[b].Faces))
        assert comunes.Area > 100, (a, b, comunes.Area)

    contacto("BaseBancada", "F1a")
    base = p["BaseBancada"].copy()
    base.Placement = plato.inverse()*base.Placement
    caja = base.optimalBoundingBox(False)
    assert abs(caja.YLength-ANCHO) < .001 and abs(caja.ZLength-ALTO) < .001
    for lado in ("Sup", "Inf"):
        brazo = "Bancada"+lado
        contacto(brazo, "BaseBancada")
        contacto(brazo, "CalceBancada"+lado)
        contacto("CalceBancada"+lado, "AX55_motor")
        contacto("PrensaBancada"+lado, "AX55_motor")
        assert p[brazo].distToShape(p["AX55_motor"])[0] > .3
    assert abs(p["BancadaSup"].distToShape(p["BancadaInf"])[0]-LUZ) < .001
    for y in (-PATRON[0]/2, PATRON[0]/2):
        for z in (-PATRON[1]/2, PATRON[1]/2):
            punto = V(caja.XMax, y, CENTRO_Z+z)
            eje = Part.makeLine(punto-X*10, punto+X*7)
            assert base.common(eje).Length < .001
            eje.Placement = plato*eje.Placement
            for nombre in ("F1a", "F1b"):
                assert abs(p[nombre].common(eje).Length-3) < .001, nombre
