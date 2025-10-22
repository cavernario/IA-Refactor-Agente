# packages/refactor_agent/core/code_reader.py
import os, fnmatch

def _match_any(path, patterns):
    return any(fnmatch.fnmatch(path, pat) for pat in patterns)

def read_repository(repo_path: str, include, exclude):
    data = {}
    for root, _, files in os.walk(repo_path):
        for name in files:
            fpath = os.path.join(root, name)
            rel = os.path.relpath(fpath, repo_path)
            norm = rel.replace("\\","/")
            if not _match_any(norm, include): 
                continue
            if _match_any(norm, exclude):
                continue
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    data[norm] = f.read()
            except Exception:
                pass
    return data
