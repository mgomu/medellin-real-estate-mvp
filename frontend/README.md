# Inmobiliaria Medellín — Frontend de Registro de Datos

Interfaz web para el registro manual y por agente de datos inmobiliarios georreferenciados de Medellín.

## Funcionalidades

1. **Registrar Propiedad/Proyecto** — Formulario con nombre, tipo (vivienda/comercial/lote/oficina/industrial), estado, desarrollador, dirección y selector de ubicación en mapa (Leaflet + OpenStreetMap)

2. **Observación de Precio/m²** — Registro de precios por metro cuadrado para propiedades existentes, con fuente, moneda (COP/USD) y fecha

3. **Registrar Transacción** — Registro de ventas, arriendos y cesiones con campos de comprador, vendedor, corredor, cálculo automático de precio/m²

4. **Lista de Propiedades** — Tabla con filtros por tipo y estado, edición inline del estado con click, eliminación

5. **Importar CSV** — Subida de spreadsheets con vista previa, validación, plantilla descargable, y reporte de éxitos/errores

6. **Identificación de Usuario** — Login por nombre (sin contraseña), se crea usuario automáticamente si no existe

## Stack

- React 19 + TypeScript
- Vite (build tool)
- Tailwind CSS 3
- Leaflet + React-Leaflet (mapa)
- Papa Parse (CSV parsing)

## Desarrollo

```bash
# Instalar dependencias
npm install

# Iniciar servidor de desarrollo (con proxy al backend en :8000)
npm run dev

# Abrir http://localhost:5173
```

## Variables de entorno

| Variable | Default | Descripción |
|----------|---------|-------------|
| `VITE_API_URL` | `''` (usa proxy) | URL base de la API backend |

En desarrollo, Vite proxea `/properties`, `/transactions`, `/analytics`, `/users`, `/neighborhoods` a `http://localhost:8000`.

## Docker

```bash
# Solo frontend (necesita backend corriendo en :8000)
docker compose up frontend

# Stack completo (db + api + frontend)
docker compose up
# Frontend: http://localhost:3000
# API docs: http://localhost:8000/docs
```

## Estructura

```
src/
├── api.ts                 # Cliente API (fetch wrapper + tipos)
├── App.tsx                # Layout principal con tabs
├── UserContext.tsx         # Context de usuario (login/logout)
├── LoginForm.tsx           # Formulario de login por nombre
├── RegisterProperty.tsx    # Formulario de registro de propiedad
├── PriceObservationForm.tsx # Formulario de observación de precio
├── TransactionForm.tsx     # Formulario de transacción
├── PropertyTable.tsx       # Tabla de propiedades con filtros
├── CsvImport.tsx           # Importación masiva CSV
├── MapPicker.tsx           # Selector de ubicación con Leaflet
├── Toast.tsx               # Notificaciones toast
├── main.tsx                # Entry point
└── index.css               # Estilos Tailwind + componentes
```
