#!/usr/bin/env python3
"""Hook Stop: pede atualização do CLAUDE.md quando há mudança impactante."""
import json
import subprocess
import sys

IMPACT_DIRS = ("prompts/", "src/", "app/", "api/", "supabase/", "migrations/",
               ".claude/skills/", ".claude/hooks/", ".github/workflows/")
IMPACT_FILES = ("package.json", "requirements.txt", "pyproject.toml", "Dockerfile",
                "docker-compose.yml", "vercel.json", ".claude/settings.json")


def git(*args):
    result = subprocess.run(["git", "-c", "core.quotepath=false", *args],
                            capture_output=True, text=True)
    return result.stdout.splitlines() if result.returncode == 0 else []


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        payload = {}
    if payload.get("stop_hook_active"):
        return 0  # avisa só uma vez, sem loop

    root = git("rev-parse", "--show-toplevel")
    if not root:
        return 0
    top = ("-C", root[0])
    changed = set(git(*top, "diff", "--name-only", "--no-renames", "HEAD"))
    changed |= set(git(*top, "ls-files", "--others", "--exclude-standard"))
    changed |= set(git(*top, "diff", "--name-only", "--no-renames", "@{upstream}...HEAD"))

    impact = sorted(p for p in changed
                    if p.startswith(IMPACT_DIRS) or p in IMPACT_FILES)
    if not impact or "CLAUDE.md" in changed:
        return 0

    print("Mudanças impactantes sem atualização do CLAUDE.md: "
          + ", ".join(impact[:10])
          + ". Siga a seção 'Atualização automática' ou explique por que não é necessário.",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
