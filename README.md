# Colmena — governance extract

An extract from **Colmena**, a personal second brain and autonomous agent hive I run as a
Markdown vault versioned in git. This repository is a **curated slice**, not the whole thing:
it holds the governance layer — the part that decides *what an agent may do, how it proves it,
and how every action is auditable afterwards*.

The full vault has 682 notes, 129 deterministic Python scripts, 107 indexed skills and 1,400+
commits. This extract exposes the rules, not the work.

---

## Why this exists

Most "agent frameworks" solve orchestration. The harder problem is **accountability**: an
autonomous system that acts all day needs a way to answer, months later, *which model did this,
under which harness, with whose approval, and can I verify it?*

Colmena answers that with five mechanisms, all present in this extract:

| Mechanism | Problem it solves | Where |
|---|---|---|
| **Hard rules** | Agents invent numbers, leak secrets, act without asking | `AGENTS.md` |
| **Risk classes** | Not every action deserves the same gate | `AGENTS.md` §5 |
| **Signature + ledger** | "Who did this and can you prove it?" | `POLITICA-FIRMA-Y-REGISTRO.md` |
| **Endpoint policy** | Untrusted web content drives agent decisions | `POLITICA-ENDPOINTS-Y-EJECUCION.md` |
| **Leak gate** | Secrets and PII reaching a public repo | `Scripts/check_secrets.py`, `auditar_fuga.py` |

---

## The design decisions worth stealing

**1. Deterministic ⇒ script, never a prompt.**
If a task is an `if`, a count, a validation or a copy, it is Python. A cron job that wakes a
language model costs tokens and can hallucinate; a script costs zero and returns the same answer
every time. The vault enforces this: 129 scripts exist precisely so the models are not asked to
do arithmetic.

**2. The repository is the deliverable.**
"If it isn't written here, it doesn't exist." Inventories, maps and registries are **generated**
from real state and stamped `generated_at` — never hand-maintained, because hand-maintained
inventories drift from reality within a week.

**3. Risk classes, not vibes.**
Every action is classified before it runs:

- `AUTO` — documentation, lint, cards, validations. Runs unattended.
- `NOTIFICAR` — drafts, summaries. Runs, then tells a human.
- `APROBAR` — **always a human**: money, publishing, deletion, secrets, credential changes.

An agent cannot escalate its own class. This is the single most useful line of defence against
a well-meaning model doing something irreversible.

**4. A commit cannot contain its own SHA — so closure is a separate record.**
The signature policy requires a closing row in the ledger. This creates a known, documented
edge case: the closure record references a commit, so it must be written *after* the commit
exists. The verifier flags every closure commit as "commit without a closing line" for exactly
that reason, and the policy documents it instead of pretending the check is perfect.

**5. Verification is a screenshot, not a DOM read.**
A recurring failure mode: an agent reports success because a click returned `ok`. The policy
requires the **rendered artefact** — the screenshot, the exported file, the `0 0` against the
remote. "It worked" is not evidence. This rule was written after a DOM read confidently reported
an empty chat that was, on screen, full of messages.

---

## What is deliberately *not* here

This extract excludes: client data, pricing and margins, personal financial records, incident
logs, internal criticism, and the media assets. The governance layer is publishable; the
business it governs is not.

`auditar_fuga.py` is the gate that enforces this. It scans for eleven classes of leak —
provider tokens, GitHub PATs, Google API keys, Slack tokens, JWTs, private keys, personal
emails, Colombian phone numbers, COP prices, local filesystem paths, and references to the
private directory — and exits non-zero if any is found:

```bash
python auditar_fuga.py .
# VEREDICTO: LIMPIO - apto para publicar   (exit 0)
```

It runs before every push. A leak gate that is not automated is a leak gate that does not exist.

---

## Reading order

1. `AGENTS.md` — the eleven hard rules. Start here.
2. `60-Operaciones/Colmena/GOBERNANZA-UNIFICADA.md` — the single verifiable entry point.
3. `60-Operaciones/Colmena/POLITICA-FIRMA-Y-REGISTRO.md` — signature, ledger, closure.
4. `60-Operaciones/Colmena/POLITICA-ENDPOINTS-Y-EJECUCION.md` — treating the web as data.
5. `30-Biblioteca/skills/firma-registro-colmena.md` — the skill that enforces #3.
6. `30-Biblioteca/skills/hallazgos-verificables.md` — what counts as proof.

---

## Context

Built and maintained by **Juan Guarín** ([@JPMedellinTours](https://x.com/JPMedellinTours)),
Medellín, Colombia. The hive runs daily: deterministic jobs for the mechanical work, language
models for judgement, a human gate for anything that touches money or the public.

More: [jp-agentes-ia.nekodex1980.workers.dev](https://jp-agentes-ia.nekodex1980.workers.dev/)

---

*This extract is documentation of a private system. It is shared to show the governance model,
not to distribute the vault.*
