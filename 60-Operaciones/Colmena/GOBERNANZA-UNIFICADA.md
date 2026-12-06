---
title: Gobernanza unificada de la colmena
tags: [gobernanza, politica, colmena, normativa]
created: 2026-11-19
updated: 2026-11-19
tipo: politica
estado: activo
alcance: global
---

# Gobernanza unificada de la colmena

> **Un solo proceso verificable** para toda la gobernanza de la colmena: reglas de oro, políticas,
> prioridades, skills, registro, firma, commit y push. No seis reglas sueltas que cada abeja interprete
> a su manera.

## 1. El comando único

```bash
python 60-Operaciones/Colmena/Scripts/gobernanza.py preflight   # qué leer al iniciar sesión
python 60-Operaciones/Colmena/Scripts/gobernanza.py check       # intervene abierta, canario, rutas
python 60-Operaciones/Colmena/Scripts/gobernanza.py check --id REG-...  # intervene concreta
python 60-Operaciones/Colmena/Scripts/gobernanza.py cerrar --id REG-... --asunto "..." [--force declarado] 
python 60-Operaciones/Colmena/Scripts/gobernanza.py verificar   # firma + push 0 0 + deriva
python 60-Operaciones/Colmena/Scripts/gobernanza.py sync        # regenerar manifiesto (0 tokens)
python 60-Operaciones/Colmena/Scripts/validar_creacion_unificada.py --declaracion <json>  #arte y criterios PhD
```

`verificar` devuelve exit 0 **sólo** si `remoto == 0\t0`, `deriva == []` y `firma.conforme == true`.
Si la firma está NO CONFORME aunque el remoto esté sincronizado, devuelve exit 1: así el cron semanal
de gobernanza detecta la no conformidad en lugar de callarla.

Es determinista: Python estándar, **0 tokens de LLM**.

## 2. Manifiesto de autoridad

`60-Operaciones/Colmena/gobernanza-manifiesto.json` contiene el SHA256 de **las 28 fuentes de autoridad** del vault y el canario del índice de skills:

| ID | Fuente |
|---|---|
| politica_global_abierta | `POLITICA-GLOBAL-ABEJAS.md` (ley suprema, raíz) |
| reglas_de_oro | `AGENTS.md` |
| home | `Home.md` |
| indice_skills | `30-Biblioteca/skills/README.md` |
| firma_y_registro | `60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO.md` |
| enrutamiento | `05-Sistema-IA/POLITICA-ENRUTAMIENTO.md` |
| politica_viralidad | `05-Sistema-IA/POLITICA-VIRALIDAD-CONTENIDO.md` |
| politica_publicacion_unificada | `05-Sistema-IA/POLITICA-PUBLICACION-UNIFICADA.md` (puerta única de publicación, creación y edición) |
| crons | `60-Operaciones/Crons/POLITICA-CRONS.md` |
| reportes | `60-Operaciones/Reports/POLITICA-REPORTES.md` |
| objetivos_90d | `10-Estrategia/Objetivos-90d.md` (O1/O2/O3) |
| moc_estrategia / moc_proyectos | MOCs rectores |
| moc_nucleo / moc_sistema_ia / moc_operaciones | MOCs de núcleo, sistema y operación |
| protocolo_migracion / protocolo_promocion | Protocolos de IA |
| roster_maestro / seguridad / guia_auditoria | Roster, seguridad y método de auditoría |
| moc_activos / moc_canales / moc_biblioteca | MOCs de activos, canales y biblioteca |
| moc_produccion / moc_analytics | MOCs de producción y analítica |

Si cualquiera cambia, `preflight` y `check` reportan **deriva** y hay que releer antes de seguir.

## 3. Las cuatro capas

| Capa | Mecanismo | Cubre |
|---|---|---|
| L1 sesión | `AGENTS.md` raíz + plantillas en `Plantillas-Gobernanza/` (Claude, OpenCode, Kilo, OpenClaw, Aider) | LLM que inicia sesión en el vault |
| L2 config | `instructions[]` de OpenCode/Kilo apuntando al índice | LLM externo que no autodiscubre `AGENTS.md` |
| L3 gate | `.githooks/commit-msg` exige seis trailers; `registro_abejas.py` los genera | **cualquier LLM que escriba en el vault**, sin importar harness |
| L4 auditoría | `gobernanza.py verificar` + `registro_abejas.py verificar` | deriva, firmas y push `0 0`; exit 1 si cualquiera no conforme |

## 4. Canario y trailers

El índice de skills lleva una línea no secreta:

```
CANARIA-GOBERNANZA: 2026-11-19-CROUTON
```

`registro_abejas.py` la lee y añade al mensaje de commit:

```
Firma-LLM: <proveedor>/<modelo>
Firma-Harness: <harness>
Firma-Agente: <quien responde>
Registro: <REG-...>
Indice-Leido: 2026-11-19-CROUTON
Gobernanza: v1
```

`commit-msg` bloquea el commit si falta cualquiera de los seis, y **rechaza explícitamente**
`Indice-Leido: SIN-CANARIO`. `registro_abejas.py` tampoco firma si el índice no contiene el marker.
Esto convierte «por favor lee el índice» en «no puedes escribir sin haberlo leído».

## 5. Qué se verifica en cada intervención

**A2 aplicado:** los puntos de esta lista son comprobaciones ejecutadas por `check()`, no deseos.
Además, `cerrar` **exige check en verde** antes de firmar (A3); `--force` requiere motivo en el asunto.

- Intervención abierta en el ledger **antes** del primer edit. Las líneas con su `-C` de cierre quedan
  excluidas; `check --id REG-...` permite auditar una intervención concreta.
- Identidad real (proveedor/modelo/harness/agente), riesgo declarado y rutas acotadas.
- Canario en la evidencia (prueba de lectura del índice).
- **Sincronización de skills (regla de oro 21-nov):** si una skill se actualizó en cualquier perfil,
  harness o conversación, la wiki `30-Biblioteca/skills/<skill>.md` tiene el texto más reciente y su
  fila en el índice está al día. La copia del perfil no cuenta como versión canónica.
- Clase de riesgo: `AUTO` documenta · `NOTIFICAR` avisa · `APROBAR` requiere humano (dinero, publicar, borrar, secretos).
- Regla determinista: si es un `if`, conteo o validación, va en script Python (0 tokens).
- Sin secretos en notas, prompts, logs ni conversación: nombre y longitud, nunca valores.
- Validadores: `validate_frontmatter`, `validate_kanban`, `check_links`, `check_secrets` y
  **`validar_creacion_unificada`** (arte primero + todos los criterios PhD; bloquea cualquier
  intervención de contenido sin `CREACION-UNIFICADA: <ruta>` en la evidencia).
- Cierre: commit firmado + push verificado (`git rev-list --left-right --count origin/master...HEAD` → `0 0`).
- Prioridades: toda iniciativa debe trazarse a O1, O2 u O3 de [[10-Estrategia/Objetivos-90d]].
- Toda skill creada dentro o fuera de una conversación se reporta en [[30-Biblioteca/skills/README]].

## 6. Límites honestos

- Un LLM que nunca escribe en el vault no puede ser forzado técnicamente; para eso están L1/L2.
- `--no-verify` sigue disponible pero debe declararse en el asunto y en el ledger (auditoría L4).
- El canario prueba que el agente tuvo el contenido, no que lo internalizó; la firma y el ledger dan trazabilidad.
- La sincronización de skills ahora es **verificable**: `check()` compara el `SKILL.md` incrustado en cada wiki con las copias de los perfiles (`gobernanza.py`, 0 tokens). Falla si una copia única es más reciente que la wiki (`wiki_desactualizada`). Las diferencias entre varios perfiles de plugin se reportan como `multi_perfil` informativo, las wikis sin bloque `markdown` como `sin_bloque` y los symlinks/copias de herramientas externas (ej. `ego-browser`) como `gestionado`; ninguno bloquea el cierre.

## 7. Evidencia y estado de la auditoría (19-nov)

- **15 pruebas TDD** en `Scripts/test_gobernanza.py`, todas en verde. Ejecutar desde esa carpeta:
  `python3 -m unittest test_gobernanza -q`.
- `gobernanza.py preflight` → 26 normativas, canario leído, deriva ninguna (medido).
- `gobernanza.py check` / `check --id REG-...` → valida intervención abierta, canario y rutas (medido).
- Gate del hook probado con mensajes falsos: 4 trailers → exit 1; 6 trailers → exit 0;
  `Indice-Leido: SIN-CANARIO` → exit 1.
- Plantillas para 5 harnesses externos con paths verificados de sus docs.

**Correcciones aplicadas tras la auditoría del propio documento:** B1 (intervenciones cerradas ya no
cuentan como abiertas), B2 (canary falso rechazado en hook y en `registro_abejas.py`), A4 (`check --id`),
A5 (evidencia generada, no escrita a mano).

**A1/A2/A3 aplicados:** manifiesto de 26 fuentes · `check` verifica trazabilidad O1/O2/O3, fila del
índice para skills y los 4 validadores (la deuda de `validate_frontmatter` en notas ajenas se tolera
sólo cuando ninguna ruta propia aparece en el log) · `cerrar` exige `check --id` en verde, con
`--force` declarado como única salida.

## Ver también

- [[POLITICA-GLOBAL-ABEJAS]] — ley suprema, obligatoria para abejas internas y externas.
- [[AGENTS.md]] — regla de oro y reglas duras.
- [[60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO]] — firma y cierre.
- [[30-Biblioteca/skills/README]] — índice canónico, fuente del canario.
- [[10-Estrategia/Objetivos-90d]] — prioridades O1/O2/O3.
- [[60-Operaciones/Colmena/Plantillas-Gobernanza/README]] — instalación por harness.
