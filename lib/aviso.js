// Aviso por correo al Director cuando la Ministra transmite su resolución.
// Usa Resend (https://resend.com) por su API REST, sin dependencias.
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

async function avisar({ tipo, decision, denegada, at }) {
  const key = process.env.RESEND_API_KEY, to = process.env.BBX_AVISO_EMAIL;
  if (!key || !to) return { enviado: false, motivo: 'sin configurar' };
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
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
    body: JSON.stringify({ from: process.env.BBX_AVISO_DE || 'BLACKBOX <onboarding@resend.dev>', to: [to], subject: asunto, text })
  });
  return { enviado: r.ok, estado: r.status };
}
module.exports = { avisar };
