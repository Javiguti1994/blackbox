// Panel privado del Director (variable BBX_ADMIN = clave privada).
//   /api/admin?clave=XXX&accion=lista                      → enlaces y su estado
//   /api/admin?clave=XXX&accion=estado&c=CODIGO            → decisión registrada
//   /api/admin?clave=XXX&accion=reiniciar&c=CODIGO         → borra la decisión (solo enlaces de prueba)
//   /api/admin?clave=XXX&accion=reiniciar&c=CODIGO&forzar=1 → también el definitivo (emergencias)
const { cmd, key } = require('../lib/store');
const { tokens } = require('../lib/tokens');
const { send, query } = require('../lib/http');

const OPS = { A: 'ALFA-01 · ÍTACA (cita)', B: 'BRAVO-02 · NÉMESIS (plan entre amigos)' };
const resumen = (raw) => {
  if (!raw) return { estado: 'sin decisión' };
  const d = JSON.parse(raw);
  return { estado: 'autorizado', expediente: OPS[d.k] || d.k, fechas: d.none ? ['alternativa: ' + d.altDate] : d.dates, registrado: d.at };
};

module.exports = async (req, res) => {
  const admin = process.env.BBX_ADMIN || '';
  if (admin.length < 12 || query(req, 'clave') !== admin) return send(res, 403, { error: 'acceso denegado' });
  try {
    const T = tokens(), accion = query(req, 'accion') || 'lista', c = query(req, 'c');
    if (accion === 'lista') {
      const out = [];
      for (const [t, kind] of T) out.push({ codigo: t, tipo: kind, ...resumen(await cmd(['GET', key(t)])) });
      return send(res, 200, { enlaces: out });
    }
    if (!T.has(c)) return send(res, 404, { error: 'código desconocido' });
    if (accion === 'estado') return send(res, 200, { codigo: c, tipo: T.get(c), ...resumen(await cmd(['GET', key(c)])) });
    if (accion === 'reiniciar') {
      if (T.get(c) === 'definitivo' && query(req, 'forzar') !== '1')
        return send(res, 409, { error: 'El enlace definitivo solo se reinicia añadiendo &forzar=1' });
      await cmd(['DEL', key(c)]);
      return send(res, 200, { codigo: c, reiniciado: true });
    }
    return send(res, 400, { error: 'acción desconocida' });
  } catch (e) {
    return send(res, 500, { error: 'servidor' });
  }
};
