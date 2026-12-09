"""Comprobar interfaces entre conjuntos en el FCStd guardado, con FreeCAD Python."""
import sys
from pathlib import Path
import csv
from math import atan2, cos, degrees, hypot, radians, sin

import FreeCAD as App


def componentes(grupo):
    for obj in grupo.Group:
        if obj.isDerivedFrom("Part::Feature"):
            yield obj
        elif hasattr(obj, "Group"):
            yield from componentes(obj)


def verificar_extraccion(doc):
    ala = list(componentes(doc.Ala)) + list(componentes(doc.Mandos))
    tren = [doc.getObject(n) for n in (
        "CajaPrincipalDAbajo", "CajaPrincipalIAbajo", "PataPrincipalDAbajo",
        "PataPrincipalIAbajo", "EjePrincipalDAbajo", "EjePrincipalIAbajo",
        "RuedaPrincipalDAbajo", "RuedaPrincipalIAbajo")]
    ala += tren
    fuselaje = list(componentes(doc.FuselajeEmpenaje))
    nariz = [doc.getObject(n) for n in (
        "CajaNarizAbajo", "PataNarizAbajo", "DireccionNarizAbajo",
        "EjeNarizAbajo", "RuedaNarizAbajo")]
    fijos = fuselaje + nariz + [doc.TuercaM4D, doc.TuercaM4I]
    formas_base = {obj: obj.Shape for obj in ala + fijos}
    # Las caras de los carriles y apoyos se recortaron con paños grandes:
    # medir el contorno recortado, no la extensión de la superficie original.
    cajas_base = {obj: forma.optimalBoundingBox(False) for obj,forma in formas_base.items()}
    cajas_fijas = [(obj, cajas_base[obj]) for obj in fijos]
    pares = [(ala_obj, obj, caja) for ala_obj in ala
             for obj, caja in cajas_fijas
             if cajas_base[ala_obj].YMin <= caja.YMax
             and caja.YMin <= cajas_base[ala_obj].YMax]
    ruta = [(0, 0, 0), (1, 10, 0), (1, 20, 0), (2, 35, 0),
            (3, 45, 0), (3, 45, -20)]
    radios = {obj: max(hypot(x+5, z) for x in
                       (cajas_base[obj].XMin, cajas_base[obj].XMax)
                       for z in (cajas_base[obj].ZMin, cajas_base[obj].ZMax))
              for obj in ala}

    def geometria_pose(pose):
        angulo, dx, dz = pose
        seno, coseno = sin(radians(angulo)), cos(radians(angulo))
        cajas, formas = {}, {}
        for obj in ala:
            b = cajas_base[obj]
            xs, zs = [], []
            for x in (b.XMin, b.XMax):
                for z in (b.ZMin, b.ZMax):
                    xs.append(-5 + coseno*(x+5) + seno*z + dx)
                    zs.append(-seno*(x+5) + coseno*z + dz)
            cajas[obj] = App.BoundBox(min(xs), b.YMin, min(zs),
                                      max(xs), b.YMax, max(zs))
        return cajas, formas

    def forma_pose(obj, pose, formas):
        if obj not in formas:
            forma = formas_base[obj].copy()
            forma.rotate(App.Vector(-5, 0, 0), App.Vector(0, 1, 0), pose[0])
            forma.translate(App.Vector(pose[1], 0, pose[2]))
            formas[obj] = forma
        return formas[obj]

    def comprobar(pose, candidatos=pares):
        cajas, formas = geometria_pose(pose)
        for obj, fijo, caja_fija in candidatos:
            if cajas[obj].intersect(caja_fija):
                forma = forma_pose(obj, pose, formas)
                volumen = forma.common(formas_base[fijo]).Volume
                if volumen > .05:
                    raise ValueError(
                        f"Extracción: {obj.Name}/{fijo.Name}, pose "
                        f"(Y={pose[0]:.2f}°, X=+{pose[1]:.1f}, Z={pose[2]:.1f} mm), "
                        f"{volumen:.2f} mm³")
        return cajas

    def intervalo_libre(inicio, fin, cajas_inicio, candidatos=pares):
        ang, x, z = inicio
        dang, dx, dz = fin[0]-ang, fin[1]-x, fin[2]-z
        movimiento = hypot(dx, dz)
        cajas, formas = cajas_inicio, {}
        dudosos = []
        for obj, fijo, caja_fija in candidatos:
            caja = cajas[obj]
            gx = max(0, caja_fija.XMin-caja.XMax, caja.XMin-caja_fija.XMax)
            gy = max(0, caja_fija.YMin-caja.YMax, caja.YMin-caja_fija.YMax)
            gz = max(0, caja_fija.ZMin-caja.ZMax, caja.ZMin-caja_fija.ZMax)
            distancia = hypot(hypot(gx, gy), gz)
            cota = movimiento + radios[obj]*abs(radians(dang))
            if cota > .1 and distancia <= cota:
                if forma_pose(obj, inicio, formas).distToShape(formas_base[fijo])[0] <= cota:
                    dudosos.append((obj, fijo, caja_fija))
        # La distancia inicial certifica el intervalo para los pares separados.
        # Los contactos de asiento no tienen distancia positiva: se ensayan
        # por volumen en poses a ≤0,1 mm de desplazamiento de cualquier punto
        # de esos pares. Los extremos ya se comprueban en el llamador.
        if dudosos:
            medio = tuple((a+b)/2 for a, b in zip(inicio, fin))
            cajas_medio = comprobar(medio, dudosos)
            intervalo_libre(inicio, medio, cajas_inicio, dudosos)
            intervalo_libre(medio, fin, cajas_medio, dudosos)

    def separada(cajas):
        return all(not cajas[obj].intersect(caja) for obj, _, caja in pares)

    comprobadas = {ruta[0]: comprobar(ruta[0])}
    for inicio, fin in zip(ruta, ruta[1:]):
        intervalo_libre(inicio, fin, comprobadas[inicio])
        comprobadas[fin] = comprobar(fin)

    inicio = ruta[-1]
    salida = inicio
    cajas = comprobadas[inicio]
    for z in range(int(inicio[2])-1, -61, -1):
        pose = (inicio[0], inicio[1], float(z))
        intervalo_libre(salida, pose, cajas)
        cajas = comprobar(pose)
        salida = pose
        if separada(cajas):
            return salida
    raise ValueError(f"Extracción: el conjunto no queda completamente apartado hasta {salida}")


def verificar(doc):
    laterales = [doc.SemialaD, doc.SemialaI]
    assert abs(doc.Ala.Shape.BoundBox.YLength - 1450) < .01, "Envergadura inesperada"
    assert len(doc.Mandos.Group) == 4, "Se esperan cuatro mandos alares"
    for panel in laterales:
        assert len([p for p in panel.Group if p.Name.startswith(("Flap", "Aleron"))]) == 2
    compra = Path(__file__).resolve().parents[1] / "laser" / "tableros" / "compra.csv"
    with compra.open(encoding="utf-8", newline="") as f:
        pedido = list(csv.DictReader(f))
    with compra.with_name("piezas.csv").open(encoding="utf-8", newline="") as f:
        piezas_laser = list(csv.DictReader(f))
    almas = [p for p in piezas_laser if p["pieza"].startswith("Alma")]
    for nombre in ("GuiaRadioMedia", "GuiaRadioTrasera"):
        filas = [p for p in piezas_laser if p["pieza"] == nombre]
        assert len(filas) == 1, (nombre, "cantidad de cuadernas en el láser")
        fila = filas[0]
        assert (fila["material_espesor"], fila["cantidad"], fila["interiores"]) == (
            "abedul_3mm", "1", "4"), (nombre, "dos ventanas y dos pasos de mando")
        b = doc.getObject(nombre).Shape.optimalBoundingBox(False)
        assert abs(float(fila["ancho_pieza_mm"])-b.ZLength) < .15, nombre
        assert abs(float(fila["largo_pieza_mm"])-b.YLength) < .15, nombre
    assert len(almas) == 2, "El láser debe entregar un alma entera por semiala"
    for p in almas:
        assert p["material_espesor"] == "abedul_3mm"
        assert (float(p["largo_tabla_mm"]), float(p["ancho_tabla_mm"])) == (920, 600)
        pieza = doc.getObject(p["pieza"].replace("_", ""))
        assert pieza is not None and len(pieza.Shape.Solids) == 1, p["pieza"]
        assert 699 <= pieza.Shape.BoundBox.YLength <= float(p["largo_pieza_mm"]) + .1
    assert len({p["tablero"] for p in almas}) == 1, "Las dos almas deben caber en una plancha"
    servos = {fila["articulo"].split()[-1]: int(fila["cantidad"])
              for fila in pedido if fila["unidad"] == "servo"}
    assert sum(servos.values()) == 7, "La lista debe incluir los siete servos"
    assert sum(int(f["cantidad"]) for f in pedido if "EFLG330" in f["articulo"]) == 1
    for mano, signo in (("D",1),("I",-1)):
        def borde(obj, y):
            puntos = [v.Point for v in obj.Shape.Vertexes if abs(v.Point.y-y) < .001]
            return min(puntos, key=lambda p:p.x)
        raiz = borde(doc.getObject("BordeAtaque"+mano), 0)
        punta = borde(doc.getObject("W14Puntera"+mano), signo*725)
        diedro = degrees(atan2(punta.z-raiz.z, abs(punta.y-raiz.y)))
        assert abs(diedro-1.397)<.01, f"Diedro de {mano}: {diedro:.3f}°"
    ruedas = [doc.getObject(n+"Abajo") for n in ("RuedaPrincipalI","RuedaPrincipalD","RuedaNariz")]
    for rueda in ruedas:
        suelo = rueda.Shape.optimalBoundingBox(False).ZMin
        assert rueda in doc.TrenAbajo.Group and abs(suelo+113.575)<.01, (rueda.Name, suelo)
    for modelo, cantidad in servos.items():
        en_cad = [o for o in doc.Objects if o.isDerivedFrom("Part::Feature") and
                  (modelo in o.Label or modelo in getattr(o, "Modelo", ""))]
        assert len(en_cad) == cantidad, f"{modelo}: {len(en_cad)} en CAD; {cantidad} en compra"
    for pin in (doc.TetonHayaD, doc.TetonHayaI):
        juego = pin.Shape.distToShape(doc.F3.Shape)[0]
        assert .08 <= juego <= .16, f"Juego radial tetón/F3: {juego:.3f} mm"

    fijaciones = list(componentes(doc.HerrajesF8))
    assert len(fijaciones) == 6
    for mano, y in (("D",12),("I",-12)):
        tornillo, arandela, tuerca = [doc.getObject(n+mano) for n in ("TornilloM4","ArandelaM4","TuercaM4")]
        lengueta = doc.getObject("LenguetaM4"+mano)
        for obj in (tornillo, arandela, tuerca):
            centro = obj.Shape.BoundBox.Center
            assert obj in fijaciones and abs(centro.x-308)<.001 and abs(centro.y-y)<.001, obj.Name
        assert abs(tornillo.Shape.BoundBox.ZMax-tuerca.Shape.BoundBox.ZMax-2)<.001
        for a,b,z,area in ((arandela,lengueta,-1,45),(tuerca,doc.F8B,18,30)):
            caras_a = [f for f in a.Shape.Faces if abs(f.BoundBox.ZMin-z)<.001 and f.BoundBox.ZLength<.001]
            caras_b = [f for f in b.Shape.Faces if abs(f.BoundBox.ZMin-z)<.001 and f.BoundBox.ZLength<.001]
            assert sum(f.common(g).Area for f in caras_a for g in caras_b)>area, f"Sin asiento plano: {a.Name}"
        for obj in (lengueta, doc.ApoyoF8, doc.F8A, doc.F8B, doc.F8C):
            assert obj.Shape.common(tornillo.Shape).Volume < .001, obj.Name
    # El antiguo taladro axial no debe sobrevivir en el receptor común.
    assert doc.F8A.Shape.isInside(App.Vector(310,0,13.5),.001,False)

    # Los encastres y adhesiones internos se ensayan en cada módulo. Aquí se
    # comprueban los objetos que se diseñaron por separado y se juntan al montar.
    penetraciones = []
    cuerpos = list(componentes(doc.FuselajeEmpenaje))
    for nombre in ("NBD1", "NBD3"):
        cuna = doc.getObject(nombre)
        assert cuna in cuerpos and len(cuna.Shape.Solids) == 1, (nombre, "cuña transversal")
        seccion = cuna.Shape.slice(App.Vector(0, 1, 0), 0)
        assert any(w.isClosed() for w in seccion), (nombre, "sin madera donde cruza el eje")
    for mano in "DI":
        rail = doc.getObject("CarrilNariz"+mano)
        assert len(rail.Shape.Solids) == 1, (rail.Name, "sobrante separado del carril interior")
        # En esta estación el costado es plano. La envolvente de la madera
        # portante termina en |Y|=30,395; la viruta exterior llegaba a 35,56.
        assert max(abs(v.Point.y) for v in rail.Shape.Vertexes) <= 30.40, rail.Name
    # Incluir los refuerzos interiores además de los costados: un fondo que
    # sólo libra el lateral puede ocupar el contrachapado en todo su canto.
    proa = [obj for obj in cuerpos if obj.Name in {"F9", "F10", "Cabina", "PisoCabina", "NBU"}
            or obj.Name.startswith(("NBD1", "NBD3", "ApoyoPiso", "ApoyoFondo", "CarrilNariz",
                                    "TuercaClipNariz", "TornilloNariz"))]
    for obj in proa:
        for otro in cuerpos:
            if otro == obj or (otro in proa and otro.Name < obj.Name):
                continue
            if obj.Shape.BoundBox.intersect(otro.Shape.BoundBox):
                volumen = obj.Shape.common(otro.Shape).Volume
                if volumen > .05:
                    penetraciones.append(f"{obj.Name}/{otro.Name}: {volumen:.2f} mm³")
    for indice in (1,2):
        chapa = doc.getObject(f"PletinaMotor{indice}")
        madera = doc.getObject(f"EM{indice}")
        assert chapa in cuerpos and madera in cuerpos
        asiento = max(f.common(madera.Shape).Area for f in chapa.Shape.Faces)
        assert abs(asiento-583.92)<.01, f"Fleje sin apoyo completo: EM{indice}"
    for equipo in (("f405 wing mini",), ("xr1-2400",), ("gens ace", "2400")):
        unidades = sum(int(f["cantidad"]) for f in pedido
                       if all(k in f["articulo"].casefold() for k in equipo))
        formas = [o for o in cuerpos if all(k in o.Label.casefold() for k in equipo)]
        assert unidades == len(formas) == 1, f"{equipo}: {unidades} en compra y {len(formas)} en fuselaje"
    alas = list(componentes(doc.Ala))
    mandos = list(componentes(doc.Mandos))
    for propios, vecinos in [(cuerpos, alas + mandos), (list(componentes(doc.HerrajesF8)), cuerpos + alas)]:
        for cuerpo in propios:
            for otro in vecinos:
                if cuerpo.Shape.BoundBox.intersect(otro.Shape.BoundBox):
                    volumen = cuerpo.Shape.common(otro.Shape).Volume
                    if volumen > .05:
                        penetraciones.append(f"{cuerpo.Name}/{otro.Name}: {volumen:.2f} mm³")
    if penetraciones:
        raise ValueError("Interferencias entre conjuntos:\n" + "\n".join(penetraciones))
    salida = verificar_extraccion(doc)
    print(f"Sin cruces en las poses de extracción (paso ≤0,1 mm en zonas de contacto); salida en "
          f"(Y={salida[0]:.1f}°, X=+{salida[1]:.1f}, Z={salida[2]:.1f} mm).")


if __name__ == "__main__":
    solo_extraccion = "--trayectoria" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--trayectoria"]
    if len(args) > 1:
        raise SystemExit("Uso: verificar_montaje.py [--trayectoria] [archivo.FCStd]")
    ruta = Path(args[0]) if args else Path(__file__).with_name("Curare_40.FCStd")
    doc = App.openDocument(str(ruta.resolve()))
    if solo_extraccion:
        salida = verificar_extraccion(doc)
        print(f"Sin cruces en las poses de extracción (paso ≤0,1 mm en zonas de contacto); salida en "
              f"(Y={salida[0]:.1f}°, X=+{salida[1]:.1f}, Z={salida[2]:.1f} mm).")
    else:
        verificar(doc)
        print("Envergadura 1450 mm, servos y aviónica según compra, apoyo EM1/EM2, dos fijaciones M4 y cruces de montaje: OK.")
