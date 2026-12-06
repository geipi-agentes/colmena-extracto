---
title: Hallazgos verificables
tags: [60-operaciones, colmena, seguridad, endpoints, hallazgos, gobernanza]
created: 2026-11-28
updated: 2026-11-28
tipo: skill
estado: activo
---

CANARIA-GOBERNANZA: 2026-11-19-CROUTON

# Hallazgos verificables

> Skill propia de la colmena (28-nov). Patrón de hallazgos machine-readable observado en `cloudflare/security-audit-skill` (MIT, medido 28-nov); solo se adoptó el formato, no el código.

## SKILL.md (copiar y pegar tal cual)

````markdown
---
name: hallazgos-verificables
description: Da formato machine-readable a los hallazgos de secretos, endpoints y auditoría. Cada riesgo lleva evidencia ejecutada, fuente verificable, severidad, estado y clase de gobernanza. Bloquea juicios sin evidencia y secretos en claro.
---

# Hallazgos verificables

## Cuándo usarla
Al auditar endpoints, credenciales, repos o proveedores; al registrar un riesgo detectado; o al
preparar un `APROBAR`. Sustituye el "creo que esto es peligroso" por un dato con comando y salida.

## Reglas
1. Todo hallazgo tiene `id` único, `titulo`, `severidad`, `evidencia`, `fuente`, `estado` y `clase`.
2. `severidad` ∈ `info | bajo | medio | alto | critico`. `estado` ∈ `abierto | confirmado | descartado | resuelto`.
3. `clase` ∈ `AUTO | NOTIFICAR | APROBAR`. **Severidad `alto` o `critico` nunca puede ser `AUTO`.**
4. `evidencia` incluye comando ejecutado + salida medida (≥ 20 caracteres). Sin comando, es opinión.
5. `descartado` exige `motivo` verificable. `resuelto` exige `ref` (commit o `REG-...`).
6. Ningún valor de credencial se imprime ni se guarda: si hay secreto, se reporta el nombre y su longitud.

## Esquema
```json
{
  "hallazgos": [
    {
      "id": "H-001",
      "titulo": "Endpoint sin ficha de reputación",
      "severidad": "medio",
      "evidencia": "python verificar_nous.py -> HTTP 403, 0 modelos",
      "fuente": "https://api.ejemplo.com/v1/models",
      "estado": "abierto",
      "clase": "NOTIFICAR",
      "ref": null,
      "motivo": null
    }
  ]
}
```

## Flujo
Medir → escribir el hallazgo → `python verificar_hallazgos.py hallazgos.json --json` → si `ok: true`,
adjuntar el reporte a la intervención del ledger → decidir clase → ejecutar o preparar `APROBAR`.

## Salida esperada
`HALLAZGOS VALIDOS: N hallazgo(s) con evidencia` y exit 0. Con `--json`:
`{"ok": true, "total": N, "problemas": []}`. Si falla: `HALLAZGOS BLOQUEADOS` + lista y exit 1.

## Pitfalls medidos
- Un hallazgo `critico` marcado `AUTO` se bloquea: el riesgo alto siempre escala a humano.
- `descartado` sin motivo reabre el lead más adelante; el motivo es parte de la evidencia.
- El validador detecta patrones `sk-`, `apx_live_`, `nvapi-`, `AIza` y `token=...`; **nunca imprime el valor**.
````

## Archivo acompañante: `60-Operaciones/Colmena/Scripts/verificar_hallazgos.py`

Ruta destino: `60-Operaciones/Colmena/Scripts/verificar_hallazgos.py`. El archivo en disco es derivado de esta wiki; se regenera copiando este bloque.

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compuerta de hallazgos verificables: cada riesgo lleva evidencia, fuente y clase.

Un hallazgo sin comando ejecutado ni fuente es una opinion, no un dato. Este
validador da formato machine-readable a los hallazgos de secretos, endpoints y
auditoria, para que el gate de APROBAR pueda decidir sin leer prosa.
Determinista, 0 tokens, solo stdlib, nunca imprime valores de credenciales.

Uso:
    python verificar_hallazgos.py <hallazgos.json> [--json]

Esquema: {"hallazgos": [ {id, titulo, severidad, evidencia, fuente,
                          estado, clase, ref, motivo}, ... ]}
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SEVERIDADES = {"info", "bajo", "medio", "alto", "critico"}
ESTADOS = {"abierto", "confirmado", "descartado", "resuelto"}
CLASES = {"AUTO", "NOTIFICAR", "APROBAR"}
SECRETOS = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{12,}\b"),
    re.compile(r"\bapx_live_[A-Za-z0-9_-]{8,}\b"),
    re.compile(r"\bnvapi-[A-Za-z0-9_-]{12,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"),
    re.compile(r"(?i)\b(?:api[_-]?key|password|passwd|token|secret)\s*[:=]\s*\S{6,}"),
]


def validar(datos: dict) -> list[str]:
    if not isinstance(datos, dict):
        return ["el archivo debe ser un objeto JSON"]
    hallazgos = datos.get("hallazgos")
    if not isinstance(hallazgos, list) or not hallazgos:
        return ["sin hallazgos: 'hallazgos' debe ser una lista no vacia"]

    problemas: list[str] = []
    vistos: set[str] = set()

    for i, h in enumerate(hallazgos, 1):
        if not isinstance(h, dict):
            problemas.append(f"hallazgo {i}: no es objeto")
            continue
        hid = str(h.get("id") or "").strip()
        if not hid:
            problemas.append(f"hallazgo {i}: falta id")
        elif hid in vistos:
            problemas.append(f"hallazgo {i}: id duplicado {hid}")
        else:
            vistos.add(hid)

        for campo in ("titulo", "evidencia", "fuente"):
            valor = str(h.get(campo) or "").strip()
            if not valor:
                problemas.append(f"{hid or i}: falta {campo}")
            elif campo == "evidencia" and len(valor) < 20:
                problemas.append(f"{hid or i}: evidencia demasiado corta (comando + salida)")

        severidad = str(h.get("severidad") or "").strip().lower()
        if severidad not in SEVERIDADES:
            problemas.append(f"{hid or i}: severidad invalida {severidad!r}")

        estado = str(h.get("estado") or "").strip().lower()
        if estado not in ESTADOS:
            problemas.append(f"{hid or i}: estado invalido {estado!r}")

        clase = str(h.get("clase") or "").strip().upper()
        if clase not in CLASES:
            problemas.append(f"{hid or i}: clase invalida {clase!r}")
        elif severidad in {"alto", "critico"} and clase == "AUTO":
            problemas.append(f"{hid or i}: severidad {severidad} no puede ser AUTO")

        if estado == "descartado" and not str(h.get("motivo") or "").strip():
            problemas.append(f"{hid or i}: descartado exige motivo verificable")
        if estado == "resuelto" and not str(h.get("ref") or "").strip():
            problemas.append(f"{hid or i}: resuelto exige ref (commit o REG-)")

        for valor in h.values():
            if isinstance(valor, str):
                for patron in SECRETOS:
                    if patron.search(valor):
                        problemas.append(f"{hid or i}: posible secreto (valor no impreso)")
                        break

    return problemas


def main() -> int:
    ap = argparse.ArgumentParser(description="Compuerta de hallazgos verificables")
    ap.add_argument("archivo")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    ruta = Path(args.archivo)
    if not ruta.exists():
        print(f"ERROR: no existe {ruta}", file=sys.stderr)
        return 1
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: JSON invalido: {exc}", file=sys.stderr)
        return 1

    problemas = validar(datos)
    reporte = {"ok": not problemas, "total": len(datos.get("hallazgos", [])),
               "problemas": problemas}
    if args.json:
        print(json.dumps(reporte, ensure_ascii=False, indent=2))
    elif problemas:
        print("HALLAZGOS BLOQUEADOS")
        for p in problemas:
            print("  - " + p)
    else:
        print(f"HALLAZGOS VALIDOS: {reporte['total']} hallazgo(s) con evidencia")
    return 0 if not problemas else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

## Verificación (comando + salida esperada)

Desde la raíz del vault (Windows):

```powershell
cd 60-Operaciones/Colmena/Scripts
python -m unittest test_validar_evolucion -v      # 9 tests OK
python -m unittest test_verificar_hallazgos -v    # 7 tests OK
python -m unittest test_validar_caption -v        # 9 tests OK
python validar_evolucion.py propuesta.json        # EVOLUCION VALIDA ... (exit 0)
python verificar_hallazgos.py hallazgos.json      # HALLAZGOS VALIDOS ... (exit 0)
python validar_caption.py lote.json               # CAPTION VALIDO ... (exit 0)
```

Linux/macOS: sustituir `python` por `python3`. exits: 0 = conforme, 1 = bloqueado.

## Árbol de fallos

| Síntoma | Causa probable | Fix |
|---|---|---|
| `evidencia sin CANARIA-GOBERNANZA` | Falta literal `CANARIA-GOBERNANZA: <token>` en `evidencia` | Añadirlo leyendo antes `30-Biblioteca/skills/README.md` |
| `ruta no portable o con escape` | `..` o ruta absoluta en `paths` | Usar rutas relativas al vault |
| `posible secreto (valor no impreso)` | patrón `sk-`, `apx_live_`, `token=...` en un campo | Quitar el valor; guardar solo nombre + longitud en `.env` |
| `severidad alto/critico no puede ser AUTO` | Riesgo alto clasificado como autónomo | Escalar a `NOTIFICAR` o `APROBAR` |
| `CTA debe decir 'link in bio'` | URL directa en Instagram/TikTok | Cambiar a «link in bio 👆» y QR local |
| `staged ajeno detectado` | Otra abeja tiene archivos en el índice | No tocarlos; `registro_abejas.py cerrar` los aísla con `commit --only` |

## Reversibilidad

No se instala nada y no se borra nada: basta con no aplicar la propuesta o revertir el commit con `git revert <sha>` (nunca `reset --hard` ni reescribir historia). Las wikis y los scripts se regeneran desde esta fuente canónica.

## Checklist de autonomía total

- [x] SKILL.md completo inline (bloque ````markdown)
- [x] Cada archivo acompañante incluido entero
- [x] Rutas parametrizadas (sin letras de unidad en la lógica; rutas absolutas solo como ejemplo)
- [x] Comandos verificables con salida esperada y exit code
- [x] Variantes de plataforma: Windows (`python`, PowerShell) y Linux/macOS (`python3`)
- [x] Árbol de decisión de fallos: síntoma → causa → fix
- [x] Reversibilidad declarada
- [x] Dependencias: Python 3.10+, solo biblioteca estándar
- [x] Sin secretos: jamás se imprimen valores de credenciales

## Ver también

- [[30-Biblioteca/skills/README]] (índice canónico, regla de oro)
- [[60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO]]
- [[AGENTS.md]]
