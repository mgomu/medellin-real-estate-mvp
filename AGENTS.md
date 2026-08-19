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
- Backend setup: `cd backend_app && make setup`
- Backend smoke test: `cd backend_app && make test`
- Backend servidor: `cd backend_app && make run`
- Frontend instalación: `cd frontend && npm ci`
- Frontend desarrollo: `cd frontend && npm run dev`
- Frontend build: `cd frontend && npm run build`

Docker es necesario para validar el stack completo. No declarar la integración completa como verificada si Docker/PostGIS no están disponibles.

## Informe obligatorio antes del PR

Reportar archivos modificados, comandos ejecutados y resultados, criterios de aceptación cumplidos, comprobaciones omitidas, riesgos y próximo paso.
