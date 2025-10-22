# Agent Refactor/Explainer — Demo Cloud (AE + ADK + Parser + CI/CD)

Demo funcional para leer repositorios, generar **hallazgos**, **plan de refactor** y **reporte MD**.
Incluye:
- Agente (TypeScript) con endpoints compatibles con **Agent Engine (AE)**.
- Manifiesto **ADK (AgentSpace)**.
- Microservicio **parser Python (FastAPI)**.
- **CI/CD en Bitbucket Pipelines**.
- Despliegue a **Cloud Run** (sin Terraform en esta versión demo).

## Ejecutar local
```bash
cp .env.example .env
make setup
make local
# En otra terminal:
curl -X POST http://localhost:8080/ae/explain -H 'content-type: application/json' -d '{"repo_url":"https://github.com/ansible/ansible-examples"}'
```
