"""Crea una semilla P1S nueva desde el kit cuya procedencia está verificada."""

import argparse
import csv
import shutil
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "P1S"
EXPECTED_SHA256 = "8daf73415b50bb26da346da3a4aac2dd28e9e41d32957af1e41c0ea8921d90ba"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--studio", type=Path, required=True)
    parser.add_argument("--machine", type=Path, required=True)
    parser.add_argument("--process", type=Path, required=True)
    parser.add_argument("--filament", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, default=Path("/tmp/opencode/curare-planchas"))
    args = parser.parse_args()

    origen = KIT / "origen.txt"
    if not origen.is_file() or EXPECTED_SHA256 not in origen.read_text(encoding="utf-8"):
        raise SystemExit(f"Kit P1S no publicado con SHA-256 esperado: {EXPECTED_SHA256}")
    indice = KIT / "piezas.csv"
    with indice.open(newline="", encoding="utf-8") as f:
        piezas = list(csv.DictReader(f))
    if not piezas or len({p["stl"] for p in piezas}) != len(piezas):
        raise SystemExit("Índice P1S vacío o con rutas STL duplicadas")

    args.scratch.mkdir(parents=True, exist_ok=True)
    entradas = args.scratch / "semilla-input-final"
    if entradas.exists():
        raise SystemExit(f"No se sobrescribe el staging existente: {entradas}")
    entradas.mkdir(parents=True)
    stls = []
    for pieza in piezas:
        cantidad = int(pieza["cantidad"])
        if cantidad < 1:
            raise SystemExit(f"Cantidad no válida: {pieza}")
        fuente = KIT / pieza["stl"]
        if not fuente.is_file():
            raise SystemExit(f"Falta STL del kit verificado: {fuente}")
        stls.append(str(fuente))
        for copia in range(2, cantidad + 1):
            repetidos = entradas / f"copia_{copia}"
            repetidos.mkdir(exist_ok=True)
            destino = repetidos / fuente.name
            shutil.copy2(fuente, destino)
            stls.append(str(destino))

    semilla = args.scratch / "semilla_nueva.3mf"
    if semilla.exists():
        raise SystemExit(f"No se sobrescribe la semilla existente: {semilla}")
    cmd = [
        str(args.studio.resolve()), "--datadir", str((args.scratch / "config-bambu").resolve()),
        "--arrange", "0", "--orient", "0",
        "--load-settings", f"{args.machine.resolve()};{args.process.resolve()}",
        "--load-filaments", str(args.filament.resolve()),
        "--export-3mf", str(semilla), *stls,
    ]
    subprocess.run(cmd, check=True, cwd=args.scratch)
    if not semilla.is_file() or semilla.stat().st_size == 0:
        raise SystemExit(f"Bambu Studio no generó la semilla: {semilla}")
    print(f"Semilla nueva: {semilla} ({len(stls)} objetos importados)")


if __name__ == "__main__":
    main()
