import os, yaml

IGNORES = {'.git','node_modules','dist','build','__pycache__','.venv'}

def is_text(path):
    try:
        with open(path, 'rb') as f:
            chunk = f.read(1024)
        return b'\x00' not in chunk
    except Exception:
        return False

def summarize_repo(root):
    files, ansible = [], { 'roles': 0, 'tasks': 0, 'uses_shell': 0 }
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORES]
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            files.append(rel)
            if fn.endswith(('.yml','.yaml')):
                try:
                    doc = yaml.safe_load(open(p))
                    if isinstance(doc, list):
                        ansible['tasks'] += len(doc)
                        ansible['uses_shell'] += sum(1 for t in doc if isinstance(t, dict) and ('shell' in t or 'command' in t))
                except Exception:
                    pass
    ansible['roles'] = sum(1 for f in files if '/roles/' in f)
    return { 'total_files': len(files), 'ansible': ansible }
