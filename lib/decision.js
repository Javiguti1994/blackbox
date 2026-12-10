const INFORMES = require('./informes.json');
// Lo que el navegador puede saber de una decisión ya registrada.
const publica = (d) => ({ k: d.k, dates: d.dates || [], none: !!d.none, altDate: d.altDate || '' });
const informe = (k) => INFORMES[k] || null;
module.exports = { publica, informe };
