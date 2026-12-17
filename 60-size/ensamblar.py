"""Crear el montaje FreeCAD, sus mallas OpenSCAD y el control estático de proa."""
import argparse
import csv
import json
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part

from ala import fijacion, generar, montaje as ala, union
from empenaje import modelo as cola
from fuselaje import montaje as fus, encajes, asientos
from motor import ax55, ajuste, bancada, capo
from tren import proa

V, P, R = App.Vector, App.Placement, App.Rotation
INCIDENCIA = P(V(), R(V(0, 1, 0), 1))
COLORES = {
    "SemialaI": "eed09b", "SemialaD": "eed09b", "ListonesI": "b17a43", "ListonesD": "b17a43",
    "Costados": "efcb91", "Refuerzos": "c9955c", "Cuadernas": "cc9b65", "Cubierta": "f4deb2",
    "Cabina": "6299b2", "Cola": "e3b87b", "Mandos": "c77636", "Tren": "464853",
    "Servos": "265386", "Radio": "258772", "Deposito": "b6d9db", "Bancada": "a4a8af",
    "Motor": "8996a7", "Escape": "acb4bd", "Cono": "b6322d",
    "ListonesFuselaje": "a5743e",
    "Capo": "357b98", "HerrajesCapo": "525761", "SoporteNariz": "bc7938",
    "TrenNariz": "798496",
    "Carbono": "232d37", "Vainas": "3ba7bb", "Guias": "ed8633", "Raices": "c49459",
    "Retencion": "576892",
    "RefuerzosAla": "b55d25", "Adhesivo": "efc437",
    **fijacion.COLORES,
}


def equipo():
    # Cajas de reserva: medidas de compra y gálibos con conectores del equipo elegido.
    def caja(x, y, z, l, a, h):
        return Part.makeBox(l, a, h, V(x, y, z))
    return {
        "Servos": {
            "Gas_CS238MG": caja(102, -20, 59, 29, 13, 30),
            "Direccion_DS329MG": caja(174, 5, 58, 32.5, 17, 34.5),
            "Profundidad_DS329MG": caja(174, -22, 58, 32.5, 17, 34.5),
        },
        "Radio": {
            "GensAce_RX_2S_2400": caja(-7, -17.5, 44, 97, 35, 23),
            "SpeedyBee_F405_WING_MINI": caja(109, -19, 27, 52, 38, 32),
            "RadioMaster_XR1": caja(226, -18, 54, 24, 17, 9),
            "USB": caja(226, 5, 30, 23, 18, 42),
        },
    }


def interferencias(motor, entorno, destino):
    """Usar los sólidos antes de triangular. Las cajas sólo descartan pares lejanos."""
    cruces = []
    cajas = {n: p.optimalBoundingBox(False) for n, p in entorno.items()}
    with (destino / "interferencias.csv").open("w", encoding="utf-8", newline="") as archivo:
        tabla = csv.writer(archivo)
        tabla.writerow(["componente", "pieza", "estado", "volumen_mm3", "separacion_mm"])
        for nombre, cuerpo in motor.items():
            zona = cuerpo.optimalBoundingBox(False)
            zona.enlarge(10)
            for n, pieza in entorno.items():
                if not zona.intersect(cajas[n]):
                    continue
                comun = cuerpo.common(pieza)
                volumen = sum(s.Volume for s in comun.Solids)
                if volumen > .001:
                    cruces.append((nombre, n))
                    estado, distancia = "cruce", 0
                else:
                    distancia = cuerpo.distToShape(pieza)[0]
                    estado = "contacto" if distancia < .001 else "separado"
                tabla.writerow([nombre, n, estado, f"{volumen:.3f}", f"{distancia:.3f}"])
    return cruces


def encastres(piezas, destino):
    """Volumen residual de los encuentros de las piezas de corte."""
    with (destino / "encastres.csv").open("w", encoding="utf-8", newline="") as archivo:
        tabla = csv.writer(archivo)
        tabla.writerow(["pieza", "lateral", "volumen_comun_mm3"])
        for nombre, forma in piezas.items():
            if nombre.startswith(("Costado", "Refuerzo")):
                continue
            for lado in ("CostadoI", "CostadoD", "RefuerzoI", "RefuerzoD"):
                lateral = piezas[lado]
                if forma.optimalBoundingBox(False).intersect(lateral.optimalBoundingBox(False)):
                    volumen = sum(s.Volume for s in forma.common(lateral).Solids)
                    tabla.writerow([nombre, lado, f"{volumen:.3f}"])
                    assert volumen < .001, (nombre, lado, volumen)


def ensamblar(destino):
    if destino.exists() and any(destino.iterdir()):
        raise ValueError(f"Usar un directorio vacío para no mezclar versiones: {destino}")
    qt = generar.iniciar_gui()
    doc = App.newDocument("Curare60Montaje")
    generar.costillas(doc)
    mallas = destino / "mallas"
    mallas.mkdir(parents=True, exist_ok=True)
    lista, grupos, entorno = [], {}, {}

    def registrar(grupo, nombre, pieza, objeto=None):
        assert pieza.Solids and pieza.isValid() and pieza.Volume > 0, nombre
        assert nombre not in entorno, nombre
        if objeto is None:
            if grupo not in grupos:
                grupos[grupo] = doc.addObject("App::DocumentObjectGroup", grupo)
            objeto = grupos[grupo].newObject("Part::Feature", nombre)
            objeto.Shape = pieza
            union.identificar(objeto, nombre)
            fijacion.identificar(objeto, nombre)
        color = {"F4": "279785", "CapoServicio": "e37837", "RuedaDos": "292f38", "CajaCanal": "536682",
                 "TanqueAC350": "38adc0", "TaponEstimado": "354559",
                 "FondoAbierto": "ebc98c", "BandejaBaja": "e4b470"}.get(nombre, COLORES[grupo])
        if grupo == "Bancada":
            objeto.Label = f"{nombre} · Peak Model 46/55AX · provisional"
            if nombre.startswith(("Prensa", "Calce")):
                color = "f3e4be"
            elif nombre.startswith("Perno"):
                color = "515861"
        rgb = bytes.fromhex(color)
        objeto.ViewObject.ShapeColor = tuple(v/255 for v in rgb)
        objeto.ViewObject.Transparency = {"Cupula": 65, "Dorso": 55, "CostadoD": 45}.get(
            nombre, 55 if grupo == "Vainas" else 0)
        objeto.ViewObject.show()
        curva = nombre in asientos.CABINA
        if curva:
            objeto.ViewObject.DisplayMode = "Shaded"
            objeto.ViewObject.AngularDeflection = 5
            objeto.ViewObject.Deviation = .05
        malla = MeshPart.meshFromShape(Shape=pieza, LinearDeflection=.025 if curva else .08,
                                       AngularDeflection=.09 if curva else .22,
                                       Relative=False)
        assert malla.CountFacets and malla.isSolid(), nombre
        malla.write(str(mallas / (nombre+".stl")))
        lista.append([grupo, nombre, list(rgb)])
        entorno[nombre] = pieza

    for mano in "ID":
        raiz = doc.getObject("Semiala"+mano)
        raiz.Placement = INCIDENCIA * raiz.Placement
        raiz.ViewObject.show()
        for obj in raiz.Group:
            forma = obj.Shape.copy()
            forma.Placement = raiz.Placement * forma.Placement
            registrar(raiz.Name, obj.Name, forma, obj)
        panel = ala.panel(mano)
        for n, p in (panel | ala.reservas(mano, panel["PlacaTren"+mano])).items():
            p.Placement = raiz.Placement * p.Placement
            if n.startswith(("Larguero", "FalsoAtaque", "Ataque", "Salida")):
                # Inglete tras el diedro; los largueros apoyan en la cara exterior de la raíz.
                y = union.ESPESOR_RAIZ if n.startswith("Larguero") else 0
                p = p.common(Part.makeBox(400, 850, 140, V(-50, y if mano == "D" else -850-y, -50)))
                if n.startswith(("Ataque", "FalsoAtaque")):
                    p = fijacion.perforar(p, mano, INCIDENCIA)
            grupo = "Listones"+mano
            if n.startswith(("Flap", "Aleron")):
                grupo = "Mandos"
            elif n.startswith("DS"):
                grupo = "Servos"
            elif n.startswith(("Rueda", "Pata", "Retractil")):
                grupo = "Tren"
            registrar(grupo, n, p)

    sueltos, fijos = union.piezas(doc.W7D.Shape)
    union.plantillas(destino, fijos)
    union.imprimir(destino, fijos)
    for n, p in (sueltos | fijos).items():
        p.Placement = INCIDENCIA * p.Placement
        if n in sueltos:
            grupo = "Carbono" if n.startswith("Carbono") else "Retencion"
        elif n.startswith(("Guia", "Tope")):
            grupo = "Guias"
        elif n.startswith(("Epoxi", "RefuerzoW")):
            grupo = "Adhesivo" if n.startswith("Epoxi") else "RefuerzosAla"
        else:
            grupo = "Vainas" if n.startswith("Vaina") else "Raices"
        registrar(grupo, n, p)
    union.verificar(entorno)

    for grupo, piezas in zip(fijacion.COLORES, fijacion.piezas()):
        for n, p in piezas.items():
            p.Placement = INCIDENCIA * p.Placement
            registrar(grupo, n, p)
    fijacion.plantilla(destino)

    # El empenaje se midió desde la raíz teórica (no el frente de W3).
    origen = V(1153.70*cola.MM-fus.X0, 0, fus.Z0-2380.46*cola.MM)
    registro = P(origen, R()) * INCIDENCIA * P(V(11.41*cola.MM, 0, 0), R())
    empenaje = cola.piezas()
    for p in empenaje.values():
        p.Placement = registro * p.Placement
    estructura = fus.estructura()
    fuselaje = estructura | fus.complementos()
    ajuste.ajustar(fuselaje)
    ajuste.plantillas(destino/"motor"/"calados")
    asientos.ajustar(fuselaje, empenaje)
    encajes.ajustar(fuselaje, entorno, empenaje)
    fijacion.ajustar(fuselaje, entorno, INCIDENCIA)
    fijacion.verificar(entorno | fuselaje, INCIDENCIA)
    capo.adaptar(fuselaje)
    soporte = proa.soporte(fuselaje)
    print("Apoyos:", asientos.validar(fuselaje, empenaje), flush=True)
    estructura = {k: fuselaje[k] for k in estructura if k in fuselaje}
    encastres(estructura | soporte, destino)
    for nombre in estructura:
        grupo = "Cuadernas"
        if nombre.startswith("Costado"):
            grupo = "Costados"
        elif nombre.startswith(("Refuerzo", "Soporte")):
            grupo = "Refuerzos"
        registrar(grupo, nombre, fuselaje[nombre])
    for n, p in fuselaje.items():
        if n in estructura:
            continue
        grupo = "Cubierta"
        if n == "Cupula":
            grupo = "Cabina"
        elif n in ("AsientoDeriva", "PosteCola", "PatinCola"):
            grupo = "Cola"
        elif n.startswith(("Apoyo", "Triangular")):
            grupo = "ListonesFuselaje"
        registrar(grupo, n, p)
    for grupo, piezas in equipo().items():
        for n, p in piezas.items():
            registrar(grupo, n, p)
    for grupo, piezas in (("SoporteNariz", soporte),
                          ("Deposito", proa.deposito(fus.PLATO, soporte["BandejaBaja"])),
                          ("TrenNariz", proa.movil(proa.LARGO))):
        for n, p in piezas.items():
            registrar(grupo, n, p)
    tapas, herrajes = capo.piezas()
    capo.imprimir(destino/"impresion", tapas)
    for n, p in tapas.items():
        registrar("Capo", n, p)
    for n, p in herrajes.items():
        registrar("HerrajesCapo", n, p)

    for n, p in empenaje.items():
        registrar("Mandos" if n.startswith(("Elevador", "Timon")) else "Cola", n, p)

    for n, p in bancada.piezas(fus.PLATO, fuselaje["F1a"]).items():
        registrar("Bancada", n, p)
    motor = ax55.piezas()
    for p in motor.values():
        p.Placement = fus.PLATO * p.Placement
    cruces = interferencias(motor, entorno, destino)
    assert not cruces, list(cruces)
    for n, p in motor.items():
        registrar("Motor" if n == "AX55_motor" else "Escape", n, p)
    bancada.verificar(entorno, fus.PLATO)
    eje = V(1, 0, 0)
    cono = Part.makeCone(2, 28.575, 51.3, V(-51.3, 0, 0), eje)
    cono = cono.cut(Part.makeCylinder(3.3, 30, V(-29, 0, 0), eje))
    cono.Placement = fus.PLATO * cono.Placement
    registrar("Cono", "Cono57", cono)
    for g in grupos.values():
        g.ViewObject.show()
    archivo = destino / "Curare_60_assembly.FCStd"
    generar.guardar(doc, archivo)
    prueba = App.openDocument(str(archivo))
    for grupo, nombre, _ in lista:
        objeto = prueba.getObject(nombre)
        assert objeto and objeto.TypeId == "Part::Feature" and objeto.Shape.isValid(), nombre
        assert objeto.ViewObject.Visibility, nombre
    assert len(prueba.SemialaI.Group) == len(prueba.SemialaD.Group) == 11
    assert sum(g == "Servos" for g, _, _ in lista) == 7
    assert len(prueba.HerrajesF8.Group) == 6
    App.closeDocument(prueba.Name)
    with (mallas / "piezas.scad").open("w", encoding="utf-8") as f:
        f.write("// Generado por ensamblar.py: grupo, pieza, RGB.\npiezas = [\n")
        f.write(",\n".join(json.dumps(fila) for fila in lista))
        f.write("\n];\n")
    print(f"{len(lista)} mallas, {len(cruces)} pares con interferencia")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("salida", type=Path, help="Directorio de salida del FCStd, CSV y mallas")
    ensamblar(cli.parse_args().salida.resolve())
