// GET /api/estado?c=<codigo>  → estado de la invitación. No modifica nada
// (seguro ante las previsualizaciones de enlaces de WhatsApp).
const { cmd, key, cerradoKey } = require('../lib/store');
const { tokens } = require('../lib/tokens');
const { send, query } = require('../lib/http');
const { publica, informe } = require('../lib/decision');

module.exports = async (req, res) => {
  try {
    const c = query(req, 'c');
    if (!tokens().has(c)) return send(res, 404, { estado: 'invalido' });
    if (await cmd(['GET', cerradoKey(c)])) return send(res, 200, { estado: 'cerrado' });
    const raw = await cmd(['GET', key(c)]);
    if (!raw) return send(res, 200, { estado: 'nuevo' });
    const d = JSON.parse(raw);
    return send(res, 200, { estado: 'autorizado', decision: publica(d), informe: informe(d.k) });
  } catch (e) {
    return send(res, 500, { error: 'servidor' });
  }
};
