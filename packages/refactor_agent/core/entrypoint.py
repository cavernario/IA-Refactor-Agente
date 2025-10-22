# packages/refactor_agent/core/entrypoint.py
from pathlib import Path
import argparse, json, sys
from refactor_agent.core.code_reader import read_repository
from refactor_agent.core.analyzer import analyze_repo
from refactor_agent.core.apply import apply_changes
from refactor_agent.core.reporter import write_outputs

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", default=".", help="Ruta al repositorio a analizar")
    p.add_argument("--include", nargs="*", default=["**/*.yml","**/*.yaml","**/*.md","**/*.py"])
    p.add_argument("--exclude", nargs="*", default=["**/.venv/**","**/node_modules/**",".git/**"])
    p.add_argument("--plan", action="store_true", help="Solo genera plan/changeset (dry-run)")
    p.add_argument("--apply", action="store_true", help="Escribe cambios a disco")
    p.add_argument("--branch", default="refactor/ansible-auto", help="Nombre de branch si se aplica")
    args = p.parse_args()

    repo = str(Path(args.repo).resolve())
    files = read_repository(repo, include=args.include, exclude=args.exclude)

    findings, changeset = analyze_repo(files, repo_root=repo)
    outputs = write_outputs(repo, findings, changeset)  # report.md + findings.json + changeset.diff

    if args.apply:
        summary = apply_changes(changeset)  # escribe archivos modificados con backup
        print(json.dumps({"status":"applied","outputs":outputs,"summary":summary}, ensure_ascii=False))
    else:
        print(json.dumps({"status":"planned","outputs":outputs,"num_changes":len(changeset)}, ensure_ascii=False))
