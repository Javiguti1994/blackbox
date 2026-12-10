// POST /api/transmitir  { c, denegada }
// La Ministra pulsa «Transmitir resolución»: se cierra el archivo y se avisa al Director por correo.
// Solo la primera transmisión avisa (SET ... NX). Después el enlace muestra «Archivo cerrado».
const { cmd, key, cerradoKey } = require('../lib/store');
const { tokens } = require('../lib/tokens');
const { send, body } = require('../lib/http');
const { avisar } = require('../lib/aviso');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return send(res, 405, { error: 'metodo' });
  try {
    const b = await body(req);
    const c = String(b.c || ''), T = tokens();
    if (!T.has(c)) return send(res, 404, { estado: 'invalido' });
    const raw = await cmd(['GET', key(c)]);
    const decision = raw ? JSON.parse(raw) : null;
    const denegada = !decision && !!b.denegada;
    if (!decision && !denegada) return send(res, 409, { error: 'sin decisión' });
    const at = new Date().toISOString();
    const ok = await cmd(['SET', cerradoKey(c), JSON.stringify({ at, denegada }), 'NX']);
    if (ok !== 'OK') return send(res, 200, { estado: 'cerrado', nueva: false });
    let aviso;
    try { aviso = await avisar({ tipo: T.get(c), decision, denegada, at }); } catch (e) { aviso = { enviado: false }; }
    if (!aviso.enviado) console.error('Aviso no enviado', aviso);
    return send(res, 200, { estado: 'cerrado', nueva: true });
  } catch (e) {
    return send(res, 500, { error: 'servidor' });
  }
};
