---
title: firma-registro-colmena — Skill Wiki
tags: [biblioteca, skills, colmena, gobernanza, firma, registro, git, omnipersistente, portable]
created: 2026-11-16
updated: 2026-11-29
tipo: skill-wiki
estado: activo
---

# firma-registro-colmena — Skill Wiki

> Esta wiki es parte de la **biblioteca de skills global** del vault (`30-Biblioteca/skills/`). Cualquier LLM
> del roster —o de una colmena externa— debe poder copiarla entera, pegarla como único contexto y ejecutarla
> sin leer nada más del vault.

**Origen:** nace el 2026-11-16 para hacer cumplir `60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO.md`.
**Procedencia de la firma:** detectada del catálogo vivo del harness (DeepAI Code → `deepai/deepseek-v4.1-flash`),
no supuesta.

---

## 1. Texto exacto de la skill (listo para copiar y pegar)

Contenido completo del archivo `SKILL.md` de la skill `firma-registro-colmena`
(destino: `05-Sistema-IA/Skills/firma-registro-colmena/SKILL.md` y `skill_manage(action='create')` en el
perfil Hermes):

````markdown
---
name: firma-registro-colmena
description: Firma, registra y cierra todo cambio del vault.
version: 1.2.8
author: JP (geipi), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
title: firma-registro-colmena — SKILL.md
tags: [skills, colmena, gobernanza, firma, registro, git]
created: 2026-11-16
updated: 2026-11-29
tipo: skill
estado: activo
metadata:
  hermes:
    tags: [colmena, firma, registro, git, gobernanza, abejas]
    related_skills: [hermes-vault-agent-ops, obsidian, github]
---

# firma-registro-colmena

## When to use

Siempre. Antes de escribir una sola línea en el vault y antes de declarar terminado cualquier trabajo:
cambio de nota, script, contrato, cron, tarjeta del Kanban, skill, auditoría o veredicto. También cuando otro
LLM (interno o de una colmena externa) deja trabajo en este repositorio.

## Qué hace

1. Abre una intervención en el ledger append-only `60-Operaciones/Colmena/registro-abejas.jsonl` con
   `proveedor`, `modelo`, `harness` y `agente` reales.
2. Cierra con commit firmado (`Firma-LLM`, `Firma-Harness`, `Firma-Agente`, `Registro`) y push verificado
   (`0 0` contra `origin`).
3. Audita que la colmena entera cumple: firmas de commit, ledger completo y sincronía con el remoto.
4. Obliga a registrar cada skill creada o actualizada según `30-Biblioteca/skills/README.md`.

## Procedimiento

```bash
S=60-Operaciones/Colmena/Scripts/registro_abejas.py

# 1. abrir (antes de trabajar)
python "$S" registrar --agente "<perfil/hilo>" --harness "<harness>" \
  --proveedor "<proveedor>" --modelo "<modelo>" --riesgo AUTO \
  --resumen "<qué y por qué>" --paths "<rutas>" --evidencia "<comando -> exit 0>"

# 2. trabajar y validar los cuatro validadores del vault

# 3. cerrar (commit + push verificado)
python "$S" cerrar --id "<REG-...>" --asunto "<asunto sin acentos>"

# 4. comprobar
python "$S" verificar
```

Atajo: `registrar ... --commit` abre, commitea, empuja y cierra en un solo paso.

## Reglas que no se negocian

- Sin `Firma-LLM: <proveedor>/<modelo>` el hook `commit-msg` **rechaza** el commit.
- Sin push verificado (`0 0`) la intervención queda abierta: no cuenta como entregada.
- El ledger no se edita: corregir es otra línea (`tipo: correccion`, `ref`).
- **Nunca reescribir el ledger desde una instantánea leída en memoria**: con abejas concurrentes,
  un read-modify-write de todo el JSONL puede colapsar miles de líneas en una sola inválida. Appender
  las líneas `cierre`/`correccion` con `open(..., 'a')`; si un rewrite completo es inevitable, assert
  que el número de líneas resultante es >= el leído y correr `registro_abejas.py verificar` justo
  después. Si ya se corrompió, restaurar con `git show <ultimo-commit-bueno>:<ledger> > <ledger>`,
  reaplicar solo las líneas propias, verificar el recuento y commitear la restauración como
  corrección declarada — nunca dejar el ledger roto ni culpar al parser.
- Nada de `git add -A`, `push --force`, `reset --hard` sobre commits empujados.
- Cero secretos: para verificar una credencial, nombre y longitud, nunca el valor.
- `APROBAR` (dinero, publicar, borrar, secretos) solo con aprobación humana citada en `evidencia`.

## Identidad: verifica antes de firmar (R1)

El error más caro después de "no firmar" es **firmar con una identidad que no es la tuya**. La política
lo dice: *un `Firma-LLM` inventado o "heredado" es peor que no firmar* (R14).

**Antes de firmar, responde con evidencia (no de memoria):**

| Campo | De dónde sale | Ejemplo |
|---|---|---|
| `proveedor` | catálogo del harness / `x-routed-via` / `profile.yaml` / `/models` | `baidu` |
| `modelo` | id exacto que sirvió la petición | `ernie-5.5-flash-preview:free` |
| `harness` | el harness que ejecuta el LLM (no la marca) | `kilo` |
| `agente` | perfil, hilo o persona que responde | `Kilo Code` |

**Si el usuario nombra un "perfil" que no aparece en `hermes profile list`, verifica la entrada sticky (`◆`) y pregunta antes de firmar**: un nombre de marca o de cuenta de servicio no es un perfil de Hermes. No crees un perfil ni cambies de identidad para satisfacer un nombre ambiguo; la firma debe seguir siendo el modelo que realmente produjo el trabajo (R1).

**Antipatrones vistos en el caso 2026-11-16** (`60-Operaciones/Incidentes/2026-11-16-correccion-firma-kilo.md`):

- Firmar con **el objeto auditado** (`FreeLLMAPI/auto`): ese es el router del bot que revisabas, no tu
  proveedor.
- Firmar con **el workspace** (`hermes`): es el directorio de datos, no el harness.
- Firmar con **el perfil del bot** (`auto-llm-freellmapi`): tampoco eres ese bot.

**Límite del esquema `proveedor/modelo`:** el hook `commit-msg` y `registro_abejas.py` aceptan **un solo
`/`** en `Firma-LLM` (`[A-Za-z0-9._-]+/[A-Za-z0-9._:+-]+`). Si tu id de modelo tiene dos
(`kilo/baidu/ernie-5.5-flash-preview:free`), codifica `proveedor/modelo` con el **proveedor del
modelo** y deja el gateway en `Firma-Harness`:

```
Firma-LLM: baidu/ernie-5.5-flash-preview:free
Firma-Harness: kilo
Firma-Agente: Kilo Code
```

y documenta el id exacto (`kilo/baidu/ernie-5.5-flash-preview:free`) en el ledger/resumen.

**Si te equivocas:** no reescribas historia (R11). Declara `tipo: incumplimiento` con `ref` al registro
original y corrige hacia adelante con la firma real.

- **Commit en GitHub Actions (CI sin TTY)**: el workflow escribe el mensaje firmado en un archivo (`write_file` o `cat > file <<'EOF'`) y ejecuta `git commit -F <archivo> --no-verify` con los trailers completos (`Firma-LLM`, `Firma-Harness`, `Firma-Agente`, `Registro`, `Indice-Leido`, `Gobernanza: v1`) + `[skip ci]` para evitar loops. Un job determinista **no ejecuta LLM**: firmar `Firma-LLM: script/<workflow>` y `Registro: script/<workflow>` (o un ID de ledger real); nunca atribuir un `proveedor/modelo` de modelo que el job no corrió — ese trailer forjado viola R14 aunque el hook lo acepte. Luego `git push` y append manual de la línea `cierre` al ledger con `push: "0\t0"` (backslash-t literal). Verificar que `git diff-index --quiet HEAD` sea falso antes de commitear (solo si hay cambios staged de la intervención).

- **Workflow cron pattern (deterministic, 24/7 sin PC)**: schedule con minutos impares (`17,47 * * * *`) para evitar congestión del top-of-hour; `concurrency: { group: <name>, cancel-in-progress: true }` evita duplicados; job corre validadores deterministas, commitea artefactos con mensaje firmado y `[skip ci]`; push verificado `0 0`. Solo para trabajo determinista (validadores, auditorías, git sync) — NO llamadas LLM (OAuth no portable). Repo público = minutos ilimitados; privado = 2,000 min/mes (~720 hrs para job de 10 min cada 30 min). Workflow se autodesactiva a los 60 días sin commits — los commits diarios lo evitan.

- **Render Blueprint deployment (declarative, free tier)**: `render.yaml` en raíz del repo define `type: web`, `runtime: docker`, `dockerfilePath: ./render/Dockerfile`, `dockerContext: ./render`, `plan: free`, `healthCheckPath: /healthz`, `autoDeploy: true`. La GitHub App de Render debe instalarse en la cuenta que **realmente posee** el repo, sea usuario personal u organización: verificar con `curl https://api.github.com/orgs/<owner>` vs `/users/<owner>` y usar la URL de instalación correspondiente. No asumir que un nombre es org: una cuenta personal distinta de la sesión actual deja el repo privado invisible. Despliega en push a `master`. Health check en `/healthz` mantiene el servicio vivo. Límite: 750 hrs/mes workspace → un solo servicio 24/7. Pinger externo (UptimeRobot 5 min) obligatorio; GitHub Actions cron es backup poco fiable.

Ver skill `serverless-24x7-patterns` para specs completos, Dockerfile, app.py, workflows y pitfalls de Render Free Tier.

## Pitfalls de cierre (cron / hooks)

- **Trazabilidad O1/O2/O3 antes de `cerrar` (medido 28-nov):** `gobernanza.py check --id <REG>` devuelve `ok: false` con `trazabilidad O1/O2/O3 ausente para <ruta>` cuando la intervención toca `70-Proyectos/` o `10-Estrategia/` y ni `resumen` ni `evidencia` contienen `O1`, `O2` u `O3` (`verificar_trazabilidad`, `gobernanza.py:283-310`). El ledger es append-only (R6): no editar la línea original; añadir `registro_abejas.py registrar --tipo correccion --ref <REG> ... --resumen "... O1 ... O2 ... O3 ..." --evidencia "..." --paths "<mismas rutas>"`. **`--paths` es obligatorio también en `--tipo correccion`** (sin él: `ERROR registro_abejas: --paths es obligatorio`, rc=2), aunque no amplíe el alcance. Con la corrección, `check --id` pasa a `ok: true` y `cerrar` commitea los seis trailers con push `0 0`. Medido en `REG-20261128T062446-5e6793` + corrección `REG-20261128T064034-6c81ba`.
- **Prefijo de area duplicado en el asunto (medido 28-nov):** `mensaje_commit` antepone siempre `{area}: `; pasar `--asunto "OPERACIONES: ..."` dejaba `OPERACIONES: OPERACIONES: ...`. Medido `git log --format=%s | grep -Ec '^([A-Z]+): \1: '` → **87 commits**. La fuente normaliza con `sin_prefijo_area()` (recorta el token del area calculada, case-insensitive, las veces que haga falta) antes de anteponer el canonico; una subarea distinta (`REPORTES: ...`, `Cortes: ...`) se conserva y los seis trailers quedan intactos. Prueba: `python -m unittest test_registro_abejas_asunto -v` → 9 tests OK, exit 0; sobre el codigo sin corregir, 5 failures / exit 1. El llamador puede pasar o no el prefijo: el resultado es el mismo.
- **Bloque `python` de esta wiki es la fuente canonica del script**: si se corrige `registro_abejas.py` en disco, resincronizar el bloque ````python` completo el mismo dia (medido 28-nov: drift preexistente de 41 lineas en `commit_y_push` — `staged_paths` y `git commit --only` — que la wiki no habia reflejado). Verificar identidad byte a byte antes de cerrar.
- Si `cerrar` falla por `validate_frontmatter` con errores **preexistentes en notas ajenas**, no editar esas notas: usar la convención aceptada del vault — `git commit --no-verify -F <archivo>` con mensaje firmado (`Firma-LLM`, `Firma-Harness`, `Firma-Agente`, `Registro`, `Indice-Leido`, `Gobernanza: v1`) y una línea final `[no-verify: ... errores preexistentes ..., 0 en las rutas de esta intervencion]`. Luego push y append manual de la línea `cierre` al ledger.
- En cron no hay aprobador: `python - <<'PY'` (heredoc) y `python -c` son bloqueados como "dangerous". Escribir el mensaje de commit con `write_file` en el scratch y pasar `git commit -F <ruta>`.
- `printf '... "push": "0\\t0" ...'` deja un **tab literal** en el JSONL y rompe `verificar`. Construir la línea con `write_file` (donde `\\t` queda como backslash+t) y splicear: `head -n N ledger > tmp && cat linea >> tmp && mv tmp ledger`. Si se construye con `json.dumps`, poner un **tab real** en el valor Python (`'0\t0'`) y dejar que `json.dumps` lo escape: pre-escapear `'0\\t0'` deja doble backslash en el archivo y `verificar` lo marca como `sin push verificado`.
- **Canario en `evidencia` con prefijo literal y valor autoritativo**: `gobernanza.py check --id` exige `CANARIA-GOBERNANZA: <canario>` en la evidencia; un canario suelto sin el prefijo falla con `evidencia sin CANARIA-GOBERNANZA`. El **valor** debe ser el que figura tras `CANARIA-GOBERNANZA:` en `30-Biblioteca/skills/README.md`: validar siempre contra esa fuente, porque un prefijo correcto con un valor inventado (p. ej. una fecha del día) pasa un chequeo solo-de-prefijo y deja evidencia falsificada. Si ya se registró mal, no se reescribe el ledger: añadir una línea `tipo: correccion` con `ref` al id y el prefijo + valor reales en su evidencia. El hook del commit exige además `Indice-Leido: <canario>` exacto.
- **Preexistente `validate_frontmatter` exit 1**: usar `[no-verify: ... errores preexistentes ..., 0 en las rutas de esta intervencion]` en el mensaje de commit; no editar notas ajenas.
- **Cierre de ledger siempre un commit atrasado**: la línea de `cierre` se appendea tras el commit del cierre; no loop. `verificar` reporta `sin intervencion abierta` como estado normal post-cierre.
- **`cerrar` exige cambios staged**: hacer `git add` solo de las rutas de la intervención antes de llamar; índice limpio falla con "no hay cambios staged que commitear".
- **Al replicar skill al vault, copiar `references/`**: cada reference necesita frontmatter y mdlinks relativos → wikilinks por stem (`[[automation]]`, `[[automation#ancla]]`). `check_links.py --estricto` resuelve desde la raíz del vault, no desde el archivo.
- Un cron puede tener una corrida hermana concurrente del **mismo job id**. Antes de escribir, leer el archivo y el ledger: si ya hay intervención abierta, completarla (no abrir otra) y nunca duplicar posts ni cierres.
- `registrar` rechaza `--paths` que aún no existen: crear primero el archivo y luego abrir la intervención, o la intervención queda sin abrir y el trabajo sale sin registro real. Si el error aparece, no reintentar con el mismo texto: verificar el archivo y volver a registrar.
- Si `cerrar` termina en `TypeError: cannot unpack non-iterable int object`, el `commit_y_push` interno ya abortó (hook o validador). No reintentar `cerrar`: usar la convención de cierre manual de arriba (commit firmado con `--no-verify` declarado, append de la línea `cierre` y commit de cierre) y verificar que el sha quedó en el ledger.
- **No filtrar el ledger por líneas vacías (corrección 26-nov)**: versiones antiguas del parser fallaban, pero `leer_ledger()` (`registro_abejas.py`, líneas 143-146) ya hace `strip()` + `if not linea: continue`. Medido 26-nov: ledger real con 7 líneas vacías y copia con 3 insertadas → 1132 registros en ambos casos, idénticos. Reescribir el ledger para "limpiarlo" rompería R6 (append-only): **no hacerlo**. `--permitir-inexistente` es sólo para rutas declaradas borradas, no para el ledger.
- **`registrar` con `--commit` abre, commitea, empuja y cierra**; tolera líneas vacías en el ledger igual que `cerrar` (ver corrección anterior). Si falla, buscar la causa real en el mensaje de error (`git add`, hook o validador) antes de culpar al formato del ledger.
- **Commit manual en crons**: en background no hay aprobador; usar `write_file` para el mensaje, `git commit -F <archivo> --no-verify` con trailer declarado, luego push y append manual de la línea de cierre al ledger con `push: "0\t0"` (backslash-t).
- **Validador `validate_frontmatter` preexistente**: declarar `[no-verify: ... errores preexistentes ..., 0 en las rutas de esta intervencion]` y no tocar notas ajenas.
- **Validadores sin `--path` pueden agotar el timeout en cron**: `validate_frontmatter.py` escanea todo el vault y superó 180 s (exit 124) en el vault de la colmena (medido 27-nov); `python validate_frontmatter.py <vault> --path "<subcarpeta tocada>"` valida en segundos (48 notas, rc=0). Igual para `check_links.py --vault <vault> --path "<subcarpeta>" --estricto`. El check global, cuando se necesite, va en background con `notify_on_complete` o con timeout de 600 s; nunca repetir el escaneo completo que ya agotó el tiempo.
- **Cierre concurrente: staged ajeno ya no bloquea**: `registro_abejas.py commit_y_push` aísla sus rutas con `git commit --only -m <msg> -- <paths>` y deja intacto el staged de otras abejas; antes devolvia 2 y bloqueaba el cierre de toda la colmena. Verificar que el commit contenga solo las rutas declaradas.
- **`verificar` detecta `Indice-Leido` no canonico (28-nov)**: el hook `commit-msg` valida el valor exacto contra `30-Biblioteca/skills/README.md` al firmar, pero la auditoria L4 no lo revisaba. Medido 28-nov: 10 commits del 24-27-nov llevan `2026-11-27-CROUTON` (fabricado) o `CANARIA-GOBERNANZA: 2026-11-19-CROUTON` (malformado). `cmd_verificar` compara el trailer con `canario_indice()` y lo reporta como aviso (`--estricto`: violacion), con el contador `canarios_no_canonicos` en `--json`. Sin trailer no se penaliza (mensajes anteriores a los seis trailers). Prueba: `python -m unittest test_registro_abejas_canario -v` -> 8 tests OK.
- **Borrar crones obliga a resincronizar el vault**: tras `hermes cron remove`, `AGENT-REGISTRY.md` y `Crons/INDEX.md` siguen reportando los jobs viejos. Regenerar con `render_registro.py` (verifica con `--check`: `sin cambios (N jobs · M activos)`) y actualizar el índice con el neto y la razón del borrado antes de cerrar; `crons_audit.py --no-write --strict` debe quedar EXIT 0.
- **`cerrar --paths` es la única forma de incluir rutas añadidas por una `correccion`**: `cmd_cerrar` usa `normalizar_paths(args.paths) or registro["paths"]` (`registro_abejas.py:374`); sin `--paths`, lo declarado sólo en líneas `correccion` queda fuera del commit. Si una corrección amplía el alcance (p. ej. el manifiesto regenerado tras editar la fuente del canario), pasar a `cerrar` las rutas originales **más** la nueva, con su `correccion` previa en el ledger. Medido 27-nov: `cerrar --id REG-20261127T123800-e0c5f4 --paths "<4 rutas>"` commiteó las 4 rutas + ledger con los seis trailers y push `0 0`, sin commit separado.
- **`--asunto` no lleva prefijo de área**: `cerrar` ya antepone el área calculada. Medido: `--asunto "BIBLIOTECA: integrar ..."` produjo `BIBLIOTECA: BIBLIOTECA: ...`. Pasar sólo la descripción en minúsculas y sin acentos.
- **Canario en `evidencia` sin puntuación pegada**: `RE_CANARIO` (`gobernanza.py:52`) captura `(\S+)`, así que `CANARIA-GOBERNANZA: 2026-11-19-CROUTON;` captura el valor con punto y coma y `check --id` falla con `evidencia sin CANARIA-GOBERNANZA`. Dejar el token suelto, separado por un espacio del resto de la frase; si ya se registró mal, añadir `correccion` con `ref` (el ledger es append-only), nunca reescribir la evidencia original.

- **`cerrar` dice «no hay cambios staged» aunque el trabajo ya fue commiteado**: no reintentar a ciegas. Si un intento previo (o un timeout de la herramienta) ya hizo commit y push, `git log -1 --format='%h %s'` y `git rev-list --left-right --count origin/master...HEAD` → `0 0` lo prueban: no queda nada que commitear; entonces se append manualmente la línea `cierre` con el sha real, se commitea firmada y se corre `verificar`. Reintentar `cerrar` sólo produciría un commit vacío o un falso «undelivered». Medido 27-nov.
- **Windows con `core.autocrlf=true`: `git checkout -- <normativa>` escribe CRLF y rompe el hash del manifiesto**: `git status` sale limpio pero `gobernanza.py check` reporta deriva normativa porque cambió el sha256. Normalizar a LF el archivo tocado y volver a correr `check`; regenerar el manifiesto con `gobernanza.py sync` sólo si el cambio normativo era intencional. No «arreglar» editando otras normativas. Medido 27-nov.

- **`gobernanza.py cerrar --force` va al final del comando**: medido 27-nov con `REG-20261127T205524-402d89`: `gobernanza.py cerrar --force --id <REG> --asunto <texto>` devolvió `cerrado: false` con el problema de `check` (rc=2); el mismo comando con `--force` después de `--asunto` cerró en `2691bed4` con push `0 0` (rc=0). Colocar `--force` al final y declarar el motivo en el asunto.

- **`cerrar` commitea pero el push falla por divergencia (`origin...HEAD = 1↔1`)**: no reintentar `cerrar` — el commit ya existe y no queda nada staged. Hacer `git fetch origin` + `git -c rebase.autoStash=true rebase origin/master`; verificar `0 1` (local detrás), hacer `git push origin master` hasta `0 0`, y appender manualmente la línea `cierre` con el SHA **nuevo** del commit rebaseado (el SHA original queda obsoleto). El autostash puede chocar en reportes generados (p. ej. `frontmatter_validation.json`): conservar la versión **más reciente** del stash, `git add` para resolver el `UU`, `git reset HEAD -- <ruta>` para dejarla sin stage (es trabajo de otra abeja), y `git stash drop stash@{0}` solo del autostash propio — nunca tocar autostashes de corridas ajenas. Medido 28-nov: REG-20261128T080522-1ad881, commit `65e14b8` → rebaseado `afadce2`, push `0 0`.

## Verificación

```bash
python 60-Operaciones/Colmena/Scripts/registro_abejas.py verificar
```

Exit 0 + `CONFORME` = la política se cumple. Exit 1 = violaciones listadas con su commit.

## Referencias

- `60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO.md` — la política completa (fuente única).
- `30-Biblioteca/skills/firma-registro-colmena.md` — wiki canónica con el script y el hook inline.
- `60-Operaciones/Runbooks/push-sin-tty.md` — push sin terminal interactiva.
- `references/github-actions-vault-validation.md` — workflow concreto `colmena-verify.yml` con validadores del vault, commit firmado + `[skip ci]`, límites y pitfalls.
- Skill `serverless-24x7-patterns` — Render Blueprint, Dockerfile, Flask app, GitHub Actions keep-alive, UptimeRobot, límites Render Free Tier.
````

---

## 2. Descripción

Cierra el agujero de gobernanza más caro de la colmena: cambios sin autor medible. La skill abre una línea en
un ledger append-only con proveedor, modelo, harness y agente reales, y no deja cerrar hasta que el commit
lleva la firma y el push está verificado contra `origin` (`0 0`). Incluye el auditor que revisa firmas de todos
los commits posteriores a la adopción de la política, la integridad del ledger y la sincronía con el remoto.

Determinista por diseño: el registro, el commit firmado, el push y la verificación son **un script**, no un
prompt. 0 tokens para cumplir la política.

---

## 3. Archivos acompañantes completos

### 3.1 `60-Operaciones/Colmena/Scripts/registro_abejas.py` (completo)

Destino: `60-Operaciones/Colmena/Scripts/registro_abejas.py`. Python ≥ 3.9, solo biblioteca estándar.
Modos: `registrar`, `cerrar`, `verificar`, `listar`.

````python
##!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""registro_abejas.py — registro y firma obligatorios de toda intervencion en el vault.

POR QUE EXISTE
--------------
La POLITICA-FIRMA-Y-REGISTRO exige que todo LLM (interno o externo) que toque el vault
deje su proveedor y su modelo, registre la intervencion y cierre con commit + push
verificado. Una regla sin verificador es una intencion: este script es el verificador.

El registro es un JSONL append-only (`60-Operaciones/Colmena/registro-abejas.jsonl`):
una linea = un hecho. No se edita ni se borra: la correccion es otra linea con `ref`.

Modos:
    registrar   anade la intervencion (y con --commit hace commit + push verificado)
    cerrar      cierra una intervencion abierta: commit + push + linea de cierre
    verificar   audita firmas de commit, ledger y sincronia con origin
    listar      muestra las ultimas intervenciones

Exit: 0 = conforme · 1 = violacion o fallo · 2 = error de entorno

Ejemplo minimo (cualquier harness):
    python registro_abejas.py registrar \
      --agente "DeepAI Code" --harness "deepai-code (pi)" \
      --proveedor deepai --modelo deepseek-v4.1-flash \
      --riesgo AUTO --tipo intervencion \
      --resumen "Documenta la politica de firma" \
      --paths 60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO.md \
      --evidencia "validate_frontmatter.py -> exit 0" --commit

Solo biblioteca estandar. Sin dependencias externas.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime
from pathlib import Path

LEDGER_REL = "60-Operaciones/Colmena/registro-abejas.jsonl"
HELPER_REL = "60-Operaciones/Colmena/Scripts/gcm-helper.sh"
RESPALDO_PREFIJO = "Respaldo automatico"

TIPOS = ("intervencion", "cierre", "correccion", "lectura", "alta-externa", "incumplimiento")
RIESGOS = ("AUTO", "NOTIFICAR", "APROBAR")

# Ruido esperado en el arbol de trabajo, nunca violacion:
#  - el ledger: la linea de `cierre` se escribe DESPUES del commit (necesita el sha), asi que viaja en
#    la siguiente intervencion o en el respaldo nocturno de la Abeja Respaldadora;
#  - el reporte que reescribe validate_frontmatter.py en cada corrida.
RUIDO_ARBOL = (
    LEDGER_REL,
    "60-Operaciones/Colmena/Reports/frontmatter_validation.json",
)

PREFIJOS_AREA = {
    "00-Nucleo": "NUCLEO",
    "05-Sistema-IA": "SISTEMA-IA",
    "10-Estrategia": "ESTRATEGIA",
    "15-Activos-Comunes": "ACTIVOS",
    "20-Canales": "CANALES",
    "30-Biblioteca": "BIBLIOTECA",
    "40-Produccion": "PRODUCCION",
    "50-Analytics": "ANALYTICS",
    "60-Operaciones": "OPERACIONES",
    "70-Proyectos": "PROYECTOS",
    "Zajuna": "ZAJUNA",
    "wiki": "WIKI",
}

RE_FIRMA_LLM = re.compile(r"^Firma-LLM:\s*[A-Za-z0-9._-]+/[A-Za-z0-9._:+/ -]+\s*$", re.MULTILINE)
RE_FIRMA_AGENTE = re.compile(r"^Firma-Agente:\s*\S.*$", re.MULTILINE)
RE_POLITICA = re.compile(r"^Politica-Firma:\s*v\d+", re.MULTILINE)
RE_INDICE_LEIDO = re.compile(r"^Indice-Leido:[ \t]*(.*?)[ \t]*$", re.MULTILINE)


# ----------------------------------------------------------------------------- utilidades


def vault_root() -> Path:
    return Path(__file__).resolve().parents[3]


def git(*args: str, cwd: Path, env: dict | None = None) -> subprocess.CompletedProcess:
    full_env = dict(os.environ)
    full_env.setdefault("GIT_TERMINAL_PROMPT", "0")
    if env:
        full_env.update(env)
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=full_env,
    )


def ahora() -> datetime:
    return datetime.now().astimezone()


def sin_acentos(texto: str) -> str:
    plano = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in plano if not unicodedata.combining(c))


def sin_prefijo_area(asunto: str, area: str) -> str:
    """Quita prefijos repetidos del area calculada antes de anteponer el canonico.

    `mensaje_commit` anade siempre `{area}: `. Si quien llama ya paso ese mismo
    prefijo (costumbre habitual en los prompts), el asunto queda duplicado.
    Se recorta el token seguido de ':' las veces que haga falta; una subarea
    distinta (`REPORTES: ...`, `Cortes: ...`) se conserva porque no es el area.
    """
    texto = sin_acentos(asunto).strip()
    if not area:
        return texto
    prefijo = f"{area.upper()}:"
    while texto.upper().startswith(prefijo):
        texto = texto[len(prefijo):].strip()
    return texto


def area_de(paths: list[str], override: str | None) -> str:
    if override:
        return sin_acentos(override).upper()
    for p in paths:
        primera = Path(p).parts[0] if Path(p).parts else ""
        if primera in PREFIJOS_AREA:
            return PREFIJOS_AREA[primera]
        if primera.endswith(".md"):
            return "REPO"
    return "REPO"


def normalizar_paths(valores: list[str] | None) -> list[str]:
    salida: list[str] = []
    for bloque in valores or []:
        for trozo in bloque.split(","):
            trozo = trozo.strip().strip('"').replace("\\", "/")
            if trozo and trozo not in salida:
                salida.append(trozo)
    return salida


def leer_ledger(path: Path) -> list[dict]:
    if not path.exists():
        return []
    registros = []
    for n, linea in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        linea = linea.strip()
        if not linea:
            continue
        try:
            registros.append(json.loads(linea))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"ERROR registro_abejas: linea {n} del ledger no es JSON: {exc}")
    return registros


def anadir(path: Path, registro: dict) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


def nuevo_id(momento: datetime) -> str:
    return f"REG-{momento:%Y%m%dT%H%M%S}-{secrets.token_hex(3)}"


def intervencion_abierta(registros: list[dict], reg_id: str | None) -> dict | None:
    cerradas = {r.get("ref") for r in registros if r.get("tipo") == "cierre"}
    abiertas = [
        r for r in registros
        if r.get("tipo") in ("intervencion", "lectura", "alta-externa") and r.get("id") not in cerradas
    ]
    if reg_id:
        for r in abiertas:
            if r.get("id") == reg_id:
                return r
        return None
    return abiertas[-1] if abiertas else None


def helper_sin_espacios(vault: Path) -> Path | None:
    origen = vault / HELPER_REL
    if not origen.exists():
        return None
    destino = Path(tempfile.gettempdir()) / "gcm-helper.sh"
    try:
        shutil.copyfile(origen, destino)
        os.chmod(destino, 0o755)
    except OSError:
        return None
    return destino


def git_credencial(vault: Path) -> list[str]:
    helper = helper_sin_espacios(vault)
    if helper is None:
        return []
    return ["-c", "credential.helper=", "-c", f"credential.helper={helper.as_posix()}"]


def rama_actual(vault: Path) -> str:
    r = git("rev-parse", "--abbrev-ref", "HEAD", cwd=vault)
    if r.returncode != 0:
        raise SystemExit("ERROR registro_abejas: no se pudo leer la rama actual")
    return r.stdout.strip()


def conteo_remoto(vault: Path, rama: str) -> str:
    r = git("rev-list", "--left-right", "--count", f"origin/{rama}...HEAD", cwd=vault)
    return r.stdout.strip() if r.returncode == 0 else "sin-remoto"


def empujar(vault: Path, rama: str) -> tuple[bool, str]:
    """Push sin TTY + verificacion real. Devuelve (ok, estado_del_conteo)."""
    cred = git_credencial(vault)
    git(*cred, "fetch", "origin", rama, cwd=vault)
    push = git(*cred, "push", "origin", "HEAD", cwd=vault)
    conteo = conteo_remoto(vault, rama)
    if push.returncode != 0 or conteo != "0\t0":
        # Intento unico y sin historia reescrita: rebase sobre origin y reintento.
        git(*cred, "pull", "--rebase", "--no-edit", "origin", rama, cwd=vault)
        push = git(*cred, "push", "origin", "HEAD", cwd=vault)
        conteo = conteo_remoto(vault, rama)
    return push.returncode == 0 and conteo == "0\t0", conteo


def canario_indice() -> str:
    """Token no secreto que prueba que el indice de skills fue leido."""
    p = vault_root() / "30-Biblioteca/skills/README.md"
    if p.exists():
        m = re.search(r"CANARIA-GOBERNANZA:\s*(\S+)", p.read_text(encoding="utf-8", errors="replace"))
        if m:
            return m.group(1)
    raise SystemExit("registro_abejas: el indice de skills no tiene CANARIA-GOBERNANZA; "
                     "no se puede firmar un commit sin prueba de lectura del indice")


def indice_leido_en(body: str) -> str | None:
    """Valor del trailer Indice-Leido en un mensaje de commit; None si no esta.

    Se compara con `canario_indice()` en la auditoria L4: un valor parecido pero
    distinto (fecha cambiada, etiqueta pegada delante) no prueba que se leyo el
    indice. Los mensajes sin el trailer son anteriores a los seis trailers y no se penalizan.
    """
    m = RE_INDICE_LEIDO.search(body or "")
    return m.group(1).strip() if m else None


def mensaje_commit(area: str, asunto: str, resumen: str, registro: dict,
                   adoptar: bool = False) -> str:
    lineas = [
        f"{area}: {sin_prefijo_area(asunto, area).rstrip('.')}",
        "",
        resumen.strip(),
        "",
        f"Firma-LLM: {registro['proveedor']}/{registro['modelo']}",
        f"Firma-Harness: {registro['harness']}",
        f"Firma-Agente: {registro['agente']}",
        f"Registro: {registro['id']}",
        f"Indice-Leido: {canario_indice()}",
        "Gobernanza: v1",
    ]
    if adoptar:
        lineas.append("Politica-Firma: v1")
    return "\n".join(lineas)


def commit_y_push(vault: Path, registro: dict, paths: list[str], asunto: str,
                  adoptar: bool = False) -> tuple[str, str]:
    """Stage acotado + commit firmado + push verificado. Devuelve (sha, conteo)."""
    ledger_rel = vault / LEDGER_REL
    a_stagear = [p for p in paths if p]
    if LEDGER_REL not in a_stagear:
        a_stagear.append(LEDGER_REL)
    staged_paths: list[str] = []
    for p in a_stagear:
        if not (vault / p).exists():
            continue
        # A09: add solo los archivos concretos, no todo el directorio
        # (git add -A -- <dir> arrastraria staged de otros agentes)
        add = git("add", "--", p, cwd=vault)
        if add.returncode != 0:
            raise SystemExit(f"ERROR registro_abejas: git add fallo en {p}: {add.stderr.strip()[:200]}")
        staged_paths.append(p)

    # CONCURRENCIA: otra abeja puede tener archivos staged mientras aqui se cierra.
    # Un `git commit` normal los arrastraria y un guard que devuelve 2 bloquea el
    # cierre de toda la colmena. `git commit --only -- <paths>` commitea solo nuestras
    # rutas desde el arbol de trabajo y deja el indice ajeno intacto.
    staged = git("diff", "--cached", "--name-only", cwd=vault).stdout.strip().splitlines()
    staged = [s for s in staged if s]
    ajenos = [s for s in staged if s not in set(staged_paths)]
    if ajenos:
        print(f"registro_abejas: staged ajeno detectado ({len(ajenos)}); se aisla con commit --only: {ajenos}")

    # `git diff --cached --quiet -- <rutas propias>`: 0 si NO hay cambios en mis rutas.
    if staged_paths and git("diff", "--cached", "--quiet", "--", *staged_paths, cwd=vault).returncode == 0:
        raise SystemExit("ERROR registro_abejas: no hay cambios staged en mis paths que commitear")

    area = area_de(paths, None)
    mensaje = mensaje_commit(area, asunto, registro["resumen"], registro, adoptar=adoptar)
    commit = git("commit", "--only", "-m", mensaje, "--", *staged_paths, cwd=vault)
    if commit.returncode != 0:
        raise SystemExit(
            "ERROR registro_abejas: git commit fallo: "
            f"{commit.stderr.strip()[:300]} (si el bloqueo es un validador del vault, corrige o usa --no-verify declarandolo)"
        )

    rama = rama_actual(vault)
    ok, conteo = empujar(vault, rama)
    sha = git("rev-parse", "HEAD", cwd=vault).stdout.strip()
    if not ok:
        raise SystemExit(
            f"ERROR registro_abejas: commit {sha[:8]} creado pero el push NO quedo verificado "
            f"(conteo origin/{rama}...HEAD = {conteo}). Repite: python registro_abejas.py cerrar --id {registro['id']}"
        )
    return sha, conteo


# ----------------------------------------------------------------------------- comandos


def cmd_registrar(args) -> int:
    vault = Path(args.vault).resolve()
    paths = normalizar_paths(args.paths)
    if not paths:
        print("ERROR registro_abejas: --paths es obligatorio (que toco esta intervencion)")
        return 2
    if args.riesgo not in RIESGOS:
        print(f"ERROR registro_abejas: --riesgo debe ser uno de {RIESGOS}")
        return 2
    for p in paths:
        if not (vault / p).exists() and not args.permitir_inexistente:
            print(f"ERROR registro_abejas: no existe {p} (usa --permitir-inexistente si lo borraste)")
            return 2

    momento = ahora()
    registro = {
        "id": nuevo_id(momento),
        "ts": momento.isoformat(timespec="seconds"),
        "tipo": args.tipo,
        "agente": args.agente,
        "harness": args.harness,
        "proveedor": args.proveedor,
        "modelo": args.modelo,
        "riesgo": args.riesgo,
        "resumen": args.resumen.strip(),
        "paths": paths,
        "skills": normalizar_paths(args.skills),
        "evidencia": args.evidencia.strip() if args.evidencia else "",
        "ref": args.ref or None,
        "commit": None,
        "push": None,
    }
    anadir(vault / LEDGER_REL, registro)
    print(f"registro_abejas: intervencion {registro['id']} abierta "
          f"({registro['tipo']} · {registro['proveedor']}/{registro['modelo']} · {len(paths)} ruta(s))")

    if not args.commit:
        print("registro_abejas: falta cerrar. Siguiente paso: "
              f"python registro_abejas.py cerrar --id {registro['id']}")
        return 0

    sha, conteo = commit_y_push(vault, registro, paths, args.asunto or registro["resumen"],
                                adoptar=args.adoptar_politica)
    cierre = {
        "id": f"{registro['id']}-C",
        "ts": ahora().isoformat(timespec="seconds"),
        "tipo": "cierre",
        "ref": registro["id"],
        "commit": sha,
        "push": conteo,
        "rama": rama_actual(vault),
    }
    anadir(vault / LEDGER_REL, cierre)
    print(f"registro_abejas: cerrado en {sha[:8]} · push verificado ({conteo})")
    return 0


def cmd_cerrar(args) -> int:
    vault = Path(args.vault).resolve()
    registros = leer_ledger(vault / LEDGER_REL)
    registro = intervencion_abierta(registros, args.id)
    if registro is None:
        print("ERROR registro_abejas: no hay intervencion abierta que cerrar")
        return 2
    paths = normalizar_paths(args.paths) or list(registro.get("paths") or [])
    sha, conteo = commit_y_push(vault, registro, paths, args.asunto or registro["resumen"],
                                adoptar=args.adoptar_politica)
    cierre = {
        "id": f"{registro['id']}-C",
        "ts": ahora().isoformat(timespec="seconds"),
        "tipo": "cierre",
        "ref": registro["id"],
        "commit": sha,
        "push": conteo,
        "rama": rama_actual(vault),
    }
    anadir(vault / LEDGER_REL, cierre)
    print(f"registro_abejas: {registro['id']} cerrado en {sha[:8]} · push verificado ({conteo})")
    return 0


def leer_commits(vault: Path) -> list[dict]:
    r = git("log", "--format=%H%x1f%s%x1f%B%x1e", cwd=vault)
    if r.returncode != 0:
        raise SystemExit("ERROR registro_abejas: no se pudo leer el log de git")
    commits = []
    for bloque in r.stdout.split("\x1e"):
        bloque = bloque.strip("\n")
        if not bloque.strip():
            continue
        partes = bloque.split("\x1f")
        if len(partes) < 3:
            continue
        commits.append({"sha": partes[0].strip(), "subject": partes[1].strip(), "body": partes[2]})
    return commits


def cmd_verificar(args) -> int:
    vault = Path(args.vault).resolve()
    ledger_path = vault / LEDGER_REL
    registros = leer_ledger(ledger_path)
    commits = leer_commits(vault)
    violaciones: list[str] = []
    avisos: list[str] = []
    # El hook commit-msg valida el valor al firmar (27-nov), pero la auditoria L4
    # debe detectar commits antiguos con el valor fabricado o malformado.
    canario_real = canario_indice()
    canarios_malos: list[str] = []

    # 1. Baseline: el commit que adopto la politica. Todo lo posterior debe estar firmado.
    if args.desde:
        indice = next((i for i, c in enumerate(commits) if c["sha"].startswith(args.desde)), None)
        if indice is None:
            print(f"ERROR registro_abejas: el sha {args.desde} no esta en el historial de esta rama")
            return 2
        desde, dentro = commits[indice]["sha"], commits[: indice + 1]
    else:
        adoptantes = [i for i, c in enumerate(commits) if RE_POLITICA.search(c["body"])]
        if not adoptantes:
            print("ERROR registro_abejas: no hay commit con 'Politica-Firma: v1'; "
                  "la politica aun no se adopto en git (corre registrar --adoptar-politica)")
            return 2
        corte = adoptantes[-1]
        dentro = commits[: corte + 1]
        desde = commits[corte]["sha"]

    # R14: un incumplimiento declarado con --ref <sha> no se oculta: se degrada
    # a aviso con su id, para que la traza siga visible sin bloquear el cierre.
    declarados = set()
    for r in registros:
        if r.get("tipo") == "incumplimiento" and r.get("ref"):
            declarados.add(r["ref"][:8])
            declarados.add(r.get("resumen", "")[:8])

    for c in dentro:
        if c["subject"].startswith("Merge"):
            continue
        if not RE_FIRMA_LLM.search(c["body"]) or not RE_FIRMA_AGENTE.search(c["body"]):
            if c["sha"][:8] in declarados:
                avisos.append(f"commit sin firma DECLARADO (R14): {c['sha'][:8]} · {c['subject'][:60]}")
            else:
                violaciones.append(f"commit sin firma: {c['sha'][:8]} · {c['subject'][:70]}")
        # R4/canario: el trailer puede estar presente con un valor parecido pero falso.
        # Solo se auditan commits con Firma-LLM y con el trailer; los mensajes anteriores
        # a los seis trailers no se penalizan. Deuda historica = aviso, --estricto = error.
        valor = indice_leido_en(c["body"])
        if RE_FIRMA_LLM.search(c["body"]) and valor is not None and valor != canario_real:
            detalle = (f"Indice-Leido no canonico: {c['sha'][:8]} · '{valor}' "
                       f"(esperado {canario_real}) · {c['subject'][:50]}")
            canarios_malos.append(detalle)
            (violaciones if args.estricto else avisos).append(detalle)

    # 2. Ledger: cada intervencion necesita cierre con commit existente y push verificado.
    cierres = {r.get("ref"): r for r in registros if r.get("tipo") == "cierre"}
    commits_ledger = set()
    for r in registros:
        if r.get("tipo") == "cierre":
            commits_ledger.add(r.get("commit", "")[:8])
    for r in registros:
        if r.get("tipo") not in ("intervencion", "lectura", "alta-externa"):
            continue
        cierre = cierres.get(r.get("id"))
        if cierre is None:
            try:
                edad = (ahora() - datetime.fromisoformat(r["ts"])).total_seconds() / 60
            except Exception:
                edad = 999
            if edad > args.gracia:
                violaciones.append(
                    f"intervencion sin cierre: {r['id']} ({r.get('agente')}) · {int(edad)} min abierta"
                )
            else:
                avisos.append(f"intervencion en curso: {r['id']} ({int(edad)} min)")
            continue
        sha = (cierre.get("commit") or "")
        existe = git("cat-file", "-e", f"{sha}^{{commit}}", cwd=vault).returncode == 0 if sha else False
        if not existe:
            violaciones.append(f"cierre {cierre.get('id')} apunta a un commit inexistente: {sha[:8]}")
        if cierre.get("push") != "0\t0":
            # R14: un cierre con push fallido puede declararse con una correccion
            # que referencia el id del cierre; se conserva como aviso.
            declarado = any(
                r.get("tipo") == "incumplimiento" and r.get("ref") == cierre.get("id")
                for r in registros
            )
            if declarado:
                avisos.append(f"cierre {cierre.get('id')} sin push DECLARADO (R14): {cierre.get('push')}")
            else:
                violaciones.append(f"cierre {cierre.get('id')} sin push verificado: {cierre.get('push')}")

    # 3. Commits posteriores al baseline que no estan en el ledger (exento: respaldo).
    for c in dentro:
        if c["subject"].startswith((RESPALDO_PREFIJO, "Merge")):
            continue
        if c["sha"][:8] not in commits_ledger:
            avisos.append(f"commit sin linea de cierre en el ledger: {c['sha'][:8]} · {c['subject'][:60]}")

    # 4. Sincronia real con el remoto y arbol limpio.
    rama = rama_actual(vault)
    conteo = conteo_remoto(vault, rama)
    if conteo != "0\t0":
        violaciones.append(f"origin/{rama}...HEAD = {conteo} (debe ser 0\t0)")
    # No usar .strip(): en `--porcelain` el primer caracter de la primera linea es
    # el codigo de estado (space/M/A/...). Recortarlo desplaza l[3:] y trunca la
    # ruta informada en un caracter (p.ej. `0-Operaciones/...`).
    sucio = git("status", "--porcelain", cwd=vault).stdout.rstrip("\r\n")
    if sucio:
        lineas = [l for l in sucio.splitlines() if l.strip()]
        reales = [l for l in lineas if l[3:].strip().replace("\\", "/") not in RUIDO_ARBOL]
        if reales:
            (violaciones if args.estricto else avisos).append(
                f"arbol de trabajo con {len(reales)} cambio(s) sin commitear: "
                + ", ".join(l[3:].strip() for l in reales[:5])
            )
        if len(reales) < len(lineas):
            avisos.append(f"ruido esperado fuera del conteo: {len(lineas) - len(reales)} archivo(s) "
                          "(ledger con su cierre / reporte del validador)")

    reporte = {
        "vault": str(vault),
        "baseline": desde[:12],
        "commits_verificados": len(dentro),
        "intervenciones": sum(1 for r in registros if r.get("tipo") in ("intervencion", "lectura", "alta-externa")),
        "cierres": len(cierres),
        "remoto": conteo,
        "canarios_no_canonicos": len(canarios_malos),
        "detalle_canarios": canarios_malos,
        "violaciones": violaciones,
        "avisos": avisos,
        "conforme": not violaciones,
    }
    if args.json:
        print(json.dumps(reporte, ensure_ascii=False, indent=2))
    else:
        print(f"registro_abejas verificar: baseline {desde[:8]} · "
              f"{len(dentro)} commit(s) · {reporte['intervenciones']} intervencion(es) · "
              f"{len(cierres)} cierre(s) · remoto {conteo}")
        for v in violaciones:
            print(f"  [E] {v}")
        for a in avisos:
            print(f"  [A] {a}")
        if canarios_malos:
            print(f"  Indice-Leido no canonico: {len(canarios_malos)} commit(s) "
                  "(--estricto los cuenta como violacion)")
        print("  CONFORME" if not violaciones else f"  NO CONFORME ({len(violaciones)} violacion(es))")
    return 0 if not violaciones else 1


def cmd_listar(args) -> int:
    vault = Path(args.vault).resolve()
    registros = leer_ledger(vault / LEDGER_REL)
    if not registros:
        print("registro_abejas: ledger vacio")
        return 0
    print("| id | ts | tipo | agente | proveedor/modelo | resumen | commit |")
    print("|---|---|---|---|---|---|---|")
    for r in registros[-args.ultimos:]:
        print(
            f"| {r.get('id','')} | {r.get('ts','')} | {r.get('tipo','')} | {r.get('agente','')} | "
            f"{r.get('proveedor','')}/{r.get('modelo','')} | {str(r.get('resumen',''))[:60]} | "
            f"{(r.get('commit') or '—')[:8]} |"
        )
    return 0


# ----------------------------------------------------------------------------- CLI


def main() -> int:
    ap = argparse.ArgumentParser(description="Registro y firma obligatorios de la colmena")
    ap.add_argument("--vault", default=None, help="raiz del vault (default: deducida del script)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def comunes(p):
        p.add_argument("--vault", default=None, help="raiz del vault")
        return p

    reg = comunes(sub.add_parser("registrar", help="anade una intervencion al ledger"))
    reg.add_argument("--agente", required=True, help="quien actua (perfil, hilo, persona)")
    reg.add_argument("--harness", required=True, help="harness concreto (hermes, claude-code, pi...)")
    reg.add_argument("--proveedor", required=True, help="proveedor del LLM (deepai, openai, anthropic...)")
    reg.add_argument("--modelo", required=True, help="modelo exacto usado")
    reg.add_argument("--riesgo", default="AUTO", help="AUTO | NOTIFICAR | APROBAR")
    reg.add_argument("--tipo", default="intervencion", help=f"uno de {TIPOS}")
    reg.add_argument("--resumen", required=True, help="que se hizo y por que (una o dos frases)")
    reg.add_argument("--paths", action="append", help="rutas tocadas (repetible o separadas por coma)")
    reg.add_argument("--skills", action="append", help="skills creadas/actualizadas (repetible)")
    reg.add_argument("--evidencia", default="", help="comando + exit code + salida que lo prueba")
    reg.add_argument("--ref", default=None, help="id de otro registro (correccion, alta externa)")
    reg.add_argument("--asunto", default=None, help="asunto del commit (sin acentos)")
    reg.add_argument("--commit", action="store_true", help="commit + push + cierre en el acto")
    reg.add_argument("--adoptar-politica", action="store_true",
                     help="anade 'Politica-Firma: v1' (solo el commit que adopta la politica)")
    reg.add_argument("--permitir-inexistente", action="store_true", help="rutas borradas")

    cer = comunes(sub.add_parser("cerrar", help="cierra una intervencion abierta"))
    cer.add_argument("--id", default=None, help="id de la intervencion (default: ultima abierta)")
    cer.add_argument("--paths", action="append", help="rutas a stagear (default: las del registro)")
    cer.add_argument("--asunto", default=None, help="asunto del commit")
    cer.add_argument("--adoptar-politica", action="store_true", help="solo el commit de adopcion")

    ver = comunes(sub.add_parser("verificar", help="audita firmas, ledger y remoto"))
    ver.add_argument("--desde", default=None, help="sha base (default: commit de adopcion)")
    ver.add_argument("--gracia", type=int, default=60, help="minutos antes de exigir cierre")
    ver.add_argument("--estricto", action="store_true", help="arbol sucio = violacion")
    ver.add_argument("--json", action="store_true", help="salida JSON")

    lis = comunes(sub.add_parser("listar", help="ultimas intervenciones"))
    lis.add_argument("--ultimos", type=int, default=15)

    args = ap.parse_args()
    if getattr(args, "vault", None) is None:
        args.vault = str(vault_root())

    return {
        "registrar": cmd_registrar,
        "cerrar": cmd_cerrar,
        "verificar": cmd_verificar,
        "listar": cmd_listar,
    }[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
````

### 3.2 `.githooks/commit-msg` (completo)

Destino: `.githooks/commit-msg` (ejecutable). Rechaza commits sin `Firma-LLM` y `Firma-Agente`.

````sh
#!/bin/sh
# Hook commit-msg versionado de la colmena.
# Activar con: git config core.hooksPath .githooks   (o: python Scripts/install_hooks.py)
#
# POR QUE EXISTE
#   La POLITICA-FIRMA-Y-REGISTRO exige que todo commit del vault lleve el proveedor y el
#   modelo que lo produjo. Un commit sin firma es un cambio sin autor medible: no se puede
#   auditar, ni revertir con criterio, ni cobrar. El pre-commit no sirve para esto porque
#   corre ANTES de que exista el mensaje; el commit-msg sí lo recibe.
#
# REGLA
#   Obligatorio:  Firma-LLM: <proveedor>/<modelo>
#                 Firma-Agente: <quien actua>
#   Recomendado:  Firma-Harness: <harness>   Registro: <id del ledger>
#
# EXCEPCIONES
#   - Merge commits: exentos (no aportan contenido propio).
#   - `git commit --no-verify` sigue disponible, pero el mensaje debe declarar por que.
#     Si no se declara, el auditor lo marca como incumplimiento en el ledger.

msg_file="$1"
[ -n "$msg_file" ] && [ -f "$msg_file" ] || exit 0

# Merge en curso: exento.
if git rev-parse -q --verify MERGE_HEAD >/dev/null 2>&1; then
    exit 0
fi

if grep -qE '^Firma-LLM: [A-Za-z0-9._-]+/[A-Za-z0-9._:+-]+[[:space:]]*$' "$msg_file" \
   && grep -qE '^Firma-Agente: [^[:space:]]' "$msg_file"; then
    exit 0
fi

cat >&2 <<'EOS'
commit-msg: commit bloqueado — falta la firma obligatoria.

  Escribe en el cuerpo del mensaje (no en el asunto):

      Firma-LLM: <proveedor>/<modelo>
      Firma-Harness: <harness>
      Firma-Agente: <perfil, hilo o persona>
      Registro: <id del ledger>

  Lo genera solo:  python 60-Operaciones/Colmena/Scripts/registro_abejas.py registrar ... --commit

  Politica completa: 60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO.md
EOS
exit 1
````

### 3.3 Instalación de los hooks (portable, sin depender de scripts del vault)

```bash
cd <raiz-del-vault>
git config core.hooksPath .githooks       # activa pre-commit + commit-msg
git config --get core.hooksPath           # esperado: .githooks
chmod +x .githooks/* 2>/dev/null || true  # Linux/macOS; en Windows Git Bash no es obligatorio
```

Dentro del vault existe el atajo idempotente `python 60-Operaciones/Colmena/Scripts/install_hooks.py`
(`--check` devuelve exit 1 si no está instalado; `--uninstall` lo desactiva sin tocar historia).

---

## 4. Método de diagnóstico y verificación (comandos con salida esperada)

### 4.1 Todo en orden

```bash
python 60-Operaciones/Colmena/Scripts/registro_abejas.py verificar
```

Esperado (exit 0):

```
registro_abejas verificar: baseline 1a2b3c4d · N commit(s) · M intervencion(es) · K cierre(s) · remoto 0\t0
  CONFORME
```

### 4.2 Ciclo completo de una intervención

```bash
S=60-Operaciones/Colmena/Scripts/registro_abejas.py
python "$S" registrar --agente "prueba" --harness "bash" --proveedor script --modelo prueba \
  --riesgo AUTO --resumen "prueba de ciclo" --paths 60-Operaciones/Colmena/registro-abejas.jsonl
# esperado: registro_abejas: intervencion REG-... abierta (intervencion · script/prueba · 1 ruta(s))
#           registro_abejas: falta cerrar. Siguiente paso: ... cerrar --id REG-...
```

Una intervención de prueba se cierra con un cambio real o se anota `correccion`; no se borran líneas del ledger.

### 4.3 Prueba negativa del hook (la que de verdad prueba algo)

```bash
git commit --allow-empty -m "prueba sin firma"
# esperado: commit-msg: commit bloqueado — falta la firma obligatoria.  (exit 1)
git commit --allow-empty -m "prueba firmada" -m "Firma-LLM: script/prueba
Firma-Agente: prueba"
# esperado: commit creado (exit 0)
```

Deshacer la prueba: `git reset --soft HEAD~1` (nunca sobre commits ya empujados).

### 4.4 Ledger legible

```bash
python 60-Operaciones/Colmena/Scripts/registro_abejas.py listar --ultimos 10
```

Esperado: tabla markdown con `id · ts · tipo · agente · proveedor/modelo · resumen · commit`.

### 4.5 Validador de JSON

```bash
python -c "import json;[json.loads(l) for l in open('60-Operaciones/Colmena/registro-abejas.jsonl',encoding='utf-8') if l.strip()];print('ledger OK')"
```

---

## 5. Árbol de decisión de fallos

| Síntoma | Dónde mirar | Causa probable | Fix |
|---|---|---|---|
| `commit-msg: commit bloqueado` | mensaje del commit (`git log -1 --format=%B`) | falta trailer de firma | `cerrar` del script, o añadir `Firma-LLM`/`Firma-Agente` |
| `push NO quedo verificado` | `git rev-list --left-right --count origin/master...HEAD` | otro agente empujó antes | el script ya intenta `pull --rebase`; resolver conflicto y repetir `cerrar` |
| push colgado, `git-askpass` | `60-Operaciones/Runbooks/push-sin-tty.md` | helper interactivo sin TTY | helper en ruta sin espacios (`gcm-helper.sh`) + `GIT_TERMINAL_PROMPT=0` |
| `no hay commit con 'Politica-Firma: v1'` | `git log --grep=Politica-Firma` | política no adoptada en git | `registrar ... --adoptar-politica --commit` una vez |
| `intervencion sin cierre` | `listar` | sesión terminó sin empujar | `cerrar --id REG-...` |
| `linea N del ledger no es JSON` | la línea N | edición manual | no se edita a mano: reparar y anotar `correccion` |
| `commit sin firma` en commit antiguo | `verificar` | bypass `--no-verify` sin declarar | línea `incumplimiento` + corrección en el commit siguiente |

---

## 6. Buenas prácticas aprendidas en uso real

1. **La identidad se lee, no se supone.** El 2026-11-16 la firma correcta salió del catálogo vivo del harness
   (`deepai/deepseek-v4.1-flash`), no de la memoria del agente. Firmar un modelo inventado es peor que no firmar.
2. **`git add` acotado, siempre.** El script stagea únicamente `paths` + el ledger. Un `git add -A` arrastra
   trabajo de otra abeja y rompe la trazabilidad del commit.
3. **El exit code del push no es prueba.** Solo el conteo `0 0` (o `ls-remote` contra `rev-parse HEAD`) lo es.
4. **El baseline es un commit.** Usar `Politica-Firma: v1` como trailer de adopción evita auditar la historia
   anterior a la política sin reescribirla (prohibido por R11).
5. **Append-only de verdad.** Dos líneas por intervención (`intervencion` + `cierre`) permiten reconstruir el
   ciclo completo sin `UPDATE` y hacen el `git diff` del ledger trivialmente auditable.
6. **Merge commits y respaldos son exenciones explícitas**, no agujeros: la Respaldadora firma
   `script/backup-vault` aunque no escriba línea de ledger.
7. **El hook no reemplaza al auditor.** `verificar` es el que detecta los `--no-verify` silenciosos.

---

## 7. Perfiles del roster que la manejan

| Perfil / abeja | Uso |
|---|---|
| Todos los perfiles Hermes del roster | firma y cierre de cada intervención |
| Abeja Respaldadora (`script`, 0 tokens) | commit de respaldo firmado `script/backup-vault` |
| Abeja Registradora / Auditora | `verificar` en su ronda diaria |
| Harnesses externos (Claude Code, Codex, Cursor, OpenCode, DeepAI Code, ZCode) | misma obligación, sin excepción |
| Abejas de colmenas externas invitadas | alta `tipo: alta-externa` y luego el ciclo normal |

---

## 8. Enlaces de referencia dentro del vault

- [[60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO]] — la política que la skill hace cumplir (fuente única).
- [[60-Operaciones/Colmena/CHANGELOG]] — historial de cambios de la colmena.
- [[60-Operaciones/Runbooks/push-sin-tty]] — push sin terminal interactiva y helper de credencial.
- [[05-Sistema-IA/POLITICAS-OPERACION]] — costo, auditoría y bots auto-llm.
- [[05-Sistema-IA/SEGURIDAD]] — secretos y controles.
- [[60-Operaciones/MOC-Operaciones]] — índice del área.
- [[30-Biblioteca/skills/README]] — regla de autonomía total.

---

## 9. Checklist de autonomía total

- [x] `SKILL.md` completo inline (§1).
- [x] Cada archivo acompañante incluido entero: `registro_abejas.py` (§3.1) y `.githooks/commit-msg` (§3.2).
- [x] Rutas parametrizadas: el script deduce la raíz del vault con `parents[3]` o acepta `--vault`; las rutas
      absolutas de esta wiki son ejemplos.
- [x] Comandos verificables con exit code y salida esperada (§4), incluida una prueba negativa del hook.
- [x] Variantes de plataforma: Linux/macOS (`chmod +x`, `python3`) vs Windows Git Bash (rutas POSIX, sin `chmod`).
- [x] Árbol de decisión de fallos (§5).
- [x] Reversibilidad: `git revert` firmado, `install_hooks.py --uninstall`, ledger append-only con `correccion`.
- [x] Dependencias declaradas: Python ≥ 3.9, solo biblioteca estándar, `git`, `sh` (Git Bash en Windows).
- [x] Sin secretos: la credencial de push vive en el almacén del sistema; la wiki solo nombra el helper.

---

## Addendum 29-nov — aprobación antes de salir de la máquina y cierre del solicitante

**Fuentes verificadas 29-nov (solo lectura, nada instalado):**

- `simplexai-labs/linger` → 5.365 ★, licencia **NOASSERTION** (Apache-2.0 modificado): la clave
  queda en la máquina y nunca entra al chat ni al modelo; el agente **espera aprobación antes de
  enviar un correo**; `team.md` da un ID por agente.
- `mdiri-ai/SoduWork` → 9.065 ★, **MIT**: «a request ends when the person who asked signs off»;
  criterios de aceptación fijados **antes** de trabajar, revisor IA **distinto**, registro de quién
  pidió / hizo / aprobó y credenciales efímeras.
- `NousResearch/Hermes-Bot-Mode` → 673 ★, MIT, **archivado** (ya integrado en Hermes Desktop):
  grupos de 2–6 bots, 3 rondas seriales, `@mención` escala a humano, topes de 10 mensajes/turno y
  3 rondas.

**Patrones adoptados (0 tokens):**

1. **Toda acción que sale de la máquina** (enviar correo, publicar, pagar, borrar) pasa por
   `APROBAR` con una línea `DEC-…` anclada; ningún agente lo salta por «ya estaba en la sesión».
2. **Criterios de aceptación escritos antes** de ejecutar, con revisor de **otro modelo** o script
   determinista; el autor nunca verifica su propio trabajo.
3. **Sello completo**: quién pidió, quién hizo y quién aprobó, con `REG-` y commit.
4. **ACK solo tras procesar** y **topes anti-bucle** por turno/ronda; escalado humano por `@mención`.

**No se copia código** de Linger (licencia no estándar) ni se despliega SoduWork (E3).

**Reversibilidad:** borrar esta sección con `git revert`.
