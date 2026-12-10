// Panel privado del Director (variable BBX_ADMIN = clave privada).
//   /api/admin?clave=XXX&accion=lista                      → enlaces y su estado
//   /api/admin?clave=XXX&accion=probaraviso                → envía un aviso de prueba (Telegram/correo)
//   /api/admin?clave=XXX&accion=estado&c=CODIGO            → decisión registrada
//   /api/admin?clave=XXX&accion=reiniciar&c=CODIGO         → borra la decisión (solo enlaces de prueba)
//   /api/admin?clave=XXX&accion=reiniciar&c=CODIGO&forzar=1 → también el definitivo (emergencias)
const { cmd, key, cerradoKey } = require('../lib/store');
const { tokens } = require('../lib/tokens');
const { send, query } = require('../lib/http');
const { avisar } = require('../lib/aviso');

const OPS = { A: 'ALFA-01 · ÍTACA (cita)', B: 'BRAVO-02 · NÉMESIS (plan entre amigos)' };
const resumen = (raw, cerr) => {
  const z = cerr ? JSON.parse(cerr) : null;
  const cierre = z ? { transmitido: z.at } : {};
  if (!raw) return z && z.denegada ? { estado: 'denegada y transmitida', ...cierre } : { estado: 'sin decisión' };
  const d = JSON.parse(raw);
  return { estado: z ? 'autorizado y transmitido' : 'autorizado (sin transmitir)', expediente: OPS[d.k] || d.k, fechas: d.none ? ['alternativa: ' + d.altDate] : d.dates, registrado: d.at, ...cierre };
};
const leer = async (c) => resumen(await cmd(['GET', key(c)]), await cmd(['GET', cerradoKey(c)]));

module.exports = async (req, res) => {
  const admin = process.env.BBX_ADMIN || '';
  if (admin.length < 12 || query(req, 'clave') !== admin) return send(res, 403, { error: 'acceso denegado' });
  try {
    const T = tokens(), accion = query(req, 'accion') || 'lista', c = query(req, 'c');
    if (accion === 'lista') {
      const out = [];
      for (const [t, kind] of T) out.push({ codigo: t, tipo: kind, ...(await leer(t)) });
      return send(res, 200, { enlaces: out });
    }
    if (accion === 'probaraviso')
      return send(res, 200, await avisar({ tipo: 'prueba', decision: { k: 'A', dates: ['14'] }, denegada: false, at: new Date().toISOString() }));
    if (!T.has(c)) return send(res, 404, { error: 'código desconocido' });
    if (accion === 'estado') return send(res, 200, { codigo: c, tipo: T.get(c), ...(await leer(c)) });
    if (accion === 'reiniciar') {
      if (T.get(c) === 'definitivo' && query(req, 'forzar') !== '1')
        return send(res, 409, { error: 'El enlace definitivo solo se reinicia añadiendo &forzar=1' });
      await cmd(['DEL', key(c)]); await cmd(['DEL', cerradoKey(c)]);
      return send(res, 200, { codigo: c, reiniciado: true });
    }
    return send(res, 400, { error: 'acción desconocida' });
  } catch (e) {
    return send(res, 500, { error: 'servidor' });
  }
};
