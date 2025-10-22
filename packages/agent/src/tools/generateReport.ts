export async function generateReport({ analysis, repo_url, mode = 'explain' as 'explain'|'refactor' }) {
  const a = analysis?.summary?.ansible || { tasks: 0, uses_shell: 0, roles: 0 };
  const findings = [
    `Se detectaron ${a.tasks} tasks Ansible`,
    `${a.uses_shell} usos de shell/command (candidatos a módulos idempotentes)`,
    `${a.roles} roles detectados`
  ];
  const changeset = [
    'Reemplazar tasks shell/command por módulos nativos (get_url, unarchive, lineinfile, service, etc.)',
    'Aplicar tags y no_log donde corresponda',
    'Desduplicar tasks repetidas en roles comunes'
  ];
  const md = `# Reporte (demo)\n\n**Repo:** ${repo_url}\n\n## Hallazgos\n- ${findings.join('\n- ')}\n\n## Plan de refactor\n- ${changeset.join('\n- ')}\n`;
  return { md, changeset, findings, mode };
}
