// Aviso al Director cuando la Ministra transmite su resolución.
// Telegram: BBX_TELEGRAM_TOKEN (bot creado con @BotFather). El chat se detecta solo
// (último chat privado que escribió al bot) o se fija con BBX_TELEGRAM_CHAT.
// Correo (opcional): Resend (https://resend.com) por su API REST, sin dependencias.
// Variables: RESEND_API_KEY (obligatoria para enviar) y BBX_AVISO_EMAIL (destinatario).
// Remitente por defecto: onboarding@resend.dev, que solo puede escribir al correo
// con el que se creó la cuenta de Resend. Para otro remitente: BBX_AVISO_DE.
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
const OPS = { A: 'ALFA-01 · Operación ÍTACA (cita)', B: 'BRAVO-02 · Operación NÉMESIS (plan entre amigos)' };
const CORTO = { A: 'ÍTACA', B: 'NÉMESIS' };

function fechaLarga(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || ''); if (!m) return iso || '';
  const d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
  return `${DIAS[d.getUTCDay()]} ${+m[3]} de ${MESES[+m[2] - 1]} de ${m[1]}`;
}
function fechas(d) {
  if (d.none && d.altDate) return 'fecha alternativa propuesta: ' + fechaLarga(d.altDate);
  const l = (d.dates || []).map(x => fechaLarga(`2026-12-${String(x).padStart(2, '0')}`));
  return l.length ? l.join(' o ') : 'sin fecha indicada';
}
const hora = iso => new Date(iso).toLocaleString('es-ES', { timeZone: 'Europe/Madrid', dateStyle: 'long', timeStyle: 'short' });

function componer({ tipo, decision, denegada, at }) {
  const prueba = tipo !== 'definitivo' ? '[PRUEBA] ' : '';
  let asunto, lineas;
  if (denegada) {
    asunto = `${prueba}BLACKBOX · Operación archivada`;
    lineas = ['La Ministra ha denegado la autorización.', 'Ningún expediente ha sido abierto.'];
  } else {
    asunto = `${prueba}BLACKBOX · ${CORTO[decision.k]} autorizada`;
    lineas = [`Expediente autorizado: ${OPS[decision.k]}.`, `Disponibilidad ministerial: ${fechas(decision)}.`];
  }
  lineas.push('', `Transmitido el ${hora(at)}.`, prueba ? 'Enlace de prueba.' : 'Enlace definitivo.');
  const text = 'BLACKBOX // COMUNICACIÓN OFICIAL\n\n' + lineas.join('\n') + '\n\nProceda, Director.';
  return { asunto, text };
}

// El chat detectado se guarda en Redis: Telegram solo conserva los mensajes 24 h.
async function telegramChat(tk) {
  if (process.env.BBX_TELEGRAM_CHAT) return process.env.BBX_TELEGRAM_CHAT;
  const { cmd } = require('./store');
  try { const g = await cmd(['GET', 'bbx:telegram:chat']); if (g) return g; } catch (e) {}
  const r = await fetch(`https://api.telegram.org/bot${tk}/getUpdates`);
  const j = await r.json();
  const chats = (j.result || []).map(u => (u.message || u.edited_message || {}).chat).filter(c => c && c.type === 'private');
  const id = chats.length ? String(chats[chats.length - 1].id) : null;
  if (id) { try { await cmd(['SET', 'bbx:telegram:chat', id]); } catch (e) {} }
  return id;
}
async function porTelegram(asunto, text) {
  const tk = process.env.BBX_TELEGRAM_TOKEN;
  if (!tk) return { canal: 'telegram', enviado: false, motivo: 'sin configurar' };
  const chat = await telegramChat(tk);
  if (!chat) {
    let diag = {};
    try {
      const me = await (await fetch(`https://api.telegram.org/bot${tk}/getMe`)).json();
      const up = await (await fetch(`https://api.telegram.org/bot${tk}/getUpdates`)).json();
      const wh = await (await fetch(`https://api.telegram.org/bot${tk}/getWebhookInfo`)).json();
      diag = { bot: me.result && me.result.username, tokenValido: !!me.ok, mensajesRecibidos: (up.result || []).length, webhook: !!(wh.result && wh.result.url) };
    } catch (e) { diag = { error: String(e) }; }
    return { canal: 'telegram', enviado: false, motivo: 'escribe /start al bot', diag };
  }
  const r = await fetch(`https://api.telegram.org/bot${tk}/sendMessage`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text: '🗂 ' + asunto + '\n\n' + text })
  });
  return { canal: 'telegram', enviado: r.ok, estado: r.status };
}
async function porCorreo(asunto, text) {
  const key = process.env.RESEND_API_KEY, to = process.env.BBX_AVISO_EMAIL;
  if (!key || !to) return { canal: 'correo', enviado: false, motivo: 'sin configurar' };
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
    body: JSON.stringify({ from: process.env.BBX_AVISO_DE || 'BLACKBOX <onboarding@resend.dev>', to: [to], subject: asunto, text })
  });
  return { canal: 'correo', enviado: r.ok, estado: r.status };
}
async function avisar(datos) {
  const { asunto, text } = componer(datos);
  const res = await Promise.all([porTelegram(asunto, text), porCorreo(asunto, text)].map(p => p.catch(e => ({ enviado: false, error: String(e) }))));
  return { enviado: res.some(r => r.enviado), detalle: res };
}
module.exports = { avisar };
