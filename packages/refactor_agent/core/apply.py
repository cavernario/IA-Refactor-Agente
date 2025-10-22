# packages/refactor_agent/core/apply.py
import os, shutil, time

def apply_changes(changeset):
    backups = []
    for ch in changeset:
        p = ch["path"]
        if not os.path.exists(p):
            continue
        backup = f"{p}.bak.{int(time.time())}"
        shutil.copy2(p, backup)
        with open(p, "w", encoding="utf-8") as f:
            f.write(ch["after"])
        backups.append(backup)
    return {"files_changed": len(changeset), "backups": backups}
