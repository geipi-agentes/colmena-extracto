#!/usr/bin/env python3
"""Escáner de secretos para el vault y sus commits.

Uso:
    python check_secrets.py            # escanea archivos versionados
    python check_secrets.py --staged   # escanea solo lo preparado (pre-commit)
    python check_secrets.py --prompts  # escanea prompts de TODOS los perfiles (runtime)
    python check_secrets.py archivo... # escanea rutas concretas

Salida: una línea por hallazgo con archivo:línea y el tipo.
Exit codes: 0 limpio, 1 hallazgos, 2 error de entorno.

Diseñado para ser conservador: ignora ejemplos, placeholders y valores
obviamente ficticios para no bloquear los commits automáticos de la Respaldadora.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

VAULT = Path(__file__).resolve().parents[3]

TEXT_EXT = {
    ".md", ".txt", ".py", ".json", ".yaml", ".yml", ".sh", ".ps1",
    ".js", ".ts", ".html", ".css", ".toml", ".ini", ".cfg", ".csv",
    ".env", ".example",
}

PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    # Los proveedores usan prefijos con guion (sk-proj-, sk-svcacct-, sk-or-v1-).
    # Exigir solo [A-Za-z0-9] dejaba escapar 3 de 5 claves reales (hallazgo 78
    # de la auditoria integral 27-nov). El guion y el guion bajo se admiten
    # dentro del token; \b sigue delimitando el final correctamente.
    ("openai-key", re.compile(r"\bsk-[A-Za-z0-9_-]{32,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("connection-string", re.compile(r"://[^/\s:@]+:[^/\s@]{6,}@")),
    ("generic-secret", re.compile(
        r"(?i)\b(?:api[_-]?key|secret|token|password|passwd|contrase[nñ]a)\b"
        r"\s*[:=]\s*[\"'][^\"']{12,}[\"']"
    )),
    # 27-nov: credenciales SENA sin comillas escapaban al patron generic-secret.
    ("sena-password-sin-comillas", re.compile(r"^SENA_PASSWORD=[^\s\"']{6,}$", re.M)),
    ("sena-cedula-sin-comillas", re.compile(r"^SENA_CEDULA=[0-9]{6,}$", re.M)),
]

# Tokens que indican ejemplo/placeholder y no un secreto real.
ALLOW = (
    "example", "ejemplo", "placeholder", "redacted", "your-", "tu-",
    "xxxx", "<", ">", "...", "sample", "dummy", "changeme", "cambiar",
)


def git_files(staged: bool):
    cmd = ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"] if staged \
        else ["git", "ls-files"]
    try:
        out = subprocess.run(cmd, cwd=VAULT, capture_output=True, text=True, check=True)
    except Exception as e:
        print(f"check_secrets: no se pudo ejecutar git ({e})")
        return None
    return [line.strip() for line in out.stdout.splitlines() if line.strip()]


def scan_file(path: Path):
    findings = []
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return findings
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for name, rx in PATTERNS:
            if rx.search(line):
                # El allowlist solo aplica al patrón genérico; una clave
                # de alta confianza (AWS, GitHub, PEM, JWT...) siempre alerta.
                if name == "generic-secret" and any(token in low for token in ALLOW):
                    continue
                findings.append((str(path), n, name))
                break
    return findings


def scan_text(text: str, source: str):
    """Escanea un string (prompt de cron, salida de job) con los mismos patrones.

    Guardrail en runtime: los crons escriben con prompt libre y el pre-commit
    no los ve (no son archivos versionados). Se usa desde --prompts.
    """
    findings = []
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for name, rx in PATTERNS:
            if rx.search(line):
                if name == "generic-secret" and any(token in low for token in ALLOW):
                    continue
                findings.append((source, n, name))
                break
    return findings


def hermes_homes():
    """Raíces posibles de Hermes, sin duplicados y en orden estable.

    HERMES_HOME suele apuntar al perfil activo (.../hermes/profiles/<nombre>),
    no a la raiz que contiene profiles/. Si solo se mira ahi, un segundo perfil
    con jobs queda fuera del guardrail y el escaneo sigue diciendo "limpio".
    Se anade siempre la raiz global para cubrir todos los perfiles.
    """
    candidates = []
    env = os.environ.get("HERMES_HOME")
    if env:
        p = Path(env).resolve()
        candidates.append(p)
        if p.parent.name == "profiles":
            candidates.append(p.parent.parent)
    candidates.append(Path.home() / "AppData" / "Local" / "hermes")
    seen, out = set(), []
    for c in candidates:
        key = str(c).lower()
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out


def prompt_files():
    """Todos los jobs.json de todos los perfiles -> (origen, texto del prompt).

    El origen conserva el nombre del perfil para que un hallazgo no sea
    ambiguo cuando dos perfiles tengan un job con el mismo nombre.
    """
    out = []
    seen = set()
    for home in hermes_homes():
        files = sorted(home.glob("profiles/*/cron/jobs.json")) + [home / "cron" / "jobs.json"]
        for p in files:
            if not p.is_file():
                continue
            real = p.resolve()
            key = str(real).lower()
            if key in seen:
                continue
            seen.add(key)
            try:
                datos = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            jobs = datos.get("jobs", datos) if isinstance(datos, dict) else datos
            if isinstance(jobs, dict):
                jobs = jobs.values()
            perfil = p.parent.parent.name if p.parent.name == "cron" else "global"
            for j in jobs:
                if not isinstance(j, dict):
                    continue
                origen = f"{perfil}:{j.get('name') or j.get('id', '?')}"
                # Un job --no-agent tiene prompt vacio y su comando vive en
                # 'script' (y rutas en 'workdir'/'monitor_*'). Escanear solo
                # 'prompt' lo omite en silencio y da falsa cobertura: 28-nov,
                # job 6d8c64ac7a56 no se revisaba aunque esta vivo.
                textos = []
                prompt = j.get("prompt") or ""
                if prompt:
                    textos.append(prompt)
                for campo in ("script", "workdir", "monitor_script",
                              "monitor_url", "context_from"):
                    valor = j.get(campo)
                    if isinstance(valor, str) and valor:
                        textos.append(valor)
                if textos:
                    out.append((origen, "\n".join(textos)))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--staged", action="store_true")
    ap.add_argument("--prompts", action="store_true",
                    help="escanea prompts de cron jobs (guardrail runtime)")
    ap.add_argument("paths", nargs="*")
    args = ap.parse_args()

    if args.prompts:
        pairs = prompt_files()
        archivos = sorted({origen.split(":", 1)[0] for origen, _ in pairs})
        cobertura = f"{len(pairs)} prompt(s) en {len(archivos)} archivo(s)"
        if not pairs:
            # Un escaneo sin prompts no puede decir "limpio": es error de entorno.
            print(f"check_secrets --prompts: SIN PROMPTS — cobertura 0 "
                  "(revisar HERMES_HOME y cron/jobs.json)")
            return 2
        findings = []
        for source, prompt in pairs:
            findings.extend(scan_text(prompt, source))
        if findings:
            print(f"check_secrets --prompts: {len(findings)} hallazgo(s) en {cobertura}")
            for source, line, kind in findings:
                print(f"  [SECRETO] {source}:{line} -> {kind}")
            return 1
        print(f"check_secrets --prompts: limpio ({cobertura} sin secretos)")
        return 0

    if args.paths:
        files = args.paths
    else:
        files = git_files(args.staged)
        if files is None:
            return 2

    findings = []
    scanned = 0
    for rel in files:
        path = VAULT / rel
        if not path.is_file():
            continue
        if path.suffix.lower() not in TEXT_EXT and path.name not in {".env", ".env.example"}:
            continue
        scanned += 1
        findings.extend(scan_file(path))

    if findings:
        print(f"check_secrets: {len(findings)} hallazgo(s) en {scanned} archivo(s)")
        for path, line, kind in findings:
            print(f"  [SECRETO] {path}:{line} -> {kind}")
        print("  Corrige o usa un placeholder antes de commitear.")
        return 1

    print(f"check_secrets: limpio ({scanned} archivo(s) escaneado(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
