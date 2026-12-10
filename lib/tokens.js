// Enlaces válidos. Variable BBX_TOKENS: "codigo1:definitivo,codigo2:prueba,codigo3:prueba".
// El enlace de cada invitación es  https://<dominio>/?c=<codigo>
function tokens() {
  const m = new Map();
  (process.env.BBX_TOKENS || '').split(',').map(s => s.trim()).filter(Boolean).forEach(p => {
    const [t, kind] = p.split(':');
    if (t && /^[A-Za-z0-9_-]{16,}$/.test(t)) m.set(t, kind === 'definitivo' ? 'definitivo' : 'prueba');
  });
  return m;
}
module.exports = { tokens };
