"""Render del montaje EFLG330 usando mallas de los sólidos guardados en el FCStd."""
from pathlib import Path
from math import sqrt
from textwrap import wrap

import FreeCAD as App
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FCSTD = ROOT / "40_size" / "freecad" / "Curare_40.FCStd"
SALIDA = Path(__file__).with_name("caja_principal.png")
PREFIJOS_FIJOS = ("Caja", "Placa", "CarrilTren", "W6", "W7", "W8",
                  "W15", "W16", "W17", "W18")


def piezas(grupo):
    """Devuelve las formas del grupo y sus subgrupos, sin depender de su orden."""
    for obj in grupo.Group:
        if obj.isDerivedFrom("Part::Feature"):
            if not obj.Shape.isNull():
                yield obj
        elif hasattr(obj, "Group"):
            yield from piezas(obj)


def unit(v):
    longitud = sqrt(sum(c*c for c in v))
    return tuple(c / longitud for c in v)


def punto(v):
    return (v.x, v.y, v.z)


def renderizar(objetos, direccion, ancho, alto, fondo="#f7f9fa"):
    """Proyección ortográfica con orden de profundidad de triángulos FreeCAD."""
    d = unit(direccion)  # del objetivo hacia la cámara
    arriba_base = (0, 1, 0) if abs(d[2]) > .96 else (0, 0, 1)
    derecha = unit((d[1]*arriba_base[2] - d[2]*arriba_base[1],
                    d[2]*arriba_base[0] - d[0]*arriba_base[2],
                    d[0]*arriba_base[1] - d[1]*arriba_base[0]))
    arriba = (derecha[1]*d[2] - derecha[2]*d[1],
              derecha[2]*d[0] - derecha[0]*d[2],
              derecha[0]*d[1] - derecha[1]*d[0])

    mallas = []
    proyectados = []
    for nombre, forma, color in objetos:
        vertices, triangulos = forma.tessellate(.35)
        puntos = [punto(v) for v in vertices]
        proyectados.extend((sum(p[k]*derecha[k] for k in range(3)),
                            sum(p[k]*arriba[k] for k in range(3))) for p in puntos)
        for tri in triangulos:
            pts = [puntos[i] for i in tri]
            centro = tuple(sum(p[k] for p in pts)/3 for k in range(3))
            z = sum(centro[k]*d[k] for k in range(3))
            mallas.append((z, pts, color))

    if not proyectados:
        raise ValueError("No hay sólidos para renderizar")
    xmin = min(p[0] for p in proyectados)
    xmax = max(p[0] for p in proyectados)
    ymin = min(p[1] for p in proyectados)
    ymax = max(p[1] for p in proyectados)
    escala = min((ancho-48)/max(xmax-xmin, 1),
                 (alto-48)/max(ymax-ymin, 1))
    cx, cy = (xmin+xmax)/2, (ymin+ymax)/2

    imagen = Image.new("RGB", (ancho, alto), fondo)
    lapiz = ImageDraw.Draw(imagen)
    luz = unit((-.45, -.55, .70))
    for _, pts, base in sorted(mallas, key=lambda t: t[0]):
        proy = []
        for p in pts:
            x = sum(p[k]*derecha[k] for k in range(3))
            y = sum(p[k]*arriba[k] for k in range(3))
            proy.append((round((x-cx)*escala+ancho/2),
                         round((cy-y)*escala+alto/2)))
        a, b, c = pts
        ab = tuple(b[k]-a[k] for k in range(3))
        ac = tuple(c[k]-a[k] for k in range(3))
        cross = (ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],
                 ab[0]*ac[1]-ab[1]*ac[0])
        if max(map(abs,cross)) < 1e-12:
            continue
        normal = unit(cross)
        brillo = .62 + .30*abs(sum(normal[k]*luz[k] for k in range(3)))
        color = tuple(round(min(255, canal*brillo)) for canal in base)
        lapiz.polygon(proy, fill=color)
    return imagen


def generar():
    doc = App.openDocument(str(FCSTD))
    try:
        fijos = [
            (obj.Name, obj.Shape, _color_fijo(obj.Name))
            for obj in piezas(doc.SemialaD)
            if obj.Name.startswith(PREFIJOS_FIJOS)
        ]
        # Mantener W7 visible aunque un cambio de nombres futuro use otra clase
        # de objeto: la selección se basa en nombre dentro de SemialaD, no índice.
        if not fijos:
            raise ValueError("SemialaD no contiene piezas con los prefijos esperados")
        mecanismo = [
            (obj.Name, obj.Shape, _color_mecanismo(obj.Name))
            for obj in piezas(doc.TrenAbajo)
            if obj.Name.endswith("PrincipalDAbajo")
        ]
        if not mecanismo:
            raise ValueError("TrenAbajo no contiene sólidos guardados")

        panel1 = renderizar(fijos + mecanismo, (1, -1, 1), 900, 610)
        # En este panel sólo entran objetos fijos de SemialaD: ningún sólido de
        # TrenAbajo, incluida la carcasa gris CajaPrincipalDAbajo.
        panel2 = renderizar(fijos, (.12, -.35, -1), 900, 610)

        ancho, alto = 1860, 880
        imagen = Image.new("RGB", (ancho, alto), "#f1f4f6")
        d = ImageDraw.Draw(imagen)
        titulo = ImageFont.truetype("DejaVuSans.ttf", 25)
        subtitulo = ImageFont.truetype("DejaVuSans.ttf", 18)
        cuerpo = ImageFont.truetype("DejaVuSans.ttf", 15)
        d.text((28, 16), "Curare 40  |  Montaje E-flite EFLG330 · ala derecha",
               fill="#172f40", font=titulo)
        for x, encabezado, detalle, panel in (
            (20, "1 · Ensamble 3/4", "Mecanismo desplegado; alas sin piel",
             panel1),
            (940, "2 · Intradós", "Sólo piezas fijas de SemialaD; mecanismo oculto",
             panel2),
        ):
            d.text((x+10, 58), encabezado, fill="#172f40", font=subtitulo)
            d.text((x+10, 84), detalle, fill="#52636d", font=cuerpo)
            imagen.paste(panel, (x, 112))

        nombres = [nombre for nombre, _, _ in fijos]
        texto = "SemialaD · carriles, costillas W6–W8 y refuerzos W15–W18: " + ", ".join(nombres)
        lineas = wrap(texto, width=145, break_long_words=False, break_on_hyphens=False)
        for i, linea in enumerate(lineas[:3]):
            d.text((28, 738+i*22), linea, fill="#344b59", font=cuerpo)
        d.text((28, 818),
               "Carcasa gris del motor = CajaPrincipalDAbajo; sólo aparece en el panel 1.",
               fill="#52636d", font=cuerpo)
        imagen.save(SALIDA)
    finally:
        App.closeDocument(doc.Name)
    return SALIDA


def _color_fijo(nombre):
    if nombre.startswith(("W15", "W16", "W17", "W18", "Placa")):
        return (205, 105, 54)
    if nombre.startswith("CarrilTren"):
        return (67, 145, 192)
    if nombre.startswith("Caja"):
        return (195, 75, 53)
    if nombre.startswith(("W6", "W7", "W8")):
        return (190, 151, 101)
    return (144, 160, 168)


def _color_mecanismo(nombre):
    if nombre.startswith("Rueda"):
        return (42, 48, 53)
    if nombre.startswith("Caja"):
        return (145, 153, 157)
    return (76, 91, 101)


if __name__ == "__main__":
    print(generar())
