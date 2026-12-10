# BLACKBOX

- `public/index.html` → la página publicada. **No** contiene los informes de los expedientes.
- `api/` → funciones de Vercel:
  - `estado`: consulta, sin efectos.
  - `autorizar`: registro único con `SET NX`.
  - `admin`: panel privado.
- `lib/informes.json` → contenido de los informes. Solo se entrega el autorizado.
- `fuente/` → fuente editable (`src.html`, con `CONFIG` e `INFORMES`) y scripts de construcción. No se publica.

## Variables de entorno (Vercel › Settings › Environment Variables)
- `KV_REST_API_URL`, `KV_REST_API_TOKEN` → las crea la integración de Upstash Redis.
- `BBX_TOKENS` → `codigo:definitivo,codigo:prueba,...`
- `BBX_ADMIN` → clave privada del panel.

Enlace de cada invitación: `https://<dominio>/?c=<codigo>`
Panel: `https://<dominio>/api/admin?clave=<BBX_ADMIN>&accion=lista`
