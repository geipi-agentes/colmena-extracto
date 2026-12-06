#!/usr/bin/env python3
"""colmena_health.py — latido de las abejas, con silencio cuando todo va bien.

Envuelve `heartbeat.py` (que ya sabe leer el registro de jobs) y aplica la
convencion de `--no-agent`: **stdout vacio = silencio**. Una alerta que llega
todas las noches con el mismo texto deja de ser una alerta.

Uso: colmena_health.py [--force]
     --force  imprime el informe completo aunque no haya alertas (para revisar a mano)

Exit: 0 el latido se midio (sano o no) · 2 con --strict si hay abejas caidas ·
      1 si no se pudo medir. Rojo solo para lo roto: las alertas viajan por stdout.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

VAULT = Path(__file__).resolve().parents[3]
HEARTBEAT = VAULT / "60-Operaciones" / "Colmena" / "Scripts" / "heartbeat.py"


def main(argv: list[str]) -> int:
    if not HEARTBEAT.exists():
        print(f"colmena_health: falta {HEARTBEAT}")
        return 1
    try:
        p = subprocess.run([sys.executable, str(HEARTBEAT), str(VAULT), "--all-profiles"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           timeout=180, cwd=str(VAULT))
    except (subprocess.TimeoutExpired, OSError) as e:
        print(f"colmena_health: no pudo medir ({type(e).__name__}: {e})")
        return 1

    salida = (p.stdout or "") + (p.stderr or "")
    alertas = [l.strip() for l in salida.splitlines()
               if l.strip().startswith("- **")]
    total = next((l for l in salida.splitlines() if "Total alertas" in l), "")

    estricto = "--strict" in argv
    if "--force" in argv:
        print(salida.strip())
        return (2 if estricto and alertas else 0)

    if not alertas:
        return 0  # silencio: nada que contar

    print(f"Colmena: {len(alertas)} abeja(s) sin respuesta reciente")
    for a in alertas:
        print(f"  {a.lstrip('- ')}")
    if total:
        print(f"({total.strip()})")
    print("Heartbeat: 60-Operaciones/Colmena/Scripts/heartbeat.py · mapa: MODELO-MAPA-DINAMICO.json")
    return 2 if estricto else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))