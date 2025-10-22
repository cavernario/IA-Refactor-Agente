# packages/refactor_agent/core/analyzer.py
import re
from difflib import unified_diff

def analyze_repo(files: dict, repo_root: str):
    findings = []
    changeset = []  # [{path, before, after, rule_id, description}]

    for path, content in files.items():
        if not (path.endswith(".yml") or path.endswith(".yaml")):
            continue

        original = content
        modified = content

        # R1: shell/command -> módulos Ansible, añade changed_when/idempotencia
        # Heurística básica: si usa shell con cp/mkdir/rm/echo → sugerir módulo file/copy/lineinfile
        if re.search(r'^\s*-\s*(shell|command):', modified, flags=re.M):
            findings.append({"path": path, "rule":"R1", "msg":"Uso de shell/command detectado. Sugerir módulos nativos y idempotencia."})
            # ejemplo conservador: insertar changed_when si no existe
            if "changed_when:" not in modified:
                modified = re.sub(r'(^\s*-\s*(shell|command):[^\n]*\n(?:\s+[^\n]*\n)*)',
                                  r'\1  changed_when: false\n',
                                  modified, flags=re.M)

        # R2: faltan tags → agrega tags: [refactor, auto]
        # (solo cuando hay 'tasks:' y no hay 'tags:')
        if re.search(r'^\s*tasks:\s*$', modified, flags=re.M):
            # agrega tags a cada task sin tags
            def add_tags_to_tasks(text):
                lines = text.splitlines(True)
                out, i = [], 0
                while i < len(lines):
                    out.append(lines[i])
                    if re.match(r'^\s*-\s*name:\s*', lines[i]):
                        # busca si en las siguientes 8 líneas hay 'tags:'
                        window = ''.join(lines[i:i+8])
                        if 'tags:' not in window:
                            out.append(re.match(r'^(\s*)', lines[i]).group(1) + "  tags: [refactor, auto]\n")
                    i += 1
                return ''.join(out)
            new = add_tags_to_tasks(modified)
            if new != modified:
                modified = new
                findings.append({"path": path, "rule":"R2", "msg":"Se agregaron tags por task (refactor, auto)."})

        # R3: permisos de archivo explícitos en file/template/copy sin mode
        if re.search(r'^\s*-\s*(file|template|copy):', modified, flags=re.M):
            # añade mode: '0644' cuando no existe
            def ensure_mode(task_block):
                if "mode:" not in task_block:
                    indent = re.match(r'^(\s*)-\s*(file|template|copy):', task_block).group(1)
                    return re.sub(r'^', indent+"  mode: '0644'\n", task_block, count=1, flags=re.M)
                return task_block

            blocks = re.split(r'(\n\s*-\s*(?=name:|file:|template:|copy:))', modified)
            rebuilt = []
            for i in range(len(blocks)):
                if re.match(r'\n\s*-\s*(name:|file:|template:|copy:)', blocks[i] or ''):
                    blk = blocks[i]
                    blk2 = ensure_mode(blk)
                    rebuilt.append(blk2)
                else:
                    rebuilt.append(blocks[i])
            new2 = ''.join(rebuilt)
            if new2 != modified:
                modified = new2
                findings.append({"path": path, "rule":"R3", "msg":"Se añadió mode: '0644' a tareas de archivo sin permisos definidos."})

        if modified != original:
            diff = ''.join(unified_diff(original.splitlines(True), modified.splitlines(True), fromfile=path, tofile=path))
            changeset.append({
                "path": path,
                "before": original,
                "after": modified,
                "rule_id": "mixed",
                "description": "Refactor Ansible (idempotencia/tags/permisos)"
            })

    return findings, changeset
