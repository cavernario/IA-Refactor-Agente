import os, json

def write_outputs(repo_root, findings, changeset):
    outdir = os.path.join(repo_root, "outputs")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "findings.json"), "w", encoding="utf-8") as f:
        json.dump(findings, f, ensure_ascii=False, indent=2)
    # diff global
    diffs = []
    for ch in changeset:
        diffs.append(f"### {ch['path']}\n```\n{ch.get('diff','')}\n```")
    with open(os.path.join(outdir, "report.md"), "w", encoding="utf-8") as f:
        f.write("# Refactor plan\n\n")
        f.write(f"- Archivos con cambios: {len(changeset)}\n")
        f.write(f"- Hallazgos: {len(findings)}\n\n")
        f.write("## Detalle\n")
        for item in findings[:100]:
            f.write(f"- {item['path']}: {item['rule']} — {item['msg']}\n")
    # opcional: guarda cambios como patches/diff unificado por archivo
    for i, ch in enumerate(changeset):
        with open(os.path.join(outdir, f"change_{i:03d}.diff"), "w", encoding="utf-8") as f:
            f.write(ch.get("diff",""))
    return {"findings":"outputs/findings.json","report":"outputs/report.md"}
