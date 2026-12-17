"""Calados de proa en mm. Se aplican antes de ajustar las pestañas."""
from pathlib import Path
from xml.etree import ElementTree as ET

from fuselaje import montaje as fus
import Part


# Alzado: estación de hoja 1 y Z de montaje. El borde inferior queda abierto.
_LATERAL = [
    (107, 42), (107, 70), (111, 81), (125, 81), (136, 94.2),
    (139.5, 96.6), (141, 96.6), (147, 93), (150, 77), (184, 77),
    (184, 9), (196, 8), (206, 5.3), (220, 5), (268, -3),
    (268, -30), (132, -30),
    (132, 24), (113, 24),
]
# Planta: estación e Y. Vista desde arriba, +Y arriba en la plantilla.
_FONDO = [(205, 20), (225, 20), (268, 27), (268, 45), (205, 45)]
# Cuadernas: coordenadas Y,Z de la cara antes de aplicar su Placement.
_F1 = [(19, -40), (19, -26), (27, -17), (32, -17), (32, -40)]
_RADIO_F0 = 15.5


def _prisma(puntos, vector):
    return Part.Face(Part.makePolygon(puntos + puntos[:1])).extrude(vector)


def ajustar(piezas):
    """Sustituir sólo los seis sólidos afectados en el diccionario de montaje."""
    lateral = _prisma([fus.V(x-fus.X0, 0, z) for x, z in _LATERAL], fus.Y*50)
    fondo = _prisma([fus.V(x-fus.X0, y, -40) for x, y in _FONDO], fus.Z*50)
    cortes = {"CostadoD": lateral, "RefuerzoD": lateral, "FondoProa": fondo}
    for nombre in ("F0", "F1a", "F1b"):
        if nombre == "F0":
            herramienta = Part.makeCylinder(_RADIO_F0, 5, -fus.X, fus.X)
        else:
            herramienta = _prisma([fus.V(-1, y, z) for y, z in _F1], fus.X*5)
        herramienta.Placement = piezas[nombre].Placement * herramienta.Placement
        cortes[nombre] = herramienta

    for nombre, corte in cortes.items():
        resultado = piezas[nombre].cut(corte)
        if len(resultado.Solids) != 1 or not resultado.isValid():
            raise ValueError(f"Calado inválido o pieza dividida: {nombre}")
        piezas[nombre] = resultado.Solids[0]


def plantillas(destino):
    """Escribir superposiciones 1:1, sin alterar las plantillas Hybrid."""
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)

    def guardar(svg, nombre):
        ET.indent(svg)
        ET.ElementTree(svg).write(destino / f"{nombre}.svg", encoding="utf-8")

    def hoja(nombre, marco, original, puntos=None):
        x, y, ancho, alto = marco
        svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                         width=f"{ancho}mm", height=f"{alto}mm",
                         viewBox=f"{x} {y} {ancho} {alto}", fill="none",
                         **{"stroke-width": "0.15"})
        ET.SubElement(svg, "title").text = nombre + " · rojo: calado AX55 · mm"
        if original:
            referencia = fus._svg(original)[nombre]
            referencia.set("stroke", "#888")
            svg.append(referencia)
        else:
            # Planta nominal de FondoProa, desde la estación 210.
            ET.SubElement(svg, "polygon", stroke="#888",
                          points="210,-35 360,-39 437,-39 437,39 360,39 210,35")
        if nombre == "F0":
            ET.SubElement(svg, "circle", stroke="red", cx="597.642", cy="138.15",
                          r=str(_RADIO_F0))
        elif puntos:
            ET.SubElement(svg, "polygon", stroke="red",
                          points=" ".join(f"{u:.4f},{v:.4f}" for u, v in puntos))
        return svg

    for nombre, archivo, dx, dy in (("CostadoD", "costados", 90.41, 533.63),
                                    ("RefuerzoD", "refuerzos", 182.32, 575.12)):
        guardar(hoja(nombre, (90-dx, fus.Z0-dy-130, 190, 165), archivo,
                     [(x-dx, fus.Z0-z-dy) for x, z in _LATERAL]), nombre)
    guardar(hoja("F0", (562, 105, 72, 64), "cuadernas"), "F0")
    for nombre, u in (("F1a", 39.58), ("F1b", 369.58)):
        guardar(hoja(nombre, (u-44, 96, 140, 84), "cuadernas",
                     [(u+z, 136.57+y) for y, z in _F1]), nombre)
    fondo = hoja("FondoProa", (200, -50, 242, 95), None, [(x, -y) for x, y in _FONDO])
    guardar(fondo, "FondoProa")

    from motor import capo
    from tren.proa import CANAL

    borde = [(u+fus.X0, -y) for x, fin, y, _ in CANAL for u in (x, fin)]
    borde += [(u+fus.X0, -y-ancho) for x, fin, y, ancho in reversed(CANAL) for u in (fin, x)]
    ET.SubElement(fondo, "polygon", stroke="blue", points=" ".join(f"{u:.4f},{v:.4f}" for u,v in borde))
    guardar(fondo, "FondoAbierto")
    for mano, dy in (("I", 699.63), ("D", 533.63)):
        x, z0 = capo.CORTE+fus.X0-90.41, fus.Z0-dy
        svg = hoja("Costado"+mano, (x-15, z0-130, 80, 165), "costados")
        svg.find("title").text = "Capó "+mano+" · rojo: corte; azul: taladros ciegos · mm"
        ET.SubElement(svg, "line", stroke="red", x1=str(x), x2=str(x), y1=str(z0-126), y2=str(z0+30))
        for z in capo.TRASEROS[mano]:
            ET.SubElement(svg, "circle", stroke="blue", cx=str(x+7), cy=str(z0-z), r="2.1")
        guardar(svg, "Capo"+mano)

    # Recuperar la ventana original en sus coordenadas de hoja 3.
    soporte = fus._svg("refuerzos")["SoporteTren"]
    soporte.remove(soporte.find("{*}path"))
    ET.SubElement(soporte, "rect", x="715.185", y="40.746", width="171", height="54")
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="175mm", height="58mm",
                     viewBox="713.185 38.746 175 58")
    svg.append(soporte)
    guardar(svg, "BandejaBaja")


if __name__ == "__main__":
    plantillas(Path(__file__).with_name("calados"))
