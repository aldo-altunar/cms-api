# Documentación de la API — DevBlog CMS

API REST del CMS DevBlog, construida con FastAPI, SQLAlchemy y PostgreSQL. Alimenta al frontend de Next.js ([cms-frontend](https://github.com/aldo-altunar/cms-frontend)): la página de inicio (Landing), el Dev-Blog, el generador de sitios estáticos (Páginas) y el panel de Estadísticas.

| Dato | Valor |
| --- | --- |
| Versión | 3.0.0 |
| URL base local | `http://localhost:8000` |
| Prefijo de los recursos | `/api` |
| Formato | JSON (UTF-8), salvo `GET /api/sites/{site_id}/index.html`, que devuelve HTML |
| Autenticación | Ninguna (proyecto académico para uso local; ver [Seguridad](#seguridad)) |
| Documentación interactiva | `http://localhost:8000/docs` (Swagger UI) y `http://localhost:8000/redoc` |
| Especificación OpenAPI | [`openapi.json`](./openapi.json) en esta carpeta, o `GET /openapi.json` con el servidor en marcha |

## Cómo levantar la API para probarla

**Requisitos:** Git, **Python 3.12.10** y **PostgreSQL 17.11**, que son las versiones con las que se probó. Los comandos son para PowerShell en Windows.

```powershell
git clone https://github.com/aldo-altunar/cms-api.git
cd cms-api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

En `.env`, ajusta `DATABASE_URL` con la contraseña de tu usuario de PostgreSQL (y el usuario, si no es `postgres`). Las demás variables pueden quedarse con su valor de ejemplo.

Prepara la base de datos. `psql` pide la contraseña; si no está en el PATH, usa su ruta completa:

```powershell
$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
& $psql -U postgres -c "CREATE DATABASE cms_db;"
& $psql -U postgres -d cms_db -f database\schema.sql
```

Si la base ya existía de una versión anterior, aplica además las migraciones de `database\migrations\` en orden (`& $psql -U postgres -d cms_db -f database\migrations\<archivo>.sql`). En una base nueva no hacen falta: `schema.sql` ya incluye sus cambios.

Arranca el servidor. Queda escuchando en el puerto **8000**:

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Comprueba que funciona: `http://localhost:8000/` debe responder `{"status":"ok","service":"DevBlog CMS API"}` y `http://localhost:8000/docs` debe abrir la documentación interactiva.

## Índice

1. [Cómo levantar la API para probarla](#cómo-levantar-la-api-para-probarla)
2. [Convenciones](#convenciones)
3. [Resumen de endpoints](#resumen-de-endpoints)
4. [Estado del servicio](#estado-del-servicio)
5. [Dev-Blog: publicaciones](#dev-blog-publicaciones)
6. [Páginas: sitios estáticos](#páginas-sitios-estáticos)
7. [Landing Page](#landing-page)
8. [Actividad y Estadísticas](#actividad-y-estadísticas)
9. [Recorrido de prueba de principio a fin](#recorrido-de-prueba-de-principio-a-fin)
10. [Modelo de datos](#modelo-de-datos)
11. [Seguridad](#seguridad)

## Convenciones

- **Cuerpos de petición**: JSON con `Content-Type: application/json`.
- **Campos opcionales**: si un campo con valor por defecto no se envía, la API usa ese valor.
- **`PUT` reemplaza el recurso completo**: los campos que no se envían vuelven a su valor por defecto. Para editar, envía el objeto completo.
- **Fechas**: ISO 8601 con zona horaria, por ejemplo `2026-12-03T11:20:23.737240-06:00`. La zona es la que tenga configurada el servidor PostgreSQL.
- **Filtros por texto**: distinguen mayúsculas y minúsculas (`Published` no equivale a `published`).
- **Orden de los listados**: publicaciones e historial de actividad, del más reciente al más antiguo; sitios, del más antiguo al más reciente.

### Códigos de respuesta

| Código | Significado |
| --- | --- |
| `200 OK` | Lectura, edición o eliminación correcta. |
| `201 Created` | Recurso creado (`POST /api/posts`, `POST /api/sites`, `POST /api/activity`). |
| `404 Not Found` | El identificador no existe. |
| `422 Unprocessable Entity` | El cuerpo no cumple el contrato (falta un campo, tipo incorrecto, valor fuera de rango) o rompe una regla de negocio (por ejemplo, una plantilla desconocida). |
| `500 Internal Server Error` | Error inesperado, normalmente la base de datos no está disponible. |

### Formato de error

Los errores de negocio devuelven un objeto con `detail` como texto:

```json
{ "detail": "Publicacion no encontrada" }
```

Los errores de validación de FastAPI devuelven `detail` como lista, indicando el campo:

```json
{
  "detail": [
    {
      "type": "literal_error",
      "loc": ["body", "status"],
      "msg": "Input should be 'draft' or 'published'",
      "input": "archived"
    }
  ]
}
```

## Resumen de endpoints

19 endpoints, agrupados por módulo:

| Método | Ruta | Descripción | Éxito |
| --- | --- | --- | --- |
| `GET` | `/` | Estado del servicio | 200 |
| `GET` | `/api/posts` | Lista publicaciones (filtro opcional por estado) | 200 |
| `GET` | `/api/posts/{post_id}` | Obtiene una publicación | 200 |
| `POST` | `/api/posts` | Crea una publicación (borrador o publicada) | 201 |
| `PUT` | `/api/posts/{post_id}` | Reemplaza una publicación | 200 |
| `DELETE` | `/api/posts/{post_id}` | Elimina una publicación | 200 |
| `GET` | `/api/sites/templates` | Catálogo de plantillas de sitio | 200 |
| `GET` | `/api/sites` | Lista los sitios guardados | 200 |
| `POST` | `/api/sites/preview` | Renderiza una vista previa sin guardar | 200 |
| `POST` | `/api/sites` | Crea un sitio | 201 |
| `PUT` | `/api/sites/{site_id}` | Reemplaza un sitio | 200 |
| `DELETE` | `/api/sites/{site_id}` | Elimina un sitio | 200 |
| `POST` | `/api/sites/{site_id}/generate-html` | Genera y guarda el HTML del sitio | 200 |
| `GET` | `/api/sites/{site_id}/static-bundle` | Devuelve el paquete estático del sitio | 200 |
| `GET` | `/api/sites/{site_id}/index.html` | Sirve el sitio como página HTML | 200 |
| `GET` | `/api/landing` | Lee la configuración de la Landing | 200 |
| `PUT` | `/api/landing` | Guarda la configuración de la Landing | 200 |
| `POST` | `/api/activity` | Registra un evento de actividad | 201 |
| `GET` | `/api/metrics` | Devuelve las estadísticas del CMS | 200 |

## Estado del servicio

### `GET /`

Comprueba que la API está en marcha. No consulta la base de datos.

```bash
curl http://localhost:8000/
```

```json
{ "status": "ok", "service": "DevBlog CMS API" }
```

## Dev-Blog: publicaciones

Una publicación tiene dos estados:

- **`draft` (borrador)**: solo se ve en el CMS (`/admin`).
- **`published` (publicada)**: aparece en el blog público (`/blog`), que consulta `GET /api/posts?status=published`.

Al crear o editar, el estado lo decide el botón del editor: `Guardar borrador` envía `draft` y `Publicar` envía `published`. Si no se envía `status`, la API usa `published`.

### Objeto `Post`

| Campo | Tipo | Obligatorio | Por defecto | Descripción |
| --- | --- | --- | --- | --- |
| `id` | entero | solo respuesta | — | Identificador asignado por la base de datos. |
| `title` | texto | sí | — | Título (máx. 255 caracteres en la base de datos). |
| `status` | `"draft"` \| `"published"` | no | `"published"` | Estado de la publicación. Cualquier otro valor devuelve 422. |
| `category` | texto | no | `"Ingenieria & UX"` | Categoría (máx. 120). |
| `tags` | lista de textos | no | `[]` | Etiquetas, sin `#`. |
| `author` | texto | no | `"Aldo Cruz Altunar"` | Autor (máx. 120). |
| `excerpt` | texto | sí | — | Resumen que se muestra en la tarjeta. |
| `content` | texto | sí | — | Contenido con marcadores de texto (encabezados, notas, código, `[imagen]:`, `[video]:`). |
| `blocks` | lista de objetos | no | `[]` | Contenido ya estructurado en bloques, generado por el editor a partir de `content`. |
| `created_at` | fecha | solo respuesta | — | Fecha de creación. |

Tipos de bloque que genera el editor a partir de `content`:

| Línea en `content` | Bloque |
| --- | --- |
| `## Título` | `{ "type": "h2", "text": "Título" }` |
| `### Subtítulo` | `{ "type": "h3", "text": "Subtítulo" }` |
| `> Nota` | `{ "type": "callout", "text": "Nota" }` |
| Bloque entre ```` ``` ```` | `{ "type": "code", "code": "…" }` |
| `[imagen]: https://…` | `{ "type": "image", "url": "https://…" }` |
| `[video]: https://…` | `{ "type": "video", "url": "https://…" }` |
| Cualquier otra línea con texto | `{ "type": "paragraph", "text": "…" }` |

### `GET /api/posts`

Lista las publicaciones, de la más reciente a la más antigua.

| Parámetro de consulta | Tipo | Descripción |
| --- | --- | --- |
| `status` | `draft` \| `published` | Opcional. Filtra por estado. Sin parámetro, o vacío, devuelve todas. Cualquier otro valor, **incluido `all`**, devuelve `[]` (no un error). |

> **Diferencia con `GET /api/sites`:** aquí `all` no es un valor especial. Para obtener todas las publicaciones, omite `status`.

```bash
curl "http://localhost:8000/api/posts?status=published"
```

```json
[
  {
    "id": 12,
    "title": "Cómo organicé el CMS en módulos",
    "status": "published",
    "category": "Ingenieria & UX",
    "tags": ["fastapi", "arquitectura"],
    "author": "Aldo Cruz Altunar",
    "excerpt": "Resumen del proceso de modularización.",
    "content": "## Contexto\nEl proyecto creció…",
    "blocks": [
      { "type": "h2", "text": "Contexto" },
      { "type": "paragraph", "text": "El proyecto creció…" }
    ],
    "created_at": "2026-12-01T22:14:05.120931-06:00"
  }
]
```

### `GET /api/posts/{post_id}`

Devuelve una publicación por su `id`, en cualquier estado.

- **200**: objeto `Post`.
- **404**: `{ "detail": "Publicacion no encontrada" }`.

### `POST /api/posts`

Crea una publicación. Para guardar un borrador, envía `"status": "draft"`.

```bash
curl -X POST http://localhost:8000/api/posts \
  -H "Content-Type: application/json" \
  -d '{
        "title": "Borrador de prueba",
        "status": "draft",
        "tags": ["notas"],
        "excerpt": "Resumen corto.",
        "content": "Primer párrafo del artículo."
      }'
```

- **201**: el objeto `Post` creado, con `id` y `created_at`.
- **422**: falta `title`, `excerpt` o `content`, o `status` no es `draft`/`published`.

### `PUT /api/posts/{post_id}`

Reemplaza el contenido de una publicación (mismo cuerpo que `POST`). Sirve también para cambiar el estado: enviar `"status": "published"` publica un borrador y `"status": "draft"` lo retira de `/blog`. `id` y `created_at` no cambian.

- **200**: el objeto `Post` actualizado.
- **404**: la publicación no existe.
- **422**: cuerpo inválido.

### `DELETE /api/posts/{post_id}`

Elimina una publicación.

- **200**: `{ "message": "Publicacion #12 eliminada correctamente" }`.
- **404**: la publicación no existe.

## Páginas: sitios estáticos

El CMS genera sitios HTML independientes a partir de plantillas cerradas: la estructura la define la plantilla, no se acepta HTML libre como diseño. La vista previa y el HTML exportado usan el mismo renderizador del servidor.

### Plantillas disponibles

| `key` | Nombre | `layout` |
| --- | --- | --- |
| `product-landing` | Landing de producto | `landing` |
| `editorial-microsite` | Micrositio editorial | `editorial` |
| `portfolio-projects` | Portafolio de proyectos | `portfolio` |

Los registros antiguos con `blog_key` vacío o igual a `static-site` se tratan como `product-landing`. Cualquier otra clave desconocida devuelve **422** con `Plantilla estatica desconocida: <clave>`.

### Objeto `Site`

| Campo | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `id` | entero | — | Solo en respuestas. |
| `name` | texto | **obligatorio** | Nombre interno del sitio. |
| `blog_key` | texto | `"product-landing"` | Clave de la plantilla (ver tabla anterior). |
| `style_label` | texto | `"Landing Moderna"` | Etiqueta de estilo visible en el CMS. |
| `description` | texto | `""` | Descripción interna. |
| `status` | texto | `"active"` | Estado del sitio. El listado puede filtrarse por este valor. |
| `hero_title` | texto | `"Proyecto Estatico"` | Título de portada. |
| `hero_subtitle` | texto | `"Sitio estatico independiente creado desde el CMS."` | Subtítulo de portada. |
| `cta_label` | texto | `"Explorar mas"` | Texto del botón principal. |
| `cta_url` | texto | `"#secciones"` | Enlace del botón principal. Ver [reglas al generar el HTML](#reglas-al-generar-el-html). |
| `theme_mode` | texto | `"dark"` | `light` (sin distinguir mayúsculas) usa el tema claro; cualquier otro valor, el oscuro. |
| `accent_color` | texto | `"#a3e635"` | Color de acento. Si no es un hexadecimal válido, se usa el de la plantilla (no da error). |
| `theme_settings` | objeto | ver abajo | Ajustes visuales finos. |
| `media_url` | texto | `""` | URL de imagen o video de portada. |
| `media_type` | texto | `"none"` | `none` = sin multimedia; `video` = video; cualquier otro valor (p. ej. `image`) = imagen. |
| `sections` | lista de `SiteSectionItem` | `[]` | Tarjetas o secciones de la página. |
| `custom_html` | texto | `""` | Campo heredado; no sustituye la estructura de la plantilla. |
| `generated_html` | texto | `""` | Solo en respuestas: último HTML generado. |
| `updated_at` | fecha | — | Solo en respuestas. |

**`SiteSectionItem`**

| Campo | Tipo | Por defecto |
| --- | --- | --- |
| `tag` | texto | `"Modulo"` |
| `title` | texto | `"Seccion personalizada"` |
| `body` | texto | `"Contenido editable desde el CMS para este sitio estatico."` |

**`theme_settings`**: se valida al crear, editar y previsualizar.

| Campo | Tipo | Por defecto | Regla |
| --- | --- | --- | --- |
| `background_color` | texto | `"#090d16"` | Hexadecimal `#rgb` o `#rrggbb` |
| `text_color` | texto | `"#f8fafc"` | Hexadecimal `#rgb` o `#rrggbb` |
| `gradient_enabled` | booleano | `false` | Solo se dibuja con tema oscuro |
| `gradient_angle` | entero | `135` | 0 a 360 |
| `gradient_intensity` | entero | `35` | 0 a 100 |
| `card_radius` | entero | `14` | 0 a 32 |
| `button_radius` | entero | `10` | 0 a 32 |
| `density` | texto | `"comfortable"` | `compact`, `comfortable` o `spacious` |

### Reglas al generar el HTML

El renderizador del servidor aplica estas reglas a la vista previa, a la página generada y al paquete exportado. Ninguna devuelve error: el valor se corrige al generar. (Los valores de `theme_settings`, en cambio, se validan antes y devuelven 422 si no cumplen sus reglas.)

| Caso | Resultado |
| --- | --- |
| `blog_key` vacío o `static-site` | Se usa `product-landing`. |
| `media_url` vacío o `media_type` = `none` | No se muestra multimedia. |
| `media_type` = `video` con un enlace de YouTube (`youtube.com/watch?v=` o `youtu.be/`) | Se incrusta el reproductor de YouTube. |
| `cta_url` con un esquema distinto de `http`, `https`, `mailto` o `tel`, o que empieza por `//` | Se sustituye por `#secciones`. |
| `accent_color` no hexadecimal | Se usa el color de acento de la plantilla. |
| Textos del sitio (títulos, secciones…) | Se escapan como texto: no pueden inyectar HTML. |

### `GET /api/sites/templates`

Devuelve el catálogo de plantillas. Cada elemento trae `key`, `name`, `description`, `layout` y `defaults`, que son los valores iniciales de un sitio con esa plantilla, con la misma forma que el objeto `Site`.

```bash
curl http://localhost:8000/api/sites/templates
```

### `GET /api/sites`

Lista los sitios guardados.

| Parámetro de consulta | Tipo | Descripción |
| --- | --- | --- |
| `status` | texto | Opcional. Filtra por el campo `status` del sitio. Sin parámetro, vacío o con el valor especial **`all`** devuelve **todos** los sitios. Cualquier otro valor filtra por igualdad exacta; si ningún sitio lo tiene, devuelve `[]`. |

Los dos filtros de estado se comportan distinto:

| Consulta | `GET /api/posts` | `GET /api/sites` |
| --- | --- | --- |
| Sin `status` o `status=` | todos | todos |
| `status=all` | `[]` | **todos** |
| Valor existente (`draft`, `active`…) | filtra | filtra |
| Valor desconocido o con otras mayúsculas | `[]` | `[]` |

### `POST /api/sites/preview`

Renderiza el HTML de un sitio **sin guardarlo** y sin registrar actividad. Recibe el mismo cuerpo que `POST /api/sites`.

```bash
curl -X POST http://localhost:8000/api/sites/preview \
  -H "Content-Type: application/json" \
  -d '{ "name": "Demo", "blog_key": "portfolio-projects", "theme_mode": "light" }'
```

```json
{ "html": "<!DOCTYPE html><html lang=\"es\">…</html>" }
```

- **422**: plantilla desconocida o `theme_settings` fuera de rango.

### `POST /api/sites`

Crea un sitio y genera su HTML.

```bash
curl -X POST http://localhost:8000/api/sites \
  -H "Content-Type: application/json" \
  -d '{
        "name": "Lanzamiento app",
        "blog_key": "product-landing",
        "hero_title": "Nueva app de hábitos",
        "accent_color": "#a3e635",
        "theme_settings": { "gradient_enabled": true, "density": "spacious" },
        "sections": [
          { "tag": "Beneficio", "title": "Rápida", "body": "Carga en menos de un segundo." }
        ]
      }'
```

- **201**: el objeto `Site` creado, con `generated_html`.
- **422**: falta `name`, plantilla desconocida o ajuste visual inválido.

### `PUT /api/sites/{site_id}`

Reemplaza un sitio (mismo cuerpo que `POST`) y regenera su HTML.

- **200**: el objeto `Site` actualizado.
- **404**: `{ "detail": "Plantilla/sitio no encontrado" }`.
- **422**: cuerpo inválido.

### `DELETE /api/sites/{site_id}`

- **200**: `{ "message": "Plantilla #3 eliminada" }`.
- **404**: el sitio no existe.

### `POST /api/sites/{site_id}/generate-html`

Vuelve a generar el HTML del sitio guardado, lo almacena en `generated_html` y registra el evento `generate_static_site`. No lleva cuerpo.

- **200**: el objeto `Site` con el HTML actualizado.
- **404**: el sitio no existe.

### `GET /api/sites/{site_id}/static-bundle`

Devuelve el paquete estático del sitio para exportarlo y registra el evento `build_static_bundle`.

```json
{
  "site_id": 3,
  "site_name": "Lanzamiento app",
  "template_key": "product-landing",
  "index_html": "<!DOCTYPE html>…",
  "pages_count": 1,
  "post_pages": []
}
```

- **404**: el sitio no existe.

### `GET /api/sites/{site_id}/index.html`

Sirve el sitio como página web (`Content-Type: text/html`), lista para abrir en el navegador o descargar. Registra una visita (`navigation_view`) en `/sites/{site_id}/index.html`.

- **404**: el sitio no existe (respuesta JSON con `detail`).

## Landing Page

La configuración de la página de inicio se guarda como un único objeto JSON en la tabla `cms_settings`.

### `GET /api/landing`

Devuelve la configuración guardada. Si todavía no se ha guardado ninguna, devuelve la configuración por defecto.

La cabecera de respuesta **`X-CMS-Config-Default`** indica el origen:

- `true`: son los valores por defecto (nada guardado aún).
- `false`: es la configuración guardada en la base de datos.

La cabecera está expuesta por CORS para que el navegador pueda leerla.

Claves de la configuración por defecto:

| Bloque | Claves |
| --- | --- |
| Portada | `heroBadge`, `heroTitle`, `heroSubtitle`, `ctaText`, `ctaHref`, `secondaryCtaText`, `secondaryCtaHref` |
| Sobre mí | `aboutEyebrow`, `aboutHeading`, `aboutItems` (lista) |
| Conocimientos y herramientas | `stackEyebrow`, `stackHeading`, `stackItems` (lista) |
| Publicaciones | `blogEyebrow`, `blogCardTitle`, `blogCardBody`, `blogCardCta` |
| Contacto | `contactEyebrow`, `contactHeading`, `contactBody`, `contactCtaText`, `contactHref` |

### `PUT /api/landing`

Guarda la configuración completa. El objeto va dentro de la propiedad `config`.

```bash
curl -X PUT http://localhost:8000/api/landing \
  -H "Content-Type: application/json" \
  -d '{ "config": { "heroTitle": "Hola, soy Aldo", "heroSubtitle": "Desarrollo web full-stack" } }'
```

- **200**: devuelve el objeto `config` guardado.
- **422**: falta `config` o no es un objeto.

> La API guarda el objeto tal como llega. El CMS envía siempre todas las claves; si un cliente envía solo algunas, las demás dejan de existir en la configuración guardada.

## Actividad y Estadísticas

### `POST /api/activity`

Registra un evento. El frontend lo usa para contar visitas y acciones del CMS.

| Campo | Tipo | Por defecto | Descripción |
| --- | --- | --- | --- |
| `site_id` | entero o `null` | `null` | Sitio relacionado, si aplica. |
| `event_name` | texto | `"navigation_view"` | Nombre del evento. |
| `target` | texto | `"/"` | Ruta o recurso afectado. En las estadísticas, un `target` vacío o solo con espacios cuenta como `/`. |
| `meta` | objeto | `{}` | Datos adicionales libres. |

Eventos que envía el sistema actualmente: `navigation_view` (visitas a `/`, `/blog`, `/admin` y secciones del CMS), `create_post`, `update_post`, `update_landing`, `generate_static_site`, `build_static_bundle`.

Se consideran **visitas de navegación** los eventos `navigation_view`, `navigate`, `page_view` y `open_post`.

```bash
curl -X POST http://localhost:8000/api/activity \
  -H "Content-Type: application/json" \
  -d '{ "event_name": "navigation_view", "target": "/blog" }'
```

- **201**: el evento registrado, con `id` y `created_at`.

### `GET /api/metrics`

Devuelve los indicadores del panel de Estadísticas, calculados en cada petición. Si la base de datos falla, responde con error y no con ceros.

```json
{
  "total_posts": 6,
  "published_posts": 4,
  "draft_posts": 2,
  "total_sites": 3,
  "total_activities": 152,
  "navigation_views": 131,
  "top_pages": [
    { "route": "/blog", "visits": 58 },
    { "route": "/", "visits": 41 }
  ],
  "event_counts": [
    { "event_name": "navigation_view", "count": 131 },
    { "event_name": "update_post", "count": 9 }
  ],
  "recent_activity": [
    {
      "id": 152,
      "site_id": null,
      "event_name": "navigation_view",
      "target": "/admin",
      "created_at": "2026-12-03T11:20:23.737240-06:00"
    }
  ]
}
```

| Campo | Descripción |
| --- | --- |
| `total_posts` | Publicaciones en cualquier estado. |
| `published_posts` / `draft_posts` | Publicaciones por estado. |
| `total_sites` | Sitios estáticos guardados. |
| `total_activities` | Eventos registrados. |
| `navigation_views` | Eventos que cuentan como visita. |
| `top_pages` | Hasta 8 rutas más visitadas, de mayor a menor. |
| `event_counts` | Hasta 8 tipos de evento más frecuentes. |
| `recent_activity` | Últimos 25 eventos, del más reciente al más antiguo. |

## Recorrido de prueba de principio a fin

Esta secuencia comprueba que los endpoints del Dev-Blog encajan entre sí: un borrador queda solo en el panel y, al publicarlo, pasa al blog público. Se ejecutó completa contra la API en marcha con los resultados indicados.

Los comandos son para **Git Bash** (incluido con Git), macOS o Linux. En PowerShell, `curl` es un alias de otro comando.

**1. Crear un artículo como borrador.**

```bash
curl -X POST http://localhost:8000/api/posts \
  -H "Content-Type: application/json" \
  -d '{"title": "Prueba de recorrido", "status": "draft", "excerpt": "Resumen de prueba.", "content": "Texto de prueba."}'
```

Responde **201** con el artículo, `"status": "draft"` y su `"id"`. Guarda ese número para los pasos siguientes:

```bash
ID=1   # sustituye 1 por el "id" que devolvió este paso
```

**2. Comprobar que NO aparece en el blog público.**

```bash
curl "http://localhost:8000/api/posts?status=published"
```

Responde **200**; el artículo no está en la lista (en una base nueva, `[]`).

**3. Comprobar que SÍ aparece en el panel.**

```bash
curl http://localhost:8000/api/posts
```

Responde **200** con una lista que incluye el artículo con `"status": "draft"`.

**4. Publicarlo.**

```bash
curl -X PUT http://localhost:8000/api/posts/$ID \
  -H "Content-Type: application/json" \
  -d '{"title": "Prueba de recorrido", "status": "published", "excerpt": "Resumen de prueba.", "content": "Texto de prueba."}'
```

Responde **200** con el mismo `id` y `"status": "published"`.

**5. Comprobar que ahora sí sale en publicados.**

```bash
curl "http://localhost:8000/api/posts?status=published"
```

Responde **200** con una lista que incluye el artículo.

**6. Consultarlo por su identificador.**

```bash
curl http://localhost:8000/api/posts/$ID
```

Responde **200** con el artículo publicado.

**7. Eliminarlo y comprobar que ya no existe.**

```bash
curl -X DELETE http://localhost:8000/api/posts/$ID
curl -i http://localhost:8000/api/posts/$ID
```

El primero responde **200** con `{"message":"Publicacion #<id> eliminada correctamente"}`. El segundo responde **404** con `{"detail":"Publicacion no encontrada"}`.

## Modelo de datos

Definido en [`database/schema.sql`](../database/schema.sql). Al arrancar, la API crea las tablas que no existan, pero no modifica tablas ya creadas. Para eso están las migraciones aditivas de [`database/migrations/`](../database/migrations/).

| Tabla | Contenido | Endpoints |
| --- | --- | --- |
| `posts` | Publicaciones del Dev-Blog (`status`: `draft`/`published`) | `/api/posts` |
| `site_templates` | Sitios estáticos y su configuración visual (`theme_settings` en JSON) | `/api/sites` |
| `cms_settings` | Configuración clave-valor en JSON; la Landing se guarda aquí | `/api/landing` |
| `activity_logs` | Eventos de actividad y navegación | `/api/activity`, `/api/metrics` |

## Seguridad

- La API **no tiene autenticación**: está pensada para uso local y académico. No la expongas a Internet sin añadir autenticación y autorización, HTTPS y CORS restringido.
- CORS se configura con `CORS_ORIGINS`. En desarrollo puede ser `*`; en cualquier despliegue deben indicarse los orígenes exactos.
- Las credenciales de la base de datos viven solo en el archivo `.env` local, que no forma parte del repositorio.
