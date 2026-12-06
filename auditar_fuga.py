#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Auditoria de fuga de datos sobre el repo extracto antes de publicarlo.
Determinista: 0 falsos negativos por criterio subjetivo, todo por patron.
"""
import re, sys, pathlib

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")

PATTERNS = {
    "token_sk":       re.compile(r"\bsk-[A-Za-z0-9]{20,}"),
    "token_gh":       re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{25,})"),
    "google_api":     re.compile(r"\bAIza[0-9A-Za-z_-]{30,}"),
    "slack":          re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    "jwt":            re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\."),
    "private_key":    re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |PGP )?PRIVATE KEY-----"),
    "email_personal": re.compile(r"[A-Za-z0-9._%+-]+@(?:gmail|hotmail|outlook|yahoo|live|icloud)\.[a-z]{2,}", re.I),
    "phone_co":       re.compile(r"(?:\+57[\s-]?)?\b3\d{2}[\s-]?\d{3}[\s-]?\d{4}\b"),
    "cop_price":      re.compile(r"\$\s?\d{1,3}(?:\.\d{3}){1,3}"),
    "win_path":       re.compile(r"[Cc]:[/\\]Users[/\\][A-Za-z0-9_.-]+"),
    "private_dir":    re.compile(r"99-Privado"),
}

# emails genericos de infraestructura que NO son dato personal
EMAIL_WHITELIST = {"users.noreply.github.com", "noreply.github.com", "example.com", "example.org"}

# cifras monetarias de fuentes publicas citadas (sanciones, casos de la industria).
# NO son tarifas de JP: se verifican en contexto antes de blanquear.
MONEY_WHITELIST = {"A$439.000"}  # multa a Deloitte, arXiv 2411.01042

hits = {k: [] for k in PATTERNS}
# el propio auditor declara los patrones: no se audita a si mismo.
# los .gitignore DEBEN nombrar lo que excluyen: la mencion es la exclusion, no una fuga.
files = sorted(p for p in ROOT.rglob("*")
               if p.is_file() and ".git" not in p.parts
               and p.name not in ("auditar_fuga.py", ".gitignore"))

for f in files:
    try:
        txt = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    for i, line in enumerate(txt.splitlines(), 1):
        for name, rx in PATTERNS.items():
            for m in rx.finditer(line):
                s = m.group(0)
                if name == "email_personal":
                    dom = s.split("@", 1)[1].lower()
                    if dom in EMAIL_WHITELIST:
                        continue
                if name == "cop_price":
                    ctx = line[max(0, m.start() - 2):m.end()]
                    if any(w in ctx for w in MONEY_WHITELIST):
                        continue
                hits[name].append(f"{f.relative_to(ROOT)}:{i}  {s[:80]}")

print(f"ARCHIVOS AUDITADOS: {len(files)}")
print(f"BYTES TOTALES: {sum(p.stat().st_size for p in files)}")
print("-" * 70)
bad = 0
for name in PATTERNS:
    h = hits[name]
    status = "OK" if not h else f"!!! {len(h)} HALLAZGO(S)"
    print(f"{name:16s} {status}")
    if h:
        bad += len(h)
        for x in h[:6]:
            print(f"    {x}")
print("-" * 70)
print("VEREDICTO:", "LIMPIO - apto para publicar" if bad == 0 else f"NO PUBLICAR - {bad} hallazgo(s)")
sys.exit(0 if bad == 0 else 1)
