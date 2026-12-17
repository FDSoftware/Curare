"""Ajustes de presentación de las piezas del plano, en coordenadas de montaje."""
import FreeCAD as App
import Part

V = App.Vector


def ajustar(f, ala, cola):
    """Conservar las cuadernas de referencia y abrir sus asientos en la madera."""
    def rebajar(nombre, *herramientas):
        p = f[nombre]
        for herramienta in herramientas:
            cortador = f[herramienta] if isinstance(herramienta, str) else herramienta
            if p.BoundBox.intersect(cortador.BoundBox):
                original = p
                p = p.cut(cortador)
                if nombre == "Dorso" and len(p.Solids) > 1:
                    # El perfil exterior deja virutas fuera de la línea del costado.
                    principal = max(p.Solids, key=lambda s: s.Volume)
                    assert p.Volume-principal.Volume < .01*original.Volume
                    p = principal
                if len(p.Solids) != 1 or not p.isValid():
                    raise ValueError(f"{nombre}: revisar el asiento {herramienta} ({len(p.Solids)} sólidos)")
        f[nombre] = p

    # Muescas del piso del tren y de la bandeja en el encuentro con los marcos.
    rebajar("SoporteTren", "F1a", "F1b", "F2a", "F2b")
    rebajar("Bandeja", "F3")
    laterales = ("CostadoI", "CostadoD", "RefuerzoI", "RefuerzoD")
    # Medir antes del limado: BoundBox puede incluir la extensión de las varillas.
    f4 = f["F4"].optimalBoundingBox(False)
    cajera = Part.makeBox(f4.XLength, 29, 29, V(f4.XMin, -14.5, 79))
    for lado in "ID":
        for prefijo in ("Costado", "Refuerzo"):
            nombre = prefijo+lado
            rebajar(nombre, "F1a", "F1b", "F2a", "F2b", "F3", "SoporteTren")
            # Las pestañas de 3 mm terminan en el refuerzo. No abrir el costado.
            if prefijo == "Refuerzo":
                for x in (108.71, 183.48, 258.25):
                    rebajar(nombre, Part.makeBox(15.1, 90, 3.1, V(x-.05, -45, 81.5)))
            rebajar(nombre, ala["Ataque"+lado], ala["FalsoAtaque"+lado], ala["Salida"+lado])
        rebajar("Costado"+lado, "F0", cajera, "F4", cola["S1"+lado], cola["EstabSalida"+lado])
        # Abrir sólo el labio superior de la salida: conservar el escalón de apoyo.
        rebajar("Costado"+lado, Part.makeBox(.15, 4.2, 5, V(931.5, -2.1, 75.75)),
                Part.makeBox(1.65, 12, 4, V(951.6, -6, 86.6)))
        rebajar("Triangular"+lado, "Costado"+lado, "Refuerzo"+lado)
        for prefijo in ("ApoyoBajo", "ApoyoAlto"):
            rebajar("F2b", prefijo+lado)
            rebajar("F3", prefijo+lado)
            rebajar("F4", prefijo+lado)

    # Cajera de la rueda recogida, en el plano del fondo.
    rebajar("FondoProa", Part.makeBox(54, 19, 35, V(-90.12, -9.5, -40)), *laterales)
    rebajar("FondoCola", "F3")
    rebajar("TapaProa", *laterales)
    rebajar("Cupula", *laterales)
    rebajar("Dorso", *laterales, "F2a", "F2b", "F3", "F4", "AsientoDeriva",
            "ApoyoBajoI", "ApoyoAltoI", "ApoyoBajoD", "ApoyoAltoD")
