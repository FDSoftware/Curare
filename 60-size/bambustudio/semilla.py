"""Importar las mallas como objetos independientes en Bambu Studio para P1S."""
import argparse
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile


def perfil(ruta):
    # El CLI no resuelve por sí solo la herencia (deja una cama genérica de 200 mm).
    datos = json.loads(ruta.read_text())
    base = datos.pop("inherits", None)
    completo = perfil(ruta.with_name(base+".json")) if base else {}
    for nombre in datos.pop("include", []):
        completo.update(perfil(ruta.with_name(nombre+".json")))
    return completo | datos


def generar(studio, kit, perfiles):
    for tipo, nombre in (("machine", "Bambu Lab P1S 0.4 nozzle"),
                         ("process", "0.20mm Standard @BBL X1C"),
                         ("filament", "Bambu PLA Basic @BBL P1S 0.4 nozzle")):
        config = perfil(perfiles/tipo/(nombre+".json"))
        (kit/(tipo+".json")).write_text(json.dumps(config))
    piezas = json.loads((kit/"piezas.json").read_text())
    archivos = ["stl/"+p["pieza"]+".stl" for p in piezas]
    subprocess.run([studio, "--datadir", str(kit/"config"), "--arrange", "0", "--orient", "0",
                    "--load-settings", "machine.json;process.json", "--load-filaments", "filament.json",
                    "--export-3mf", str(kit/"semilla.3mf"), *archivos], cwd=kit, check=True)
    with ZipFile(kit/"semilla.3mf") as z:
        datos = json.loads(z.read("Metadata/project_settings.config"))
        assert datos["printer_settings_id"] == "Bambu Lab P1S 0.4 nozzle"
        assert datos["printable_area"] == ["0x0", "256x0", "256x256", "0x256"]
        assert datos["printable_height"] == "250" and len(datos["machine_start_gcode"]) > 1000
        assert len([s for s in z.namelist() if s.startswith("3D/Objects/")]) == len(piezas)
    print(datos["printer_settings_id"], datos["filament_settings_id"], len(piezas), "objetos")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("studio", type=Path)
    cli.add_argument("kit", type=Path)
    cli.add_argument("--perfiles", type=Path, default=Path.home()/".config/BambuStudio/system/BBL")
    args = cli.parse_args()
    generar(args.studio.resolve(), args.kit.resolve(), args.perfiles)
