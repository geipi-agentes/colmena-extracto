---
title: POLITICA-FIRMA-Y-REGISTRO — obligatoria para toda abeja
tags: [60-operaciones, colmena, gobernanza, politica, firma, registro, portable, obligatorio]
created: 2026-11-16
updated: 2026-11-16
tipo: politica
estado: activo
alcance: global
aplica_a: [toda abeja, todo LLM, todo harness, abejas externas]
---

# POLITICA-FIRMA-Y-REGISTRO

> **Regla madre:** un cambio sin firma y sin cierre en git **no existe**. No es "entregado", no se cuenta,
> no se audita y no se aprueba. Esta política no tiene destinatarios opcionales.

Esta nota es la **fuente única** de la obligación de registrar, firmar y cerrar. Si otra nota o un prompt
la contradice, manda esta. La aplican por igual las abejas internas (crons de Hermes, scripts `--no-agent`),
los harnesses externos (Claude Code, Codex, Cursor, OpenCode, DeepAI Code, ZCode, Gemini CLI) y cualquier
LLM invitado de una colmena externa que escriba una línea en este vault.

---

## 1. Alcance: qué cuenta como intervención

| Cuenta como intervención | No cuenta |
|---|---|
| Crear, editar, mover o borrar una nota, script, config, contrato o JSON | Leer una nota sin dejar rastro |
| Añadir o mover tarjetas del Kanban, delegaciones, alertas | Responder una pregunta en el chat sin tocar el vault |
| Crear, pausar o modificar un cron / perfil / modelo | Consultar el estado (`git status`, `ls`, `grep`) |
| Crear o actualizar una skill (siempre, ver §5) | Ejecutar un validador sin cambiar nada |
| Emitir un veredicto, auditoría o diagnóstico que otro va a usar | — |
| Registrar un proveedor, clave (sin imprimirla) o decisión | — |
| Interactuar en modo lectura pero **aportando valor** (auditoría, review, rechazo razonado) | — |

Las intervenciones que no escriben archivos se registran con `tipo: lectura`; las que escriben, con
`tipo: intervencion`. Ambas se cierran igual.

---

## 2. Reglas duras (R1–R14)

| # | Regla | Cómo se prueba |
|---|---|---|
| **R1** | **Identidad obligatoria.** Todo registro y todo commit declara `proveedor` + `modelo` + `harness` + `agente`. Prohibido "un agente", "el LLM", "Hermes" a secas. | `registro_abejas.py verificar` exige `Firma-LLM:` y `Firma-Agente:` |
| **R2** | **Un hecho, una línea.** Toda intervención se anota en `60-Operaciones/Colmena/registro-abejas.jsonl` **antes** de considerarse terminada. | la línea existe con el `id` del registro |
| **R3** | **Cierre en git.** Al terminar: `commit` firmado + `push` a `origin`. Sin push verificado la intervención queda **abierta**. | `git rev-list --left-right --count origin/master...HEAD` → `0 0` |
| **R4** | **Firma en el commit.** El mensaje lleva los trailers de §3. El hook `commit-msg` rechaza commits sin ellos. | `registro_abejas.py verificar` (exit 0) |
| **R5** | **Skills según la biblioteca.** Toda skill creada **o actualizada** —en perfil, harness o conversación— se registra y se replica **al pie de la letra** de `30-Biblioteca/skills/README.md` (§5 de esta nota). La wiki con el texto más reciente es la única versión válida; el perfil es una copia. | wiki en `30-Biblioteca/skills/` con la última versión + fila en el índice |
| **R6** | **Append-only.** El ledger no se edita ni se reescribe. Corregir = nueva línea `tipo: correccion` con `ref` al id original. | `git log -- registro-abejas.jsonl` sin borrados de líneas |
| **R7** | **Alcance declarado.** El registro enumera las rutas tocadas (`paths`). Prohibido `git add -A` a ciegas. | el commit contiene solo esas rutas |
| **R8** | **Riesgo declarado.** `AUTO`, `NOTIFICAR` o `APROBAR`. No se cruza de clase por conveniencia. | campo `riesgo` + §6 |
| **R9** | **Evidencia, no adjetivos.** "Ya quedó" no es prueba. Se cita comando, exit code y la salida que lo demuestra. | campo `evidencia` |
| **R10** | **Cero secretos.** Ni tokens, ni claves, ni valores de credenciales en notas, logs, prompts, commits o ledger. Para verificar: nombre + longitud. | `check_secrets.py` → exit 0 |
| **R11** | **Nada de historia reescrita.** Prohibido `push --force`, `reset --hard` sobre commits ya empujados, `rebase` de ramas compartidas. | `git reflog` / revisión del auditor |
| **R12** | **Si el push no cierra, no se declara cerrado.** Se reintenta. Si otro empujó, se integra con `pull --rebase` (nunca merge sucio) y se re-verifica el `0 0`. | `push` del cierre en el ledger ≠ pendiente |
| **R13** | **Abejas externas de bienvenida, no de paso.** Un LLM de colmena externa se da de alta una vez (`tipo: alta-externa`, con proveedor/modelo/harness y quién lo invitó) y desde ahí cumple R1–R12 como cualquier otra. | línea `alta-externa` en el ledger |
| **R15** | **Regla de oro: leer primero [[30-Biblioteca/skills/README]].** Toda abeja, LLM nuevo o invitado consulta el índice de skills ya registradas antes de crear/proponer/incorporar una skill. | `paths` o `evidencia` de la intervención cita la fila consultada o declara «sin equivalente» |
| **R14** | **Incumplimiento declarado.** Si se descubre a posteriori un cambio sin registro o sin firma, se anota `tipo: incumplimiento` con `ref` (si existe) y se corrige en el commit siguiente. Ocultarlo es la única falta grave. | línea en el ledger + corrección |

---

## 3. Firma canónica

### 3.1 En el mensaje de commit (obligatorio)

```
<AREA>: <asunto sin acentos>

<porqué en español: qué cambió y para qué>

Firma-LLM: <proveedor>/<modelo>
Firma-Harness: <harness concreto>
Firma-Agente: <perfil, hilo o persona>
Registro: <REG-...>
```

| Campo | Ejemplo | Regla |
|---|---|---|
| `Firma-LLM` | `deepai/deepseek-v4.1-flash` · `anthropic/claude-sonnet-4-6` · `script/backup-vault` | `proveedor/modelo`, sin espacios. Un bot sin LLM firma `script/<script>` |
| `Firma-Harness` | `deepai-code (pi)`, `hermes 4.x`, `claude-code`, `cron --no-agent` | el harness real, no la marca comercial |
| `Firma-Agente` | `Abeja Respaldadora`, `DeepAI Code · hilo aa79adbb`, `Claude Code JP` | quién responde por el cambio |
| `Registro` | `REG-20261115T213012-a1b2c3` | id del ledger |

Un `Firma-LLM` inventado o "heredado" es peor que no firmar: es un incumplimiento R14.

### 3.2 En el ledger (`60-Operaciones/Colmena/registro-abejas.jsonl`)

Esquema de una línea de intervención:

| Campo | Tipo | Obligatorio | Contenido |
|---|---|---|---|
| `id` | string | sí | `REG-<YYYYMMDDTHHMMSS>-<6 hex>` |
| `ts` | ISO-8601 con zona | sí | hora local medida, no supuesta |
| `tipo` | enum | sí | `intervencion` · `publicacion` · `lectura` · `alta-externa` · `correccion` · `incumplimiento` · `cierre` |
| `agente` | string | sí | perfil, hilo o persona |
| `harness` | string | sí | harness concreto |
| `proveedor` | string | sí | proveedor del LLM (`script` si no hay LLM) |
| `modelo` | string | sí | modelo exacto |
| `riesgo` | enum | sí | `AUTO` · `NOTIFICAR` · `APROBAR` |
| `resumen` | string | sí | qué se hizo y por qué, sin adjetivos |
| `paths` | array | sí | rutas relativas al vault |
| `skills` | array | si aplica | `nombre (creada|actualizada)` |
| `evidencia` | string | sí | comando + exit code + salida |
| `ref` | string/null | si aplica | id relacionado |
| `commit` / `push` | null / string | cierre | sha y conteo `0\t0` |

> **`publicacion` cuenta como intervención.** Es la línea de clase `APROBAR` que crea o publica piezas:
> abre, se cierra con firma y push `0 0`, y la ven los tres verificadores (`gobernanza.py`,
> `registro_abejas.py`, `centro_comandos.py`) igual que `intervencion`. No sustituye a `cierre`,
> `correccion` ni `incumplimiento`, que son líneas narrativas. Omitirla del enum la hacía invisible al
> gate único: una publicación con 15 rutas y canario válido pasaba desapercibida y el checker podía caer
> sobre una intervención ajena más antigua. Prueba RED→GREEN en `test_gobernanza.py`: con `publicacion`
> como última línea abierta, `ultima_intervencion_abierta` devolvía `None` y ahora devuelve `REG-P`, con
> `check` en `ok:true`.

La línea de `cierre` solo lleva `ref`, `commit`, `push`, `rama` y `ts`. Se escribe **después** del commit
(necesita el sha), así que viaja en la intervención siguiente o en el respaldo nocturno: el auditor lo trata como
ruido esperado, no como incumplimiento, y valida el cierre contra `git cat-file` y contra el `0 0` del remoto.

---

## 4. Procedimiento obligatorio (6 pasos, cualquier harness)

### Paso 0 — Averigua tu identidad antes de escribir

No la supongas: si el harness expone el modelo (catálogo del proveedor, `x-routed-via`, `profile.yaml`,
`/models`), léelo. Si no lo expone, usa el nombre exacto que el usuario te dio y dilo.

### Paso 1 — Abre la intervención

```bash
python 60-Operaciones/Colmena/Scripts/registro_abejas.py registrar \
  --agente "<perfil/hilo/persona>" --harness "<harness>" \
  --proveedor "<proveedor>" --modelo "<modelo>" \
  --riesgo AUTO --tipo intervencion \
  --resumen "<qué vas a hacer y por qué>" \
  --paths "<ruta1>,<ruta2>" \
  --skills "<skill (creada)>" \
  --evidencia "<comando -> exit 0: salida esperada>"
```

### Paso 2 — Trabaja

Cambios acotados. Un cambio, una prueba. Si el alcance cambia, se abre otra línea (o se corrige con `correccion`).

### Paso 3 — Valida antes de decir "listo"

```bash
py="python"   # Windows
"$py" 60-Operaciones/Colmena/Scripts/validate_frontmatter.py
"$py" 60-Operaciones/Colmena/Scripts/validate_kanban.py
"$py" 60-Operaciones/Colmena/Scripts/check_links.py
"$py" 60-Operaciones/Colmena/Scripts/check_secrets.py
```

Los cuatro en exit 0. Un validador en rojo no se ignora: se arregla o se declara con su causa.

### Paso 4 — Cierra con commit + push firmado

```bash
python 60-Operaciones/Colmena/Scripts/registro_abejas.py cerrar --id "<REG-...>" --asunto "<asunto>"
```

Hace `git add` acotado a `paths` + ledger, commit con trailers, push sin TTY y verificación `0 0`.
Salida esperada: `registro_abejas: REG-... cerrado en <sha> · push verificado (0\t0)`.

Alternativa de una sola vez: `registrar ... --commit` (abre, commitea, empuja y cierra).

Si el commit falla por un validador heredado: se corrige, o `--no-verify` **declarando el motivo en el asunto
y en el ledger** (`evidencia`). El bypass silencioso es incumplimiento.

### Paso 5 — Verifica que quedó conforme

```bash
python 60-Operaciones/Colmena/Scripts/registro_abejas.py verificar
```

Salida esperada: `CONFORME` y exit 0. `NO CONFORME` lista las violaciones con el commit culpable.

### Paso 6 — Reporta con la firma

En la respuesta final, la abeja dice con qué cerebro trabajó:

```
Firma: <proveedor>/<modelo> · <harness> · registro REG-...
Cierre: <sha> · push 0 0
```

---

## 5. Registro de skills — al pie de la letra de la biblioteca

Aplica a **toda** skill creada o actualizada, por cualquier abeja. La fuente es
`30-Biblioteca/skills/README.md`; el resumen vinculante:

1. **Skill en el perfil**: se registra con `skill_manage` en el perfil Hermes que la usa.
2. **Wiki independiente** en `30-Biblioteca/skills/<nombre-skill>.md` con: texto exacto del `SKILL.md`,
   descripción, **cada archivo acompañante completo inline**, método de verificación con salidas esperadas,
   buenas prácticas, perfiles que la manejan y enlaces.
3. **La wiki es la fuente canónica.** Si hay copia en disco (`60-Operaciones/Colmena/Scripts/`,
   carpeta de la skill), es derivada y se regenera desde la wiki.
4. **Checklist de autonomía total completo** al final de la wiki: `SKILL.md` inline, acompañantes enteros,
   rutas parametrizadas, comandos verificables, variantes Windows/Linux, árbol de fallos, reversibilidad,
   dependencias declaradas, cero secretos.
5. **Fila en la tabla "Skills registradas"** del índice con descripción breve y perfil principal.
6. **Referencia cruzada** desde `60-Operaciones/MOC-Operaciones.md` (o el MOC del área) y desde la sección
   de políticas correspondiente.
7. **Evidencia**: `validate_frontmatter.py`, `check_links.py` y `check_secrets.py` en exit 0, y la línea del
   ledger con `skills: ["<nombre> (creada)"]`.

La barra de aceptación, textual: **cualquier LLM sin vault y sin historial debe poder pegar la wiki como único
contexto y ejecutar la skill sin preguntar nada**. Una wiki que remite a rutas no incluidas está rota.

---

## 6. Clases de riesgo (no negociables)

| Clase | Ejemplos | Quién puede |
|---|---|---|
| `AUTO` | documentación, lint, tarjetas, validaciones, wikis de skills, reportes | cualquier abeja |
| `NOTIFICAR` | borradores, resúmenes, propuestas, altas de proveedor free | cualquier abeja, avisando |
| `APROBAR` | dinero, publicar, borrar, secretos, cambiar credenciales, `git push --force`, bajas de perfil | **solo humano**, con la aprobación citada en `evidencia` |

Una abeja que ejecuta una acción `APROBAR` sin aprobación citada genera línea `tipo: incumplimiento`
y el trabajo se revierte.

---

## 7. Cumplimiento: tres capas, ninguna opcional

| Capa | Qué hace | Dónde |
|---|---|---|
| **commit-msg hook** | rechaza el commit si falta `Firma-LLM` / `Firma-Agente` (merge exento) | `.githooks/commit-msg` |
| **pre-commit hook** | secretos + frontmatter + kanban + enlaces, sobre lo staged | `.githooks/pre-commit` |
| **auditoría** | firmas de todos los commits posteriores a la adopción, ledger completo, sincronía `origin` | `registro_abejas.py verificar` |

Instalar los hooks en un clon nuevo (no se versionan solos):

```bash
python 60-Operaciones/Colmena/Scripts/install_hooks.py          # instala pre-commit + commit-msg
python 60-Operaciones/Colmena/Scripts/install_hooks.py --check  # exit 0 si está instalado
```

### Excepciones declaradas

| Excepción | Tratamiento |
|---|---|
| Commits de la **Abeja Respaldadora** (`Respaldo automatico ...`) | Firmados como `script/backup-vault`; exentos de línea de ledger porque no aportan contenido (solo consolidan trabajo ya registrado). Es la única autorizada a usar `git add -A`: su función es barrer lo pendiente, así que no responde a R7. |
| **Merge commits** | Exentos de firma y de ledger. |
| `--no-verify` | Permitido solo con motivo declarado en el mensaje y en `evidencia`. Sin declaración = incumplimiento. |
| Historia previa al **2026-11-16** | No se reescribe. El baseline de auditoría es el commit que lleva `Politica-Firma: v1`. |

---

## 8. Árbol de fallos

| Síntoma | Causa probable | Fix |
|---|---|---|
| `commit-msg: commit bloqueado — falta la firma obligatoria` | commit a mano sin trailers | usar `registro_abejas.py cerrar`, o añadir los 4 trailers al mensaje |
| `ERROR ... no hay cambios staged que commitear` | ya estaba commiteado, o `paths` no coinciden | revisar `git status --short`; declarar las rutas reales |
| `push NO quedo verificado (conteo 1 0)` | otro agente empujó antes | el script ya intenta `pull --rebase`; si falla, resolver conflicto y repetir `cerrar` |
| `cannot spawn git-askpass` / cuelgue del push | helper interactivo sin TTY | verificar que existe `60-Operaciones/Colmena/Scripts/gcm-helper.sh`; runbook `push-sin-tty` |
| `verificar` → `no hay commit con 'Politica-Firma: v1'` | la política no se adoptó en git | `registrar ... --adoptar-politica --commit` una sola vez |
| `intervencion sin cierre` | sesión terminó antes de empujar | `cerrar --id REG-...`; si el trabajo se perdió, línea `correccion` |
| `commit sin firma` en un commit antiguo posterior al baseline | bypass con `--no-verify` | línea `incumplimiento` con el sha y corrección en el siguiente commit |
| `linea N del ledger no es JSON` | escritura manual rota | no se edita a mano: reparar con el script y anotar `correccion` |

---

## 9. Reversibilidad

- El ledger **nunca** se reescribe: revertir un hecho = nueva línea (`correccion` o `incumplimiento`) con `ref`.
- Revertir un cambio del vault = `git revert <sha>` firmado (proveedor/modelo de quien revierte).
- Los hooks se desactivan sin tocar historia: `python install_hooks.py --uninstall`.
- Nada de esta política autoriza a borrar datos: eso es `APROBAR`.

---

## 10. Cómo se audita la política (una línea)

```bash
python 60-Operaciones/Colmena/Scripts/registro_abejas.py verificar --json
python 60-Operaciones/Colmena/Scripts/registro_abejas.py listar --ultimos 20
```

Criterio de conformidad de la colmena: `conforme: true`, `remoto: "0\t0"` y cero `commit sin firma`
posteriores al baseline. Esa salida es la prueba que se cita; la memoria no cuenta.

## Ver también

- [[60-Operaciones/Colmena/CHANGELOG]] — historial de cambios de la colmena.
- [[60-Operaciones/Reports/POLITICA-REPORTES]] — qué se publica y qué se retracta.
- [[60-Operaciones/Crons/POLITICA-CRONS]] — silencio como resultado esperado.
- [[05-Sistema-IA/POLITICAS-OPERACION]] — costo y auditoría.
- [[05-Sistema-IA/SEGURIDAD]] — controles y reglas de secretos.
- [[60-Operaciones/Runbooks/push-sin-tty]] — push sin terminal interactiva.
- [[30-Biblioteca/skills/README]] — regla de autonomía total y registro de skills.
- [[30-Biblioteca/skills/firma-registro-colmena]] — skill wiki con los scripts inline.
