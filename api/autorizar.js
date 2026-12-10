// POST /api/autorizar  { c, k, dates, none, altDate }
// Registra la decisión UNA sola vez (SET ... NX es atómico en Redis). Si ya existía,
// no se modifica y se devuelve la registrada. Solo entrega el informe autorizado.
const { cmd, key, cerradoKey } = require('../lib/store');
const { tokens } = require('../lib/tokens');
const { send, body } = require('../lib/http');
const { publica, informe } = require('../lib/decision');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return send(res, 405, { error: 'metodo' });
  try {
    const b = await body(req);
    const c = String(b.c || '');
    if (!tokens().has(c)) return send(res, 404, { estado: 'invalido' });
    if (await cmd(['GET', cerradoKey(c)])) return send(res, 409, { estado: 'cerrado' });
    const k = b.k === 'A' || b.k === 'B' ? b.k : null;
    if (!k) return send(res, 400, { error: 'expediente' });
    const dates = Array.isArray(b.dates) ? b.dates.map(String).filter(d => /^\d{1,2}$/.test(d)).slice(0, 4) : [];
    const altDate = /^\d{4}-\d{2}-\d{2}$/.test(b.altDate || '') ? b.altDate : '';
    const d = { k, dates, none: !!b.none && !!altDate, altDate, at: new Date().toISOString() };
    const ok = await cmd(['SET', key(c), JSON.stringify(d), 'NX']);
    const final = ok === 'OK' ? d : JSON.parse(await cmd(['GET', key(c)]));
    return send(res, 200, { estado: 'autorizado', nueva: ok === 'OK', decision: publica(final), informe: informe(final.k) });
  } catch (e) {
    return send(res, 500, { error: 'servidor' });
  }
};
