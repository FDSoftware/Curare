"""Soporte bajo, retráctil corto y tanque A.C. 350 del montaje, en mm."""
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tren.comprobar import App, Part, V, X, Y, Z, R_PROA, brida_principal, cuerpos, rueda
from tren.despeje import medir
from ala.generar import iniciar_gui, guardar
import MeshPart


LARGO = 105  # brida–eje, objetivo de búsqueda; no es la pata de 145
PIVOTE = V(-176, 0, -10.47)
ALTURA = 8  # sobre la brida, por confirmar
BRIDA = PIVOTE.z-ALTURA
SUSTITUIR = ("RetractilProa", "PataProa", "RuedaProa", "ReservaDeposito")
FIJAS_NUEVAS = ("BandejaBaja", "RegletaI", "RegletaD", "CarrilI", "CarrilD",
                "FondoAbierto", "CajaCanal", "TanqueAC350", "TaponEstimado",
                "EspumaI", "EspumaD")
MOVILES = ("PataCorta", "Horquilla", "RuedaDos", "EjeProa")
RETIRADAS = SUSTITUIR + ("SoporteTren", "FondoProa", "TapaProa")
# X inicial/final, Y inicial y ancho del calado en planta.
CANAL = ((-195, -149, -22, 65), (-149, -117, -12.5, 25),
         (-117, -100, -8.5, 17), (-100, -33, -14.5, 29))


def caja(x, y, z, largo, ancho, alto):
    return Part.makeBox(largo, ancho, alto, V(x, y, z))


def soporte(p):
    # Reusar la ventana de la hoja 3, recortar las lengüetas y apoyar en dos regletas.
    placa = p.pop("SoporteTren")
    placa.translate(-Z*5)
    z = placa.optimalBoundingBox(False).ZMin
    piezas = {"BandejaBaja": placa.common(caja(-196, -27, z-1, 171, 54, 5))}
    for mano, y, y_riel in (("I", -32, -20), ("D", 21.5, 11)):
        bruto = caja(-194, y, z-5, 166, 10.5, 5)
        piezas["Regleta"+mano] = max(bruto.cut(p["Refuerzo"+mano]).Solids, key=lambda s: s.Volume)
        piezas["Carril"+mano] = caja(-193, y_riel, BRIDA, 43, 9, z-BRIDA)
    # La apertura de la brida se une al calado del escape; evitar una tira de balsa suelta.
    fondo = p.pop("FondoProa")
    for x, fin, y, ancho in CANAL:
        fondo = fondo.cut(caja(x, y, -40, fin-x, ancho, 45))
    piezas["FondoAbierto"] = fondo.removeSplitter()
    # Gálibo hipotético: 74 de largo, canal inferior abierto para el giro de la pata.
    cuerpo = caja(-193, -10.5, BRIDA, 74, 21, 28)
    brida = caja(-193, -20, BRIDA-2, 41, 40, 2)
    canal = caja(PIVOTE.x-8, -8, BRIDA-3, 70, 16, 19)
    piezas["CajaCanal"] = cuerpo.fuse(brida).cut(canal).removeSplitter()
    return piezas


def deposito(plato, placa):
    # Centro del carburador en motor/ax55.py; transformar también el giro lateral.
    z = plato.multVec(V(23.3, 0, 28.5)).z
    piso = placa.optimalBoundingBox(False).ZMax
    espesor = z-32.5-piso
    assert 2 < espesor < 2.1
    return {
        "TanqueAC350": caja(-164, -26, z-32.5, 137, 52, 65),
        "TaponEstimado": Part.makeCylinder(11, 16, V(-180, 0, z), X),
        "EspumaI": caja(-161, -25, piso, 130, 8, espesor),
        "EspumaD": caja(-161, 17, piso, 130, 8, espesor),
    }


def movil(largo):
    centro = PIVOTE+X*(largo+ALTURA)
    # Dos brazos por fuera del neumático, unidos por un puente delante de la banda.
    puente = Part.makeBox(6, 24, 11, centro+V(-33, -12, -5.5))
    for y in (-12, 9):
        puente = puente.fuse(Part.makeBox(31, 3, 8, centro+V(-27, y, -4)))
    taladro = Part.makeCylinder(2.1, 26, centro-Y*13, Y)
    puente = puente.cut(taladro).removeSplitter().Solids[0]
    neumático = rueda(centro, Y, R_PROA, 16)
    neumático = neumático.cut(Part.makeCylinder(2.1, 16.2, centro-Y*8.1, Y)).removeSplitter().Solids[0]
    return {
        "PataCorta": Part.makeCylinder(5.5, largo+ALTURA-33, PIVOTE, X),
        "Horquilla": puente.removeSplitter(),
        "RuedaDos": neumático,
        "EjeProa": Part.makeCylinder(2, 24, centro-Y*12, Y),
    }


def verificar(p, nuevas, giro, destino):
    fijas = p | nuevas
    for n, q in (nuevas | giro).items():
        assert q.isValid() and len(q.Solids) == 1 and q.Volume > 0, n
    for n in ("CarrilI", "CarrilD", "RegletaI", "RegletaD"):
        caras = Part.makeCompound(nuevas[n].Faces)
        area = caras.common(Part.makeCompound(nuevas["BandejaBaja"].Faces)).Area
        assert abs(area-(387 if n.startswith("Carril") else 913)) < .01, (n, area)
    # El pasador Ø4 debe pasar por las holguras de rueda y horquilla sin tocar la pata.
    eje = giro["EjeProa"]
    assert eje.common(giro["PataCorta"]).Volume < .001
    assert eje.distToShape(giro["PataCorta"])[0] > .1
    for nombre in ("RuedaDos", "Horquilla"):
        assert abs(eje.distToShape(giro[nombre])[0] - .1) < .001, nombre
        assert eje.common(giro[nombre]).Volume < .001
    assert giro["RuedaDos"].common(giro["Horquilla"]).Volume < .001
    assert giro["PataCorta"].common(giro["Horquilla"]).Volume < .001
    # Comprobar el paso vertical del tanque completo al quitar la cúpula.
    entrada = caja(-164, -26, nuevas["TanqueAC350"].BoundBox.ZMin, 137, 52, 180)
    entrada = entrada.fuse(caja(-180, -11, nuevas["TaponEstimado"].BoundBox.ZMin, 16, 22, 160))
    cajas = {n: s.optimalBoundingBox(False) for n, s in fijas.items()}
    with (destino/"holguras.csv").open("x", newline="") as f:
        tabla = csv.writer(f, lineterminator="\n")
        tabla.writerow(["caso", "pieza", "vecino", "grados", "separacion_mm", "cruce_mm3"])

        def comprobar(caso, n, s, vecinos, angulo=""):
            zona = s.optimalBoundingBox(False)
            zona.enlarge(10)
            cerca = False
            for k in vecinos:
                if not zona.intersect(cajas[k]):
                    continue
                t = fijas[k]
                v = sum(q.Volume for q in s.common(t).Solids) if cajas[k].intersect(s.BoundBox) else 0
                d = s.distToShape(t)[0] if v < .001 else 0
                if d < 10 or v:
                    cerca = True
                    tabla.writerow([caso, n, k, angulo, round(d, 3), round(v, 3)])
                if caso != "contraste":
                    assert v < .001, (caso, n, k, angulo, v)
                    if angulo != "" or caso == "entrada":
                        assert d > .1, (caso, n, k, angulo, d)
            if not cerca:
                tabla.writerow([caso, n, "sin vecino a menos de 10 mm", angulo, "", 0])

        comprobar("entrada", "AC350_con_tapon", entrada, [k for k in p if k != "Cupula"])
        previas = list(p)
        for n, s in nuevas.items():
            comprobar("montaje", n, s, previas)
            previas.append(n)
        # Contraste: la pata larga en el soporte nuevo y la caja adelantada para recentrarla.
        larga = movil(145)["RuedaDos"]
        comprobar("contraste", "Rueda145", larga, fijas, 0)
        adelantada = nuevas["CajaCanal"].copy()
        adelantada.translate(-X*(145-LARGO))
        comprobar("contraste", "CajaAdelantada", adelantada, p)
        assert larga.common(p["F2a"]).Volume > 1 and adelantada.common(p["F1b"]).Volume > 1
        for n, x, ancho, alto in (("AC350Acostado", -164, 65, 52), ("AC300", -134, 55, 65),
                                  ("Referencia6Star360", -193, 55, 55)):
            z = nuevas["TanqueAC350"].Solids[0].CenterOfMass.z
            t = caja(x, -ancho/2, z-alto/2, -27-x, ancho, alto)
            comprobar("contraste", n, t, p)
        # Al comprimir se acorta la pata desplegada. Sólo se recoge sin carga.
        for comp in (0, 10, 15, 20):
            grupo = movil(LARGO-comp) if comp else giro
            for n, s in grupo.items():
                for angulo in range(90 if comp else 0, 91):
                    q = s.copy()
                    q.rotate(PIVOTE, Y, angulo)
                    caso = f"extendido_{comp}mm" if comp else "recorrido"
                    comprobar(caso, n, q, fijas, angulo)
                    if n == "RuedaDos" and angulo == 90:
                        assert (q.Solids[0].CenterOfMass-V(PIVOTE.x, 0, BRIDA-LARGO+comp)).Length < .001


def pista(doc, destino):
    bases = {}
    for signo, mano in ((1, "D"), (-1, "I")):
        local = doc.getObject("Semiala"+mano).getGlobalPlacement().inverse()
        n = "PlacaTren"+mano
        bases[signo] = brida_principal(cuerpos(doc, [n], local)[n], signo)
    with (destino/"pista.csv").open("x", newline="") as f:
        t = csv.writer(f, lineterminator="\n")
        t.writerow(["principal_mm", "nariz_mm", "comp_principal_mm", "comp_nariz_mm",
                    "morro_arriba_grados", "despeje_12x7_mm"])
        for largo in (100, 102):
            for cm, cn in ((0, 0), (10, 10), (0, 10), (0, 15), (0, 20)):
                angulo, _, _, libre, _ = medir(doc, largo, BRIDA-LARGO, cm, cn, bases, PIVOTE.x)
                t.writerow([largo, LARGO, cm, cn, round(angulo, 3), round(libre, 3)])


def generar(archivo, destino):
    destino.mkdir()
    qt = iniciar_gui()
    doc = App.openDocument(str(archivo.resolve()))
    try:
        nombres = {o.Name for o in doc.Objects if o.TypeId == "Part::Feature"}
        faltan = set(FIJAS_NUEVAS + MOVILES) - nombres
        assert not faltan, f"Faltan sólidos nuevos integrados: {sorted(faltan)}"
        assert not (set(RETIRADAS) & nombres), f"Siguen presentes sólidos retirados: {sorted(set(RETIRADAS) & nombres)}"
        nuevas = cuerpos(doc, FIJAS_NUEVAS, App.Placement())
        giro = cuerpos(doc, MOVILES, App.Placement())
        p = cuerpos(doc, sorted(nombres - set(FIJAS_NUEVAS + MOVILES + RETIRADAS)),
                    App.Placement())
        verificar(p, nuevas, giro, destino)
        pista(doc, destino)
    finally:
        App.closeDocument(doc.Name)

    doc = App.newDocument("Proa105")
    entorno = {n: p[n] for n in ("F1a", "F1b", "F2a", "F2b", "AX55_E3071", "RefuerzoD", "RefuerzoI")}
    lista = []
    for grupo, piezas, color in (("Entorno", entorno, "c79864"),
                                 ("Soporte", {n: nuevas[n] for n in FIJAS_NUEVAS[:7]}, "c27a32"),
                                 ("Combustible", {n: nuevas[n] for n in FIJAS_NUEVAS[7:]}, "38adc0"),
                                 ("Movil", giro, "798496")):
        g = doc.addObject("App::DocumentObjectGroup", grupo)
        for n, s in piezas.items():
            tono = {"CajaCanal": "536682", "RuedaDos": "292f38", "TaponEstimado": "354559",
                    "FondoAbierto": "ebc98c", "BandejaBaja": "e4b470", "AX55_E3071": "94999f"}
            rgb = list(bytes.fromhex(tono.get(n, color)))
            o = g.newObject("Part::Feature", n)
            o.Shape = s
            o.ViewObject.ShapeColor = tuple(c/255 for c in rgb)
            o.ViewObject.Visibility = not n.startswith(("Refuerzo", "AX55"))
            if grupo == "Entorno":
                continue
            m = MeshPart.meshFromShape(Shape=s, LinearDeflection=.05, AngularDeflection=.16, Relative=False)
            assert m.isSolid(), n
            m.write(str(destino/(n+".stl")))
            lista.append([grupo, n, rgb])
    (destino/"piezas.scad").write_text(f"pivote_proa = {list(PIVOTE)};\n"
                                       f"eje_proa = {[PIVOTE.x, 0, BRIDA-LARGO]};\n"
                                       f"vastago_proa = {giro['PataCorta'].optimalBoundingBox(False).XLength};\n"
                                       f"proa_baja = {json.dumps(lista, indent=1)};\n")
    guardar(doc, destino/"Proa105.FCStd")


if __name__ == "__main__":
    generar(Path(sys.argv[1]), Path(sys.argv[2]))
