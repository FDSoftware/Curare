"""Guía local para identificar los tramos al retirarlos de cada plancha."""
import argparse
from base64 import b64encode
import csv
from html import escape
from pathlib import Path
from zipfile import ZipFile

from proyecto import ARCHIVO


def mapa(kit):
    with (kit/"planchas.csv").open() as f:
        piezas = list(csv.DictReader(f))
    with (kit/"consumo.csv").open() as f:
        placas = list(csv.DictReader(f))
    html = ["""<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Curare 60 · Mapa de planchas P1S</title>
<style>
body{max-width:1040px;margin:auto;padding:1rem;font:16px system-ui;color:#15364a}
h1,h2{margin-bottom:.4em}a{color:#165974}
nav{display:flex;flex-wrap:wrap;gap:.35rem}nav a{background:#e9f2f5;padding:.35em}
section{break-inside:avoid;margin-top:2rem;border-top:2px solid #286889}
div{display:flex;flex-wrap:wrap;align-items:flex-start;gap:1em}
svg{width:min(100%,512px);height:auto}ol{margin:0;line-height:1.5;font-size:15px}
li::marker{font-weight:bold;color:#a13b05}li.ref{color:#666}
@media print{nav,section a{display:none}section{break-before:page}svg{width:52%}ol{font-size:10pt}}
</style><body id="inicio"><h1>Curare 60 Hybrid · P1S · 1:1</h1>
<p>Vista desde arriba, cortador en gris abajo a la izquierda. Identificá cada tramo antes
de levantarlo. I = izquierda, D = derecha en el sentido de vuelo. Buscá por nombre con Ctrl+F.</p><nav>"""]
    html.extend(f'<a href="#p{i}">{i:02}</a>' for i in range(1, len(placas)+1))
    html.append("</nav>")
    with ZipFile(kit/ARCHIVO) as z:
        for p in placas:
            i = int(p["plancha"])
            horas, minutos = divmod(round(int(p["tiempo_s"])/60), 60)
            img = b64encode(z.read(f"Metadata/plate_{i}.png")).decode()
            html.append(f"""<section id="p{i}"><h2>{i:02} · {escape(p['etapa'])}</h2>
<p>{p['impresiones']} objetos imprimibles · {p['PLA_g']} g de PLA · {horas} h {minutos:02} min
 · <a href="#inicio">Índice</a></p><div><svg viewBox="0 0 512 512">
<image width="512" height="512" href="data:image/png;base64,{img}"/>""")
            lista = []
            for n, t in enumerate((t for t in piezas if t["plancha"] == str(i)), 1):
                x, y = 2*int(t["centro_x_mm"]), 512-2*int(t["centro_y_mm"])
                ref = t["imprimir"] == "no"
                color = "#637078" if ref else "#a13b05"
                html.append(f'<g transform="translate({x},{y})"><circle r="11" fill="{color}" stroke="white"/>'
                            f'<text y="4" text-anchor="middle" font-size="12" fill="white">{n}</text></g>')
                lista.append(f'<li class="ref">{escape(t["objeto"])} · solo referencia</li>' if ref
                             else f'<li>{escape(t["objeto"])}</li>')
            html.extend(["</svg><ol>", *lista, "</ol></div></section>"])
    (kit/"mapa.html").write_text("\n".join(html+["</body></html>"]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kit", type=Path)
    mapa(cli.parse_args().kit)
