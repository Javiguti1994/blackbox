// Almacenamiento persistente: Upstash Redis (API REST). Sin dependencias.
// Variables que crea la integración de Upstash en Vercel: KV_REST_API_URL y KV_REST_API_TOKEN
// (también se aceptan UPSTASH_REDIS_REST_URL / UPSTASH_REDIS_REST_TOKEN).
const URL_ = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
const TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;

// Memoria local solo para pruebas en este ordenador (BBX_MEMORIA=1). Nunca en Vercel.
const mem = globalThis.__bbxMem || (globalThis.__bbxMem = new Map());
function memCmd([op, key, val, flag]) {
  op = op.toUpperCase();
  if (op === 'GET') return mem.has(key) ? mem.get(key) : null;
  if (op === 'DEL') return mem.delete(key) ? 1 : 0;
  if (op === 'SET') { if (flag === 'NX' && mem.has(key)) return null; mem.set(key, val); return 'OK'; }
  throw new Error('op');
}

async function cmd(args) {
  if (!URL_ || !TOKEN) {
    if (process.env.BBX_MEMORIA === '1') return memCmd(args);
    throw new Error('Almacenamiento no configurado');
  }
  const r = await fetch(URL_, {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + TOKEN, 'Content-Type': 'application/json' },
    body: JSON.stringify(args)
  });
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j.result;
}

const key = (c) => 'bbx:decision:' + c;
const cerradoKey = (c) => 'bbx:cerrado:' + c;
module.exports = { cmd, key, cerradoKey };
