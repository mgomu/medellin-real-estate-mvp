# Guía de Ejecución y Deploy — Medellín Real Estate MVP

## Arquitectura

```
┌─────────────────────────────────────────────────┐
│                  Docker Compose                  │
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │ Frontend │  │   API    │  │  PostgreSQL   │  │
│  │ React +  │──│ FastAPI  │──│  + PostGIS    │  │
│  │  Nginx   │  │ + Uvicorn│  │  (port 5432)  │  │
│  │ (:3000)  │  │ (:8000)  │  │              │  │
│  └──────────┘  └──────────┘  └──────────────┘  │
│       │               │                          │
│       │          Proxy Nginx                     │
│       └──── /api/* ──┘                           │
└─────────────────────────────────────────────────┘
```

---

## 1. Ejecución Local con Docker (Recomendado)

### Requisitos
- Docker ≥ 24
- Docker Compose v2

### Arrancar todo

```bash
cd medellin-real-estate-mvp
docker compose up --build
```

Esto:
1. Descarga la imagen `postgis/postgis:16-3.4` y crea la BD con las migraciones
2. Construye la imagen Python 3.12 del backend
3. Construye la imagen Node 20 del frontend (compila React → estáticos, sirve con Nginx)

### Endpoints

| Servicio | URL | Descripción |
|----------|-----|-------------|
| **App** | http://localhost:3000 | Frontend React |
| **API** | http://localhost:8000 | API REST |
| **Swagger** | http://localhost:8000/docs | Documentación interactiva |
| **ReDoc** | http://localhost:8000/redoc | Docs alternativos |
| **Salud** | http://localhost:8000/health | Health check |

### Verificar

```bash
# Health check
curl http://localhost:8000/health

# Listar propiedades
curl http://localhost:8000/properties/

# Market summary
curl http://localhost:8000/analytics/market-summary
```

### Detener

```bash
docker compose down          # detener
docker compose down -v       # detener + borrar datos
```

---

## 2. Desarrollo Local (sin Docker)

Necesitas: Python 3.12+, Node 20+, PostgreSQL 16+ con PostGIS.

### 2.1 Base de datos

```bash
# Crear BD y extensiones
createdb realestate
psql -d realestate -c "CREATE EXTENSION IF NOT EXISTS postgis;"

# Aplicar migraciones
cd backend_app
psql -h localhost -U postgres -d realestate -f migrations/001_enable_extensions.sql
psql -h localhost -U postgres -d realestate -f migrations/002_create_tables.sql
psql -h localhost -U postgres -d realestate -f migrations/003_create_functions_and_triggers.sql
psql -h localhost -U postgres -d realestate -f migrations/004_create_views.sql
psql -h localhost -U postgres -d realestate -f migrations/005_seed_data.sql
```

### 2.2 Backend

```bash
cd backend_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Variables de entorno (ajustar si tu PG usa otra contraseña)
export REALESTATE_DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/realestate"

# Arrancar
PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

### 2.3 Frontend

```bash
cd frontend
npm install
npm run dev
```

El frontend en modo dev (Vite) corre en `http://localhost:5173` y proxea las llamadas API a `localhost:8000`.

---

## 3. Deploy en la Nube

### 3.1 Opción A: Railway (más fácil)

Railway detecta Docker Compose automáticamente.

```bash
# Instalar CLI
npm i -g @railway/cli

# Login
railway login

# Crear proyecto
railway init

# Variables de entorno en Railway Dashboard:
# REALESTATE_DATABASE_URL = postgresql+asyncpg://user:pass@host:5432/db
# REALESTATE_CORS_ORIGINS = ["https://tu-app.up.railway.app"]
```

Railway provee PostgreSQL como plugin. Conéctalo y la URL de conexión se inyecta automáticamente.

### 3.2 Opción B: Render

1. Crear un **PostgreSQL** en Render (cuesta $7/mes o free tier con limitations)
2. Crear un **Web Service** para el backend:
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Env: `REALESTATE_DATABASE_URL`
3. Crear un **Static Site** para el frontend:
   - Build: `npm install && npm run build`
   - Publish: `dist`
   - Env: `VITE_API_URL=https://tu-backend.onrender.com`

### 3.3 Opción C: Docker VPS (DigitalOcean, Linode, etc.)

```bash
# En tu VPS (Ubuntu 22+)
sudo apt update && sudo apt install -y docker.io docker-compose-plugin

# Clonar el repo
git clone https://github.com/mgomu/medellin-real-estate-mvp.git
cd medellin-real-estate-mvp

# Crear archivo .env
cat > .env << 'EOF'
REALESTATE_DATABASE_URL=postgresql+asyncpg://realestate:realestate@db:5432/realestate
REALESTATE_CORS_ORIGINS=["https://tudominio.com"]
EOF

# Arrancar
docker compose up -d --build

# Verificar
docker compose ps
docker compose logs -f api
```

### 3.4 Opción D: Fly.io

```bash
# Instalar flyctl
curl -L https://fly.io/install.sh | sh
fly auth login

# Iniciar proyecto (usa Dockerfile raíz o docker-compose)
fly launch

# Crear PG
fly postgres create --name realestate-db --initial-cluster-size 1
fly postgres connect -a realestate-db

# Asociar
fly secrets set REALESTATE_DATABASE_URL="postgresql://..." 
fly deploy
```

---

## 4. Endpoints de la API

### Propiedades
| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/properties/` | Listar (filtros: `neighborhood_id`, `property_type`, `status`, `bbox`, `radius_lat`, `radius_lng`, `radius_km`) |
| `POST` | `/properties/` | Crear propiedad con lat/lng |
| `GET` | `/properties/{id}` | Detalle |
| `PUT` | `/properties/{id}` | Actualizar |
| `DELETE` | `/properties/{id}` | Eliminar |
| `POST` | `/properties/{id}/prices` | Agregar observación de precio |

### Transacciones
| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/transactions/` | Listar |
| `POST` | `/transactions/` | Registrar transacción |

### Analytics
| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/analytics/market-summary` | Resumen del mercado |
| `GET` | `/analytics/avg-price-by-neighborhood` | Precio promedio por barrio |

### Usuarios
| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/users/` | Listar usuarios |
| `POST` | `/users/` | Crear usuario |

---

## 5. Variables de Entorno

| Variable | Default | Descripción |
|----------|---------|-------------|
| `REALESTATE_DATABASE_URL` | `postgresql+asyncpg://realestate:realestate@localhost:5432/realestate` | URL de conexión PG |
| `REALESTATE_DATABASE_echo` | `False` | Log SQL |
| `REALESTATE_CORS_ORIGINS` | `["*"]` | Orígenes permitidos |
| `VITE_API_URL` | `""` (vacío = mismo dominio) | URL del backend para el frontend |

---

## 6. Troubleshooting

| Problema | Solución |
|----------|----------|
| `pg_isready` falla en Docker | Esperar 30s, el contenedor DB tarda en iniciar PostGIS |
| `Connection refused` en backend | Verificar que `REALESTATE_DATABASE_URL` apunte al host `db` (Docker) o `localhost` (local) |
| Frontend no carga datos | Verificar CORS: `REALESTATE_CORS_ORIGINS` debe incluir la URL del frontend |
| `PostGIS extension not found` | Asegurar que la imagen PG sea `postgis/postgis`, no `postgres` vanilla |
| Migraciones no se ejecutan | En Docker, el volumen `./backend_app/migrations` se monta en `/docker-entrypoint-initdb.d` — solo se ejecuta la primera vez |
| Resetear todo | `docker compose down -v` y volver a `docker compose up --build` |
