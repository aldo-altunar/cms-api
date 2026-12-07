# DevBlog CMS — API

API REST del CMS DevBlog: un gestor de contenido con Landing Page editable, Dev-Blog con borradores y publicaciones, generador de sitios estáticos y estadísticas de uso.

Construida con **FastAPI**, **SQLAlchemy** y **PostgreSQL**, con arquitectura hexagonal por módulo.

- **Frontend (Next.js) que consume esta API:** https://github.com/aldo-altunar/cms-frontend
- **Documentación de la API:** [docs/API.md](docs/API.md) · especificación [OpenAPI](docs/openapi.json) · Swagger UI en `http://localhost:8000/docs` con el servidor en marcha

## Módulos

| Módulo | Prefijo | Qué hace |
| --- | --- | --- |
| Dev-Blog (`posts`) | `/api/posts` | CRUD de artículos con estados `draft` (borrador) y `published` (publicado). |
| Páginas (`sites`) | `/api/sites` | Catálogo de plantillas, CRUD de sitios, vista previa y generación de HTML estático. |
| Landing Page (`landing`) | `/api/landing` | Lectura y guardado de la configuración de la página de inicio. |
| Estadísticas (`activity`) | `/api/activity`, `/api/metrics` | Registro de eventos y métricas del CMS. |

En total hay 19 endpoints. La lista completa, con ejemplos, está en [docs/API.md](docs/API.md).

## Requisitos

- Python 3.12 (versión con la que se probó)
- PostgreSQL en ejecución, con un usuario que pueda crear bases de datos
- Git

## Puesta en marcha

Los comandos están escritos para **PowerShell en Windows**. Donde cambian en macOS/Linux se indica aparte.

### 1. Clonar el repositorio

```powershell
git clone https://github.com/aldo-altunar/cms-api.git
cd cms-api
```

### 2. Crear el entorno virtual e instalar dependencias

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

En macOS/Linux, activa el entorno con `source .venv/bin/activate`.

> Si PowerShell no permite ejecutar `Activate.ps1`, puedes saltarte la activación y usar `.\.venv\Scripts\python.exe` en lugar de `python` en todos los comandos siguientes.

### 3. Crear la base de datos

Crea una base vacía llamada `cms_db`, por ejemplo desde `psql` o pgAdmin:

```sql
CREATE DATABASE cms_db;
```

Después aplica el esquema (opcional: la API crea las tablas al arrancar si no existen):

```powershell
psql -U postgres -d cms_db -f database/schema.sql
```

Si `psql` no está en el PATH, abre `database/schema.sql` en pgAdmin y ejecútalo sobre `cms_db`.

**Base de datos que ya existía de una versión anterior:** aplica las migraciones de `database/migrations/` en orden, antes de arrancar. Son aditivas e idempotentes:

```powershell
psql -U postgres -d cms_db -f database/migrations/20261128_static_site_visual_settings.sql
```

### 4. Configurar las variables de entorno

```powershell
Copy-Item .env.example .env
```

En macOS/Linux: `cp .env.example .env`.

Edita `.env` y pon en `DATABASE_URL` tu usuario y contraseña reales de PostgreSQL. El archivo `.env` está en `.gitignore` y nunca debe subirse al repositorio.

| Variable | Obligatoria | Descripción |
| --- | --- | --- |
| `DATABASE_URL` | sí* | URL completa: `postgresql://usuario:contraseña@localhost:5432/cms_db` |
| `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME` | sí* | Alternativa por partes. Solo se usan si `DATABASE_URL` no está definida. |
| `CORS_ORIGINS` | no | Orígenes del frontend separados por coma. Por defecto `*` (solo desarrollo local). |
| `PUBLIC_API_URL` | no | URL de la API que se escribe en el HTML de los sitios generados. Por defecto `http://localhost:8000/api`. |

\* Basta con una de las dos formas.

### 5. Arrancar la API

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Comprobar que funciona

- `http://localhost:8000/` responde `{"status": "ok", "service": "DevBlog CMS API"}`.
- `http://localhost:8000/api/posts` responde `[]` en una base nueva.
- `http://localhost:8000/docs` muestra la documentación interactiva.

Con la API en marcha, arranca el [frontend](https://github.com/aldo-altunar/cms-frontend) para usar el CMS en `http://localhost:3000/admin`.

## Pruebas

Las pruebas usan `unittest` (biblioteca estándar) con repositorios en memoria. No necesitan base de datos:

```powershell
python -m unittest discover -s tests -t .
```

Incluyen pruebas de arquitectura (`tests/unit/test_architecture.py`), que verifican que `domain/` y `application/` no dependan de FastAPI, SQLAlchemy ni de la infraestructura.

## Estructura

```
app/
├── main.py            # Raíz de composición: CORS, manejadores de error y routers
├── config.py          # Lectura de variables de entorno
├── shared/            # Errores de dominio y conexión SQLAlchemy
├── posts/             # Dev-Blog
├── sites/             # Sitios estáticos (catálogo de plantillas y renderizador HTML)
├── landing/           # Landing Page
└── activity/          # Actividad y métricas
database/
├── schema.sql         # Esquema completo para instalaciones nuevas
└── migrations/        # Migraciones aditivas para bases existentes
docs/
├── API.md             # Documentación de la API
└── openapi.json       # Especificación OpenAPI generada por FastAPI
tests/                 # Pruebas unitarias y de arquitectura
```

Cada módulo de `app/` sigue la arquitectura hexagonal:

- `domain/`: entidades puras, reglas y puertos (`typing.Protocol`), sin frameworks.
- `application/`: casos de uso, una clase por caso con un método `execute`.
- `infrastructure/`: modelos ORM, repositorios SQLAlchemy y el renderizador HTML.
- `api/`: esquemas Pydantic, dependencias y router de FastAPI.

Las dependencias van en un solo sentido: `api` → `application` → `domain` ← `infrastructure`.

## Seguridad

Las escrituras, los borradores, el listado de sitios y las estadísticas exigen un token de administración (`ADMIN_TOKEN`, enviado como `Authorization: Bearer <token>`); el detalle está en [docs/API.md](docs/API.md#autenticación). Con `APP_ENV=production` el servidor no arranca sin `ADMIN_TOKEN` ni con `CORS_ORIGINS` vacío o `*`.

## Autor

Aldo Cruz Altunar — Aplicaciones Web, 2026.
