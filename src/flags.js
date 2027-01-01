'use strict';
// Flags: se ve hasta dónde se ejecutó el código y dónde se rompió. Sirve en Node y en el navegador, sin dependencias.
//
//   const { paso, flag } = require('./flags');            // Node
//   <script src="src/flags.js"></script>                  // navegador: window.paso y window.flag
//
//   const login = paso('Login', (usuario, clave) => { … });   // envuelve la función (también async)
//   login('ana', '123')  →  ✓ Login   o   ✗ Login @ src/login.js:12:5
//   try { … } catch (err) { flag(err, 'qué estaba haciendo'); }
//
// En el navegador, al romperse sale un cartel con el recorrido. Se ve en localhost, abriendo el archivo
// o agregando ?flags=1 a la dirección; a los usuarios finales no les aparece. Ctrl+Alt+F lo abre siempre.
// En Node queda en la consola, en qa/recorrido.log y en qa/flags.json.
// Se anotan nombres de funciones, nunca los datos que reciben.
(function (raiz, crear) {
  const api = crear();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else { raiz.paso = api.paso; raiz.flag = api.flag; raiz.FLAGS = api; }
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const enWeb = typeof window !== 'undefined' && typeof document !== 'undefined';
  const nodo = !enWeb && typeof require === 'function' ? { fs: require('node:fs'), path: require('node:path') } : null;
  const raizProyecto = nodo ? nodo.path.join(__dirname, '..') : '';
  const enQa = nodo && !!process.env.KIT_QA; // los errores provocados por las pruebas no ensucian los registros
  const pasos = [];
  const vistos = new WeakSet();
  let nivel = 0;

  // Primera línea del stack que sea del proyecto → "src/archivo.js:12:5"
  function whereFromStack(stack) {
    const root = raizProyecto.replace(/\\/g, '/').toLowerCase();
    for (const line of String(stack || '').split('\n')) {
      const web = line.match(/((?:https?|file|blob):\/\/[^\s()]+?):(\d+):(\d+)\)?\s*$/);
      if (web && enWeb) {
        if (/\/flags\.js/.test(web[1])) continue;
        const f = web[1].replace(/[?#].*$/, '').replace(/^https?:\/\/[^/]+\//, '');
        return `${/^(file|blob):/.test(f) ? f.split('/').pop() : f || 'index.html'}:${web[2]}:${web[3]}`;
      }
      const m = line.match(/\(?([A-Za-z]:[\\/][^():]+|\/[^():]+):(\d+):(\d+)\)?\s*$/);
      if (!m || enWeb) continue;
      const file = m[1].replace(/\\/g, '/');
      if (/node_modules|node:internal|\/src\/flags\.js$/.test(file) || !file.toLowerCase().startsWith(root)) continue;
      return `${file.slice(root.length + 1)}:${m[2]}:${m[3]}`;
    }
    return '';
  }

  const icono = { corriendo: '…', ok: '✓', roto: '✗', cortado: '↳' };
  const linea = p => `${'  '.repeat(p.nivel)}${icono[p.estado]} ${p.nombre}${p.ms != null ? ` (${p.ms} ms)` : ''}${p.estado === 'roto' ? ` — ${p.error}${p.where ? ` @ ${p.where}` : ''}` : p.estado === 'cortado' ? ' — cortado por el error de adentro' : ''}`;
  const recorrido = (n = 25) => pasos.slice(-n).map(linea).join('\n');

  function escribir(archivo, hacer) {
    if (!nodo || enQa) return;
    try {
      nodo.fs.mkdirSync(nodo.path.join(raizProyecto, 'qa'), { recursive: true });
      hacer(nodo.path.join(raizProyecto, 'qa', archivo));
    } catch (_) { /* si no se puede escribir, igual se ve en consola */ }
  }
  function anotar(p) {
    escribir('recorrido.log', f => {
      try { if (nodo.fs.statSync(f).size > 1e6) nodo.fs.renameSync(f, `${f}.1`); } catch (_) { /* todavía no existe */ }
      nodo.fs.appendFileSync(f, `${new Date().toISOString()} ${linea(p)}\n`);
    });
  }

  function flag(err, context = '') {
    const obj = err !== null && typeof err === 'object';
    const entry = {
      at: new Date().toISOString(), source: 'app',
      message: `${context ? `${context}: ` : ''}${err && err.message ? err.message : String(err)}`,
      where: whereFromStack(err && err.stack), recorrido: recorrido(), resolved: false,
    };
    if (obj && vistos.has(err)) return entry; // el mismo error no se anota dos veces
    if (obj) vistos.add(err);
    escribir('flags.json', f => {
      let list = [];
      try { list = JSON.parse(nodo.fs.readFileSync(f, 'utf8')); } catch (_) { /* vacío */ }
      list.push(entry);
      nodo.fs.writeFileSync(f, JSON.stringify(list.slice(-200), null, 2));
    });
    if (!enQa) console.error(`⚑ ${entry.message}${entry.where ? ` @ ${entry.where}` : ''}${entry.recorrido ? `\nHasta dónde llegó:\n${entry.recorrido}` : ''}`);
    if (enWeb) cartel(entry);
    return entry;
  }

  function paso(nombre, fn) {
    if (typeof fn !== 'function') throw new TypeError(`paso("${nombre}") necesita una función`);
    const envuelta = function (...args) {
      const p = { nombre, estado: 'corriendo', nivel: nivel++, t: Date.now() };
      pasos.push(p);
      if (pasos.length > 500) pasos.shift();
      const cerrar = err => {
        p.ms = Date.now() - p.t;
        if (err === undefined) p.estado = 'ok';
        else {
          const repetido = err !== null && typeof err === 'object' && vistos.has(err);
          p.estado = repetido ? 'cortado' : 'roto';
          p.error = (err && err.message) || String(err);
          p.where = whereFromStack(err && err.stack);
          if (!repetido) flag(err, nombre);
        }
        anotar(p);
      };
      let r;
      try { r = fn.apply(this, args); } catch (err) { nivel--; cerrar(err === undefined ? new Error('error vacío') : err); throw err; }
      nivel--;
      if (r && typeof r.then === 'function') {
        return r.then(v => { cerrar(); return v; }, err => { cerrar(err === undefined ? new Error('error vacío') : err); throw err; });
      }
      cerrar();
      return r;
    };
    Object.defineProperty(envuelta, 'name', { value: fn.name || nombre });
    return envuelta;
  }

  // ---------- cartel en el navegador ----------
  let caja = null;
  const visible = () => /^(localhost|127\.0\.0\.1|\[::1\]|)$/.test(location.hostname) || /[?&]flags=1\b/.test(location.search);
  function cartel(entry, forzar) {
    if (!forzar && !visible()) return;
    if (!document.body) { document.addEventListener('DOMContentLoaded', () => cartel(entry, forzar), { once: true }); return; }
    if (caja) caja.remove();
    caja = document.createElement('div');
    caja.id = 'flags-cartel';
    const s = caja.attachShadow({ mode: 'open' });
    const el = (tag, txt, cls) => { const e = document.createElement(tag); if (txt) e.textContent = txt; if (cls) e.className = cls; return e; };
    const css = el('style', ':host{all:initial}section{position:fixed;right:16px;bottom:16px;z-index:2147483647;box-sizing:border-box;width:min(460px,calc(100vw - 32px));max-height:70vh;overflow:auto;background:#fff;color:#1b1b1f;border:2px solid #c4281c;border-radius:10px;padding:16px;font:14px/1.45 system-ui,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.25)}section.ok{border-color:#1d6b3a}h2{font-size:16px;margin:0 0 4px}p{margin:0 0 8px;overflow-wrap:anywhere}code{font:13px ui-monospace,Consolas,monospace;color:#a11}pre{font:13px/1.6 ui-monospace,Consolas,monospace;background:#f4f4f6;border-radius:6px;padding:10px;margin:0 0 12px;white-space:pre-wrap;overflow-wrap:anywhere}button{font:600 14px system-ui,sans-serif;min-height:36px;padding:0 14px;margin-right:8px;border-radius:6px;border:1px solid #1b1b1f;background:#fff;color:#1b1b1f;cursor:pointer}button:focus-visible{outline:3px solid #2563eb;outline-offset:2px}');
    const sec = el('section', '', entry ? '' : 'ok');
    sec.setAttribute('role', entry ? 'alert' : 'status');
    sec.append(el('h2', entry ? '⚑ Se rompió acá' : 'Recorrido del código'));
    if (entry) { sec.append(el('p', entry.message)); if (entry.where) { const p = el('p'); p.append(el('code', entry.where)); sec.append(p); } }
    const texto = (entry ? entry.recorrido : recorrido()) || 'Todavía no se ejecutó ningún paso.';
    sec.append(el('p', 'Hasta dónde llegó:'), el('pre', texto));
    const copiar = el('button', 'Copiar para Claude');
    copiar.onclick = () => {
      const t = `${entry ? `⚑ ${entry.message}\n@ ${entry.where || '?'}\n` : ''}Recorrido:\n${texto}`;
      Promise.resolve().then(() => navigator.clipboard.writeText(t)).then(() => { copiar.textContent = 'Copiado'; }, () => { copiar.textContent = 'Seleccioná el texto y copialo'; });
    };
    const cerrar = el('button', 'Cerrar');
    cerrar.onclick = () => { caja.remove(); caja = null; };
    sec.append(copiar, cerrar);
    s.append(css, sec);
    document.body.append(caja);
  }
  if (enWeb) {
    window.addEventListener('error', e => { if (e.error || e.message) flag(e.error || new Error(e.message), 'error sin atrapar'); });
    window.addEventListener('unhandledrejection', e => flag(e.reason || new Error('promesa rechazada'), 'promesa sin atrapar'));
    window.addEventListener('keydown', e => { if (e.ctrlKey && e.altKey && String(e.key).toLowerCase() === 'f') cartel(null, true); });
  }

  return { paso, flag, recorrido, whereFromStack, mostrar: () => enWeb && cartel(null, true) };
});
