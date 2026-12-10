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

## Aviso al Director (Telegram y/o correo)

Telegram: crea un bot con @BotFather, guarda su token en `BBX_TELEGRAM_TOKEN` y escribe /start al bot
desde tu Telegram (el chat se detecta solo; opcionalmente fíjalo con `BBX_TELEGRAM_CHAT`).
Prueba: `/api/admin?clave=…&accion=probaraviso`.

Correo (opcional):

Cuando la Ministra pulsa «Transmitir resolución» (o «Comunicar al Director» tras denegar),
`/api/transmitir` cierra el archivo y envía un correo mediante Resend. Variables en Vercel:

- `RESEND_API_KEY` — clave de API de resend.com (tipo Secreto).
- `BBX_AVISO_EMAIL` — correo que recibe el aviso. Con el remitente por defecto
  (`onboarding@resend.dev`) solo puede ser el correo con el que se creó la cuenta de Resend.
- `BBX_AVISO_DE` — opcional, remitente propio si se verifica un dominio en Resend.

Si el correo falla, la transmisión se registra igualmente: consulta `/api/admin?…&accion=lista`.
Reiniciar un enlace de prueba borra también el cierre.
