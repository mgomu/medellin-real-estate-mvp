# Hermes multi-repo workflow

## Reglas

- No trabajar directamente en `main` o `master`; usar una rama y un worktree por issue.
- No leer, imprimir, modificar ni commitear secretos.
- Mantener cada cambio limitado al alcance de su issue.
- Usar Conventional Commits.
- No hacer merge, publicar releases ni desplegar sin aprobación humana explícita.
- No ejecutar migraciones o seed contra entornos compartidos sin autorización.
- No declarar éxito sin ejecutar las verificaciones reales.

## Arquitectura

- Backend: FastAPI/Python en `backend_app/`.
- Frontend: React + TypeScript + Vite en `frontend/`.
- Persistencia: PostgreSQL + PostGIS mediante Docker Compose.

## Comandos del proyecto

- Stack completo: `docker compose up --build`
- Backend setup: `cd backend_app && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- Backend servidor: `cd backend_app && PYTHONPATH=. .venv/bin/uvicorn app.main:app --reload --port 8000`
- Frontend instalación: `cd frontend && npm install`
- Frontend desarrollo: `cd frontend && npm run dev`
- Frontend build: `cd frontend && npm run build`
- Verificación manual: `curl http://localhost:8000/health`, `curl http://localhost:8000/properties/` y `curl http://localhost:8000/analytics/market-summary`

## Comandos no confiables todavía

- No usar `make test`: referencia `backend_app/test_app.py`, que no existe, y Python 3.11 aunque el proyecto usa Python 3.12.
- No usar `make db-migrate` sin revisar primero sus referencias a archivos inexistentes.
- No usar `docker compose down -v` sin autorización explícita: elimina los volúmenes y los datos locales.

Docker es necesario para validar el stack completo. No declarar la integración completa como verificada si Docker/PostGIS no están disponibles.

## Riesgos conocidos

- El backend no debe desplegarse públicamente sin revisar CORS y autenticación.
- Las credenciales de PostgreSQL deben migrarse a variables de entorno antes de producción.
- Las migraciones y seeds afectan datos persistentes y requieren confirmar el volumen objetivo.

## Informe obligatorio antes del PR

Reportar archivos modificados, comandos ejecutados y resultados, criterios de aceptación cumplidos, comprobaciones omitidas, riesgos y próximo paso.
