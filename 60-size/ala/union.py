"""Junta extraíble. Coordenadas de ala nivelada: los tubos no siguen el diedro."""
import math
from pathlib import Path
from xml.etree import ElementTree as ET

import FreeCAD as App
import Part

from ala.generar import GIRO_PANEL, ESTACIONES, PENDIENTE_EJE_EN_MESA
from ala import montaje

V = App.Vector
Y = V(0, 1, 0)
# X, Ø exterior/interior del tubo, Ø exterior de la vaina.
TUBOS = ((65, 12, 10, 14), (174, 8, 6, 10))
ALTURA = 5
SEMILARGO = 342
FONDO = SEMILARGO + .5
GIRO = App.Placement(V(), App.Rotation(V(1, 0, 0), GIRO_PANEL))
REFORZADAS = (3, 4, 7)
ESPESOR_RAIZ = 3
ESPESOR_REFUERZO = 1.5
MATERIAL_VAINA = "Fibra de vidrio / epoxi"
RAIZ = [(38, -12), (73, -23.4), (82, -23.4), (94, -17), (143, -17), (210, -10),
        (210, 10), (143, 17), (94, 17), (82, 23.4), (73, 23.4), (38, 12)]


def _cil(x, y, radio, largo):
    return Part.makeCylinder(radio, largo, V(x, y, ALTURA), Y)


def _centro(y):
    return (ALTURA-y*math.sin(math.radians(GIRO_PANEL)))/math.cos(math.radians(GIRO_PANEL))


def perforar(perfil, giro):
    # Transformar el útil, no la costilla: ambos pasos quedan paralelos a Y
    # al presentar el diedro, también en los refuerzos interiores.
    cantos = Part.makeCompound(sorted(perfil.Faces, key=lambda f: -f.Area)[2:])
    for x, _, _, de in TUBOS:
        corte = _cil(x, -FONDO, de/2+.15, 2*FONDO)
        corte.Placement = giro.inverse()*corte.Placement
        assert len(perfil.common(corte).Solids) == 1
        assert cantos.distToShape(corte)[0] > 1.5
        perfil = perfil.cut(corte)
    assert len(perfil.Solids) == 1 and perfil.isValid()
    return perfil


def _guia():
    # Dos casquillos unidos por un nervio plano: imprimir sobre la cara XZ.
    # Nervio bajo el anclaje M3, independiente de la altura de los ejes.
    guia = Part.makeBox(TUBOS[1][0]-TUBOS[0][0], 6, 6, V(TUBOS[0][0], 3, -1))
    for x, _, _, d in TUBOS:
        guia = guia.fuse(_cil(x, 3, d/2+2.5, 6)).cut(_cil(x, 2, d/2+.15, 8))
    return guia.removeSplitter()


def _placa(i):
    # Coordenadas del panel antes del diedro, a la altura de las muescas
    # de los largueros. Una placa cubre los dos pasos de cada costilla.
    alto, bajo = (12.70, 10.93)[i], -13.58
    frente = (55.5, 48)[i]  # El soporte del tetón de W3 termina en X = 55.
    return [(frente, bajo+4), (61, bajo), (182, bajo), (192, bajo+4),
            (192, alto-4), (182, alto), (61, alto), (frente, alto-4)]


def _placa_w7(w7):
    # Copiar la cara interior. Por fuera, la placa chocaría con el tope.
    cara = min(sorted(w7.Faces, key=lambda f: -f.Area)[:2], key=lambda f: f.CenterOfMass.y)
    placa = Part.Face(cara.OuterWire).extrude(-Y*ESPESOR_REFUERZO)
    placa = placa.common(Part.makeBox(145, 410, 100, V(45, 0, -45)))
    listones = montaje.panel("D")
    for n in ("LargueroSupD", "LargueroInfD", "PlacaTrenD"):
        placa = placa.cut(listones[n])
    return placa


def _reforzar(panel, w7):
    for w in range(3, 8):
        i = w-3
        y = 36.5 + 75*i
        inicio = y-ESPESOR_REFUERZO if w in REFORZADAS else y
        if w in REFORZADAS:
            if w == 7:
                placa = _placa_w7(w7)
            else:
                puntos = [V(x, inicio, z) for x, z in _placa(i)]
                placa = Part.Face(Part.makePolygon(puntos+puntos[:1])).extrude(Y*ESPESOR_REFUERZO)
            placa = perforar(placa, GIRO)
            placa.Placement = GIRO * placa.Placement
            panel[f"RefuerzoW{w}"] = placa
        # Limitar el anillo coaxial a las dos caras inclinadas de la madera.
        tramo = Part.makeBox(150, y+2-inicio, 80, V(45, inicio, -40))
        tramo.Placement = GIRO * tramo.Placement
        for x, d, _, de in TUBOS:
            anillo = _cil(x, 0, de/2+.15, FONDO).cut(_cil(x, -1, de/2, FONDO+2))
            panel[f"EpoxiW{w}V{d}"] = anillo.common(tramo)


def identificar(obj, nombre):
    """Material y cotas de la unión en los dos documentos de FreeCAD."""
    if nombre.startswith("Carbono"):
        _, d, di, _ = next(t for t in TUBOS if nombre == f"Carbono{t[1]}")
        obj.Label = f"{nombre} · Ø{d}/{di} × {2*SEMILARGO} mm"
        material = "Fibra de carbono"
    elif nombre.startswith("Vaina"):
        _, d, _, de = next(t for t in TUBOS if nombre == f"Vaina{t[1]}{nombre[-1]}")
        obj.Label = f"{nombre} · Ø{de}/{d+.2:g} × {FONDO:g} mm · {MATERIAL_VAINA}"
        material = MATERIAL_VAINA
    elif nombre.startswith("RefuerzoW"):
        material = "Contrachapado de abedul"
        obj.Label = f"{nombre} · {material} {ESPESOR_REFUERZO:g} mm"
    elif nombre.startswith("Epoxi"):
        material = "Epoxi de unión"
    else:
        return
    obj.addProperty("App::PropertyString", "MaterialPropuesto", "Union")
    obj.MaterialPropuesto = material


def piezas(w7):
    """Elementos por mano y elementos que se retiran para separar las raíces."""
    extraibles, panel = {}, {}
    pts = [V(x, 0, z) for x, z in RAIZ]
    raiz = Part.Face(Part.makePolygon(pts+pts[:1])).extrude(Y*ESPESOR_RAIZ)
    panel["GuiaDoble"] = _guia()
    for x, d, interior, vaina in TUBOS:
        tubo = _cil(x, -SEMILARGO, d/2, 2*SEMILARGO)
        extraibles[f"Carbono{d}"] = tubo.cut(_cil(x, -SEMILARGO-1, interior/2, 2*SEMILARGO+2))
        raiz = raiz.cut(_cil(x, -1, vaina/2+.15, 5))
        panel[f"Vaina{d}"] = _cil(x, 0, vaina/2, FONDO).cut(_cil(x, -1, d/2+.10, FONDO+2))
        panel[f"Tope{d}"] = _cil(x, FONDO-2, vaina/2+1.5, 4).cut(
            _cil(x, FONDO-3, vaina/2+.15, 3))
    panel["Raiz"] = raiz
    _reforzar(panel, w7)

    # Retención por arriba, sin roscar ni apretar el carbono. Dos tornillos
    # accesibles con el ala fuera del fuselaje, independientes de los dos M4.
    puente = Part.makeBox(16, 52, 2.5, V(125, -26, 17))
    apoyo = Part.makeBox(16, 27, 10, V(125, 3, 7))
    # Inserto M3 enrasado por arriba; rosca simplificada a diámetro nominal.
    asiento = Part.makeCylinder(2.5, 8, V(133, 18, 9))
    paso = Part.makeCylinder(1.5, 12, V(133, 18, 6))
    panel["InsertoM3"] = asiento.cut(paso)
    panel["Anclaje"] = apoyo.cut(asiento).cut(paso)
    for mano, s in (("D", 1), ("I", -1)):
        puente = puente.cut(Part.makeCylinder(1.65, 5, V(133, 18*s, 16)))
        espiga = Part.makeCylinder(1.5, 12, V(133, 18*s, 7.5))
        extraibles["TornilloM3"+mano] = espiga.fuse(Part.makeCylinder(3, 2, V(133, 18*s, 19.5)))
    extraibles["PuenteRetencion"] = puente
    return extraibles, {k+lado: p if lado == "D" else p.mirror(V(), Y)
                        for lado in "DI" for k, p in panel.items()}


def plantillas(destino, partes):
    """Una copia de cada perfil adaptado (duplicar para las dos manos)."""
    aqui = Path(__file__).parent
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="290mm", height="305mm",
                     viewBox="0 0 290 305", fill="none", stroke="black", **{"stroke-width":".1"})
    perfiles = ET.parse(aqui/"perfiles.svg")
    for i in range(5):
        nombre = f"W{i+3}"
        traslado = f"translate(3 {27+50*i})" if i else "translate(2 0)"
        g = ET.SubElement(svg, "g", id=nombre, transform=traslado)
        ruta = (perfiles.find(f"{{*}}g[@id='{nombre}']/{{*}}path") if i else
                ET.parse(aqui/"W3.svg").find("{*}path"))
        ET.SubElement(g, "path", d=ruta.get("d"))
        # Pilotos Ø2 en el plano medio. Acabar a diámetro con el diedro presentado.
        y = 37.5+i*75
        x0 = (ESTACIONES[0][0]-ESTACIONES[i][0])*25.4/72 if i else -1
        z = _centro(y)+y*PENDIENTE_EJE_EN_MESA
        for x, _, _, _ in TUBOS:
            ET.SubElement(g, "circle", cx=f"{x-x0:.5f}", cy=f"{(0 if i else 25.012)-z:.5f}", r="1")
    g = ET.SubElement(svg, "g", id="Raiz", transform="translate(-35 277)")
    ET.SubElement(g, "polygon", points=" ".join(f"{x},{-z}" for x, z in RAIZ))
    for x, _, _, d in TUBOS:
        ET.SubElement(g, "circle", cx=str(x), cy=str(-ALTURA), r=str(d/2+.15))
    ET.indent(svg)
    ET.ElementTree(svg).write(destino/"perfiles_union.svg", encoding="utf-8", xml_declaration=True)

    # Juego completo de contrachapado fino, separado de balsa y raíz de 3 mm.
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="300mm", height="110mm",
                     viewBox="0 0 300 110", fill="none", stroke="black", **{"stroke-width":".1"})
    for w, fila in zip(REFORZADAS, (16, 46, 81)):
        # Cara de encolado plana. Ajustar el asiento del tren por el reverso de W7.
        placa = partes[f"RefuerzoW{w}D"].copy()
        placa.Placement = GIRO.inverse()*placa.Placement
        cara = max(placa.Faces, key=lambda f: f.Area)
        borde = cara.OuterWire.discretize(Deflection=.001)
        y = 36.5+(w-3)*75-ESPESOR_REFUERZO/2
        for j, mano in enumerate("ID"):
            g = ET.SubElement(svg, "g", id=f"RefuerzoW{w}{mano}",
                              transform=f"translate({-43+j*150} {fila})")
            ET.SubElement(g, "polygon", points=" ".join(f"{p.x:.5f},{-p.z:.5f}" for p in borde[:-1]))
            for x, _, _, _ in TUBOS:
                ET.SubElement(g, "circle", cx=str(x), cy=f"{-_centro(y):.5f}", r="1")
    ET.indent(svg)
    ET.ElementTree(svg).write(destino/"refuerzos_union.svg", encoding="utf-8", xml_declaration=True)


def imprimir(destino, partes):
    """Una unidad de cada referencia en su orientación de impresión; repetir ×2."""
    import MeshPart
    carpeta = destino/"impresion"
    carpeta.mkdir(exist_ok=True)
    for nombre in ("GuiaDoble", "Tope12", "Tope8"):
        forma = partes[nombre+"D"].copy()
        # Los topes se imprimen con el fondo cerrado apoyado en la cama.
        forma.rotate(V(), V(1, 0, 0), 90 if nombre == "GuiaDoble" else -90)
        caja = forma.optimalBoundingBox(False)
        forma.translate(-V(caja.XMin, caja.YMin, caja.ZMin))
        m = MeshPart.meshFromShape(Shape=forma, LinearDeflection=.03, AngularDeflection=.10,
                                   Relative=False)
        assert m.isSolid() and abs(m.BoundBox.ZMin) < .001
        m.write(str(carpeta/(nombre+".stl")))


def verificar(partes):
    """Comprobar los pasos en el conjunto montado, incluido el diedro."""
    for mano in "ID":
        raiz = partes["Raiz"+mano]
        for nombre in ("LargueroSup", "LargueroInf", "Anclaje", "GuiaDoble"):
            pieza = partes[nombre+mano]
            apoyo = Part.makeCompound(raiz.Faces).common(Part.makeCompound(pieza.Faces))
            assert apoyo.Area > 40, (nombre, apoyo.Area)
        for w in ("W3", "W4", "W7"):
            placa = partes["Refuerzo"+w+mano]
            costilla = partes[w+mano]
            apoyo = Part.makeCompound(placa.Faces).common(Part.makeCompound(costilla.Faces))
            if w == "W7":
                assert apoyo.Area > 4800, (mano, apoyo.Area)
                for n in ("LargueroSup", "LargueroInf", "PlacaTren"):
                    asiento = Part.makeCompound(placa.Faces).common(Part.makeCompound(partes[n+mano].Faces))
                    assert asiento.Area > 10, (n, mano, asiento.Area)
            else:
                assert abs(apoyo.Area-placa.Volume/ESPESOR_REFUERZO) < .01, (w, mano, apoyo.Area)
            for larguero in ("LargueroSup", "LargueroInf"):
                assert placa.distToShape(partes[larguero+mano])[0] < .12, (w, larguero)
    for _, d, _, _ in TUBOS:
        tubo = partes[f"Carbono{d}"]
        assert abs(tubo.optimalBoundingBox(False).YLength-2*SEMILARGO) < .001
        for mano in "ID":
            vaina = partes[f"Vaina{d}{mano}"]
            tope = partes[f"Tope{d}{mano}"]
            assert abs(vaina.optimalBoundingBox(False).YLength-FONDO) < .001
            assert abs(tubo.distToShape(vaina)[0]-.10) < .001
            assert abs(tubo.distToShape(tope)[0]-.50) < .001
            assert vaina.distToShape(tope)[0] < .001
            for prefijo in ("Raiz", "GuiaDoble", "W3", "W4", "W5", "W6", "W7"):
                soporte = partes[prefijo+mano]
                assert abs(vaina.distToShape(soporte)[0]-.15) < .001, (d, prefijo, mano)
            for w in range(3, 8):
                adhesivo = partes[f"EpoxiW{w}V{d}{mano}"]
                apoyos = [partes[f"W{w}{mano}"], vaina]
                if w in REFORZADAS:
                    placa = partes[f"RefuerzoW{w}{mano}"]
                    assert abs(vaina.distToShape(placa)[0]-.15) < .001, (w, d, mano)
                    apoyos.append(placa)
                for apoyo in apoyos:
                    assert adhesivo.distToShape(apoyo)[0] < .001, (w, d, mano)
            for prefijo in ("Rueda", "Retractil", "Pata", "DS843MG", "DS239HV", "PlacaTren",
                            "LargueroSup", "LargueroInf"):
                obstaculo = partes[prefijo+mano]
                assert min(p.distToShape(obstaculo)[0] for p in (vaina, tope)) > .5, prefijo
