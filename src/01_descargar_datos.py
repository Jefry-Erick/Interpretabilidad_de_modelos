"""
01_descargar_datos.py
Descarga los microdatos de la Encuesta Nacional Agropecuaria (ENA) 2024 del INEI.

Se necesita el módulo 973-Modulo1895, que contiene la sección 200AB:
"Superficie cosechada, superficie sembrada, producción y destino de los cultivos
cosechados". El archivo se guarda en data/raw/ (no se versiona en git).

Uso:
    python src/01_descargar_datos.py
"""
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import DIR_RAW  # noqa: E402

MODULO = "973-Modulo1895"
URL = f"https://proyectos.inei.gob.pe/iinei/srienaho/descarga/CSV/{MODULO}.zip"


def descargar_directo(destino: Path) -> bool:
    """Intenta descargar el ZIP del módulo directamente desde el INEI."""
    try:
        print(f"[i] Descargando {URL}")
        with urllib.request.urlopen(URL, timeout=60) as r, open(destino, "wb") as f:
            while True:
                bloque = r.read(1 << 20)
                if not bloque:
                    break
                f.write(bloque)
        return destino.exists() and destino.stat().st_size > 0
    except Exception as e:  # noqa: BLE001
        print(f"[!] Descarga directa falló: {e}")
        return False


def descargar_con_cli(destino: Path) -> bool:
    """Alternativa: usa la herramienta inei-microdatos (pip install inei-microdatos)."""
    try:
        print("[i] Intentando con la herramienta inei-microdatos ...")
        subprocess.run(
            ["inei-microdatos", "download", "--survey", "ena",
             "--year-min", "2024", "--year-max", "2024",
             "--format", "CSV", "--dest", str(DIR_RAW)],
            check=True,
        )
    except Exception as e:  # noqa: BLE001
        print(f"[!] La herramienta inei-microdatos falló: {e}")
        return False
    # el CLI guarda en data/raw/ENCUESTA NACIONAL AGROPECUARIA/2024/Anual/
    for z in DIR_RAW.rglob(f"{MODULO}.zip"):
        if z != destino:
            destino.write_bytes(z.read_bytes())
    return destino.exists()


def main():
    DIR_RAW.mkdir(parents=True, exist_ok=True)
    destino = DIR_RAW / f"{MODULO}.zip"
    if destino.exists() and destino.stat().st_size > 0:
        print(f"[=] Ya existe: {destino}")
        return
    if not descargar_directo(destino):
        if not descargar_con_cli(destino):
            print("[X] No se pudo descargar el módulo. Revisa tu conexión.")
            sys.exit(1)
    print(f"[OK] Descargado: {destino} ({destino.stat().st_size/1e6:.1f} MB)")


if __name__ == "__main__":
    main()
