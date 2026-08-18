# Inteligencia inmobiliaria georreferenciada — Medellín

MVP integrado para registrar, consultar y analizar proyectos e inmuebles de Medellín.

## Incluye

- API FastAPI con PostgreSQL + PostGIS: propiedades/proyectos con latitud-longitud, consultas por bounding box/radio, precios por m², transacciones, barrios y agregaciones.
- Frontend React + TypeScript + Vite: identificación de usuario, registro de propiedades con ubicación, observaciones de precio, transacciones, tabla filtrable e importación CSV.
- Migraciones PostGIS con datos semilla de referencia.

## Ejecutar el stack

Requiere Docker y Docker Compose:

```bash
docker compose up --build
```

- Aplicación: http://localhost:3000
- API y Swagger: http://localhost:8000/docs
- Salud: http://localhost:8000/health

La primera inicialización crea las tablas y carga los datos semilla mediante `backend_app/migrations/`.

## Desarrollo local

```bash
cd backend_app
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHONPATH=. .venv/bin/uvicorn app.main:app --reload --port 8000

cd ../frontend
npm install && npm run dev
```

Nota: en este entorno se verificaron el build del frontend y la importación de la aplicación FastAPI; Docker no está instalado aquí, por lo que el arranque completo de PostgreSQL/PostGIS no pudo ejecutarse localmente.
