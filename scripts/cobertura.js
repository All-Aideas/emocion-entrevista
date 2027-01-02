'use strict';
// Qué funciones ejecutan de verdad las pruebas. Lo usa scripts/qa.js (kit-allaideas). Sin dependencias.
//   soloCodigo(fuente, archivo) → el código sin comentarios ni textos: un "flag(" escrito en un texto no cuenta
//   iniciar(root, env)          → prende la medición de Node y de Python en las pruebas que se corran con ese env
//   .cerrar(archivos)           → { sinEjecutar: [{ archivo, funcion, linea }], sinMedir: [archivo] }
// Ejecutarse no prueba que el resultado esté bien: eso lo dicen las pruebas. Acá se ve lo que ninguna toca.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { fileURLToPath } = require('node:url');

const slash = s => s.replace(/\\/g, '/');
const igual = s => (process.platform === 'win32' ? slash(s).toLowerCase() : slash(s));

// ---------- código sin comentarios ni textos ----------
function sinTextosC(s) {
  let out = '';
  const pila = []; // llaves abiertas dentro de ${…}
  const regex = () => /(^|[=(,:;!&|?{}[\]+\-*%<>~^]|\b(return|typeof|case|in|of|do|else|void|delete|throw|new))\s*$/.test(out.slice(-40)) && !/[)\]]\s*$/.test(out.slice(-5));
  const plantilla = i => { // desde después del ` o de la } que cierra; devuelve dónde sigue el código
    for (; i < s.length; i++) {
      if (s[i] === '\\') { i++; continue; }
      if (s[i] === '`') { out += '`'; return i + 1; }
      if (s[i] === '$' && s[i + 1] === '{') { out += '${'; pila.push(0); return i + 2; }
      if (s[i] === '\n') out += '\n';
    }
    return i;
  };
  for (let i = 0; i < s.length;) {
    const c = s[i];
    if (c === '/' && s[i + 1] === '/') { while (i < s.length && s[i] !== '\n') i++; continue; }
    if (c === '/' && s[i + 1] === '*') { const f = s.indexOf('*/', i + 2); const fin = f < 0 ? s.length : f + 2; out += ` ${s.slice(i, fin).replace(/[^\n]/g, '')}`; i = fin; continue; }
    if (c === '"' || c === "'") { out += c; i++; while (i < s.length && s[i] !== c && s[i] !== '\n') i += s[i] === '\\' ? 2 : 1; if (s[i] === c) { out += c; i++; } continue; }
    if (c === '`') { out += '`'; i = plantilla(i + 1); continue; }
    if (c === '/' && regex()) {
      let j = i + 1; let clase = false;
      while (j < s.length && s[j] !== '\n' && (clase || s[j] !== '/')) { if (s[j] === '\\') j++; else if (s[j] === '[') clase = true; else if (s[j] === ']') clase = false; j++; }
      if (s[j] === '/') { out += '/ /'; i = j + 1; continue; }
    }
    if (pila.length) {
      if (c === '{') pila[pila.length - 1]++;
      else if (c === '}') { if (!pila[pila.length - 1]) { pila.pop(); out += '}'; i = plantilla(i + 1); continue; } pila[pila.length - 1]--; }
    }
    out += c; i++;
  }
  return out;
}
const sinTextosPy = s => s.replace(/("""|''')[\s\S]*?\1|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|#[^\n]*/g, t => (t[0] === '#' ? '' : `""${t.replace(/[^\n]/g, '')}`));
function soloCodigo(fuente, archivo) {
  if (/\.py$/i.test(archivo)) return sinTextosPy(fuente);
  if (/\.(html|vue|svelte)$/i.test(archivo)) return [...fuente.matchAll(/<script(?![^>]*json)[^>]*>([\s\S]*?)<\/script>/gi)].map(m => sinTextosC(m[1])).join('\n');
  return sinTextosC(fuente);
}

// ---------- medición ----------
// Python: sitecustomize se carga solo en cada proceso. Desde 3.12 casi no agrega tiempo (sys.monitoring).
const SITIO = `import atexit, json, os, sys, threading
_d, _r, _v = os.environ["QA_COBERTURA"], os.path.normcase(os.path.realpath(os.environ["QA_RAIZ"])) + os.sep, set()
def _ver(c):
    f = os.path.normcase(os.path.realpath(c.co_filename))
    if f.startswith(_r): _v.add((f[len(_r):].replace(os.sep, "/"), c.co_firstlineno))
@atexit.register
def _fin():
    if _v:
        with open(os.path.join(_d, "py-%d-%s.json" % (os.getpid(), os.urandom(4).hex())), "w", encoding="utf-8") as a: json.dump(sorted(_v), a)
if hasattr(sys, "monitoring"):
    _m = sys.monitoring
    def _uno(c, o):
        _ver(c)
        return _m.DISABLE
    try:
        _m.use_tool_id(_m.COVERAGE_ID, "kit-qa")
        _m.register_callback(_m.COVERAGE_ID, _m.events.PY_START, _uno)
        _m.set_events(_m.COVERAGE_ID, _m.events.PY_START)
    except ValueError: pass
else:
    _h = set()
    def _uno(f, e, a):
        if e == "call" and f.f_code not in _h:
            _h.add(f.f_code)
            _ver(f.f_code)
    threading.setprofile(_uno)
    sys.setprofile(_uno)
`;
const INVENTARIO = `import ast, json, sys
r = {}
for f in json.load(sys.stdin):
    try: t = ast.parse(open(f, encoding="utf-8-sig").read())
    except (OSError, SyntaxError, ValueError): continue
    r[f] = [[n.name, min([n.lineno] + [d.lineno for d in n.decorator_list]), n.lineno] for n in ast.walk(t) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("__")]
print(json.dumps(r))
`;
const nombrePaso = antes => (/\bpaso\s*\(\s*(['"`])([^'"`\n]+)\1\s*,\s*(?:async\s*)?$/.exec(antes) || [])[2] || '';

function iniciar(root, env) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'qa-cobertura-'));
  const sitio = path.join(dir, 'sitio');
  fs.mkdirSync(sitio);
  fs.writeFileSync(path.join(sitio, 'sitecustomize.py'), SITIO);
  env.NODE_V8_COVERAGE = path.join(dir, 'v8');
  env.QA_COBERTURA = dir;
  env.QA_RAIZ = root;
  env.PYTHONPATH = [sitio, env.PYTHONPATH].filter(Boolean).join(path.delimiter);
  const real = igual(fs.realpathSync(root));

  function deNode(archivos) {
    const por = new Map(archivos.map(a => [igual(a), a]));
    const vistos = new Map(); // archivo → Map(posición → { funcion, linea, n })
    let hojas = [];
    try { hojas = fs.readdirSync(env.NODE_V8_COVERAGE).filter(f => f.endsWith('.json')); } catch (_) { return vistos; }
    for (const h of hojas) {
      let d; try { d = JSON.parse(fs.readFileSync(path.join(env.NODE_V8_COVERAGE, h), 'utf8')); } catch (_) { continue; }
      for (const s of d.result || []) {
        let f = s.url;
        try { if (f.startsWith('file:')) f = fileURLToPath(f.replace(/[?#].*$/, '')); } catch (_) { continue; }
        if (!path.isAbsolute(f)) continue;
        try { f = fs.realpathSync(f); } catch (_) { continue; }
        const rel = igual(f).startsWith(`${real}/`) ? por.get(igual(f).slice(real.length + 1)) : null;
        if (!rel) continue;
        const fuente = fs.readFileSync(path.join(root, rel), 'utf8');
        const m = vistos.get(rel) || new Map();
        vistos.set(rel, m);
        for (const fn of s.functions) {
          const r = fn.ranges[0];
          if (!r || (r.startOffset === 0 && !fn.functionName)) continue; // el archivo entero
          const funcion = fn.functionName || nombrePaso(fuente.slice(Math.max(0, r.startOffset - 200), r.startOffset));
          if (!funcion) continue; // las anónimas de adentro cuentan con la función que las usa
          const x = m.get(r.startOffset) || { funcion, linea: fuente.slice(0, r.startOffset).split('\n').length, n: 0 };
          x.n += r.count;
          m.set(r.startOffset, x);
        }
      }
    }
    return vistos;
  }
  function dePython(archivos, python) {
    const r = spawnSync(python.cmd, [...python.pre, '-c', INVENTARIO], { cwd: root, input: JSON.stringify(archivos), encoding: 'utf8', windowsHide: true, maxBuffer: 1 << 26, env: { ...process.env, PYTHONIOENCODING: 'utf-8' } });
    let inv; try { inv = JSON.parse(r.stdout); } catch (_) { return null; }
    const hechas = new Set();
    for (const f of fs.readdirSync(dir).filter(x => /^py-/.test(x))) for (const [a, l] of JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'))) hechas.add(`${igual(a)}:${l}`);
    return Object.entries(inv).flatMap(([a, fs_]) => fs_.filter(([, l]) => !hechas.has(`${igual(a)}:${l}`)).map(([funcion, , linea]) => ({ archivo: a, funcion, linea })));
  }
  return {
    cerrar(archivos, python) {
      try {
        const js = archivos.filter(a => /\.(c|m)?js$/i.test(a));
        const py = archivos.filter(a => /\.py$/i.test(a));
        const node = deNode(js);
        const malPy = py.length && python ? dePython(py, python) : null;
        const sinEjecutar = [...node].flatMap(([archivo, m]) => [...m.values()].filter(x => !x.n).map(({ funcion, linea }) => ({ archivo, funcion, linea }))).concat(malPy || []);
        sinEjecutar.sort((a, b) => a.archivo.localeCompare(b.archivo) || a.linea - b.linea);
        return { sinEjecutar, sinMedir: archivos.filter(a => (js.includes(a) ? !node.has(a) : py.includes(a) ? !malPy : true)) };
      } finally { fs.rmSync(dir, { recursive: true, force: true }); }
    },
  };
}

module.exports = { soloCodigo, iniciar };
