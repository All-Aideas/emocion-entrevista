#!/usr/bin/env node
'use strict';
// QA del proyecto (kit-allaideas, kit-qa 2). Sin dependencias.
//   node scripts/qa.js                    → corre todas las pruebas y actualiza MATRIZ.md
//   node scripts/qa.js --hook             → modo hook de Claude Code: si falla sale con código 2
//   node scripts/qa.js --json             → resultado para otras herramientas
//   node scripts/qa.js --quitar "Login"   → sólo si el dueño decidió sacar esa función o parte de sus pruebas
//
// UNA FUNCIÓN = UN ARCHIVO DE PRUEBA en tests/, en el lenguaje que sea, con estas líneas arriba:
//   @funcion  Login
//   @criterio Con usuario y clave correctos entra; con clave mala avisa y no entra
//   @riesgo   alto            (alto, medio o bajo: qué pasa si se rompe)
//   @archivos src/login.js    (código que cubre, separado por comas; también carpetas: src/login/)
// Las funciones quedan registradas en tests/funciones.json. Si un cambio borra una, o le saca pruebas,
// el QA falla: "Se perdió la funcionalidad". De ahí sale sola la matriz de pruebas y riesgo (MATRIZ.md).
//
// Corre solo: tests/*.test.js (node --test) y tests/test_*.py (pytest, o unittest si no está).
// Para otro lenguaje, qa.config.json: { "cmd": "mvn -q test" }
// Además mide qué funciones ejecutan las pruebas (scripts/cobertura.js). Lo que ninguna toca sale como aviso;
// con { "estricto": true } en qa.config.json, falla.
const fs = require('node:fs');
const path = require('node:path');
const { spawn, spawnSync } = require('node:child_process');
const { soloCodigo, iniciar } = require('./cobertura');

const root = path.resolve(__dirname, '..');
const has = n => process.argv.includes(n);
const hook = has('--hook');
const qaDir = path.join(root, 'qa');
const testsDir = path.join(root, 'tests');
const LOCK = path.join(testsDir, 'funciones.json');
const slash = s => s.replace(/\\/g, '/');
const read = f => { try { return fs.readFileSync(f, 'utf8'); } catch (_) { return ''; } };
const json = (f, d) => { try { return JSON.parse(read(f)); } catch (_) { return d; } };
const env = { ...process.env, KIT_QA: '1', PYTHONIOENCODING: 'utf-8', PYTHONDONTWRITEBYTECODE: '1', PYTHONPATH: [root, process.env.PYTHONPATH].filter(Boolean).join(path.delimiter) };
// Si este QA corre dentro de otro `node --test`, el hijo mandaría los resultados al padre y contaríamos 0.
delete env.NODE_TEST_CONTEXT;

const SKIP = new Set(['node_modules', '.git', '.claude', 'qa', 'dist', 'build', 'target', '.venv', 'venv', '__pycache__', '.next', 'data', 'vendor']);
function walk(dir, base = root) {
  let list = [];
  try { list = fs.readdirSync(dir, { withFileTypes: true }); } catch (_) { return []; }
  return list.flatMap(e => (e.isDirectory() ? (SKIP.has(e.name) ? [] : walk(path.join(dir, e.name), base)) : [slash(path.relative(base, path.join(dir, e.name)))]));
}

// En modo hook, sólo si se tocó código del proyecto (no docs, no qa/, no node_modules).
function shouldRun() {
  let fp = '';
  try { fp = (JSON.parse((process.stdin.isTTY ? '' : fs.readFileSync(0, 'utf8')) || '{}').tool_input || {}).file_path || ''; } catch (_) { return true; }
  if (!fp) return true;
  const abs = path.resolve(fp).toLowerCase();
  const r = root.toLowerCase() + path.sep;
  if (!abs.startsWith(r)) return false;
  if (/[\\/](qa|node_modules|\.git|data)[\\/]/.test(abs.slice(r.length - 1))) return false;
  return /\.(js|mjs|cjs|ts|tsx|jsx|html|css|json|py|java|kt|go|rs|rb|php|cs|sql)$/i.test(abs);
}

// ---------- pruebas por lenguaje: cada una devuelve { tests, pass, failures } ----------
function parseTap(out) {
  const lines = out.split(/\r?\n/);
  const count = k => { const m = out.match(new RegExp(`^# ${k} (\\d+)`, 'm')); return m ? Number(m[1]) : 0; };
  const failures = [];
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^\s*not ok \d+ - (.+?)\s*$/);
    if (!m) continue;
    const f = { name: m[1].replace(/\s+#.*$/, ''), error: '', where: '' };
    let location = '';
    for (let j = i + 1; j < lines.length && j < i + 80; j++) {
      const l = lines[j];
      if (/^\s*(not )?ok \d+ /.test(l)) break;
      const err = l.match(/^\s*error:\s*(.*)$/);
      if (err && !f.error) {
        let e = err[1].trim();
        if (/^[|>]-?$/.test(e)) e = (lines[j + 1] || '').trim();
        f.error = e.replace(/^['"]|['"]$/g, '');
      }
      // La línea exacta que falló sale del stack; `location:` es donde se declaró el test (respaldo).
      const st = /^\s*location:/.test(l) ? null : l.replace(/\\\\/g, '\\').match(/((?:tests|src|lib)[\\/][\w. /\\-]+?\.\w+):(\d+):(\d+)/);
      if (st && !f.where) f.where = `${slash(st[1])}:${st[2]}:${st[3]}`;
      const loc = l.match(/^\s*location:\s*'?(.+?)'?\s*$/);
      if (loc && !location) {
        const raw = loc[1].replace(/\\\\/g, '\\');
        const pos = (raw.match(/:\d+:\d+$/) || [''])[0];
        location = slash(path.relative(root, raw.slice(0, raw.length - pos.length))) + pos;
      }
    }
    if (!f.where) f.where = location;
    if (/subtests? failed/i.test(f.error)) continue;
    failures.push(f);
  }
  return { tests: count('tests'), pass: count('pass'), failures };
}
function runNode(file) {
  // node cuenta un archivo vacío como una prueba que pasa: acá no vale.
  if (!/\b(test|it)\s*(\.\w+\s*)?\(/.test(read(path.join(root, file)).replace(/^\s*\/\/.*$/gm, ''))) return { tests: 0, pass: 0, failures: [] };
  const r = spawnSync(process.execPath, ['--test', '--test-reporter=tap', file], { cwd: root, encoding: 'utf8', env, timeout: 6e5, windowsHide: true });
  const out = `${r.stdout || ''}${r.stderr || ''}`;
  const t = parseTap(out);
  if (r.status !== 0 && !t.failures.length) t.failures.push({ name: file, error: out.trim().split('\n').slice(-3).join(' | ') || 'no terminó', where: file });
  return t;
}
let py;
function python() {
  if (py !== undefined) return py;
  py = null;
  for (const c of process.platform === 'win32' ? [['python'], ['py', '-3']] : [['python3'], ['python']]) {
    if (spawnSync(c[0], [...c.slice(1), '-c', 'print(1)'], { encoding: 'utf8', windowsHide: true }).status !== 0) continue;
    py = { cmd: c[0], pre: c.slice(1), pytest: spawnSync(c[0], [...c.slice(1), '-c', 'import pytest'], { windowsHide: true }).status === 0 };
    break;
  }
  return py;
}
const argsPython = (p, file) => [...p.pre, ...(p.pytest ? ['-m', 'pytest', '-q', '--tb=short', '-p', 'no:cacheprovider', file] : ['-m', 'unittest', 'discover', '-s', path.posix.dirname(file), '-p', path.posix.basename(file)])];
// Python tarda en arrancar: los archivos corren de a 4 a la vez, cada uno en su proceso. Se lee igual que de a uno.
const corridas = new Map();
async function correrPython(files) {
  const p = files.length ? python() : null;
  if (!p) return;
  const cola = [...files];
  const uno = file => new Promise(fin => {
    const r = { status: null, stdout: '', stderr: '' };
    const h = spawn(p.cmd, argsPython(p, file), { cwd: root, env, timeout: 6e5, windowsHide: true });
    for (const k of ['stdout', 'stderr']) { h[k].setEncoding('utf8'); h[k].on('data', d => { r[k] += d; }); }
    h.on('error', e => { r.stderr += e.message; });
    h.on('close', code => { r.status = code; corridas.set(file, r); fin(); });
  });
  await Promise.all(Array.from({ length: 4 }, async () => { while (cola.length) await uno(cola.shift()); }));
}
function runPython(file) {
  const p = python();
  if (!p) return { tests: 0, pass: 0, failures: [{ name: file, error: 'No encontré Python en esta compu', where: file }] };
  const r = corridas.get(file);
  const out = `${r.stdout || ''}${r.stderr || ''}`;
  const num = re => { const m = out.match(re); return m ? Number(m[1]) : 0; };
  const bad = [...out.matchAll(/^(?:FAILED|ERROR) \S+?::(?:\w+::)*(\S+)(?: - (.*))?$/gm)].map(m => ({ name: m[1], error: m[2] || '' }))
    .concat([...out.matchAll(/^(?:FAIL|ERROR): (\S+)/gm)].map(m => ({ name: m[1], error: (out.slice(m.index).match(/^\w*(?:Error|Exception)\b.*$/m) || [''])[0] })));
  for (const f of bad) {
    const near = out.slice(Math.max(0, out.indexOf(f.name)));
    const w = [...near.split(/\n(?:={5,}|_{5,})/)[0].matchAll(/(?:File ")?([^\s"]+\.py)(?:", line |:)(\d+)/g)].map(m => slash(path.relative(root, path.resolve(root, m[1]))) + `:${m[2]}`).filter(x => !x.startsWith('..'));
    f.where = w.at(-1) || file;
  }
  const pass = p.pytest ? num(/(\d+) passed/) : Math.max(0, num(/Ran (\d+) tests?/) - bad.length - num(/skipped=(\d+)/));
  const tests = p.pytest ? pass + num(/(\d+) failed/) + num(/(\d+) errors?\b/) : num(/Ran (\d+) tests?/);
  if (r.status !== 0 && tests && !bad.length) bad.push({ name: file, error: out.trim().split('\n').slice(-3).join(' | '), where: file });
  return { tests, pass, failures: bad };
}

// ---------- funciones registradas ----------
const tag = (s, n) => (s.match(new RegExp(`@${n}[ \\t]+(.+?)[ \\t]*(?:\\*/|-->)?[ \\t]*$`, 'm')) || [])[1] || '';
function funcionDe(file) {
  const s = read(path.join(root, file)).split(/\r?\n/).slice(0, 40).join('\n');
  const funcion = tag(s, 'funci[oó]n');
  if (!funcion) return null;
  const r = tag(s, 'riesgo').toLowerCase().split(/\s/)[0];
  return { funcion, archivo: file, criterio: tag(s, 'criterio'), riesgo: ['alto', 'medio', 'bajo'].includes(r) ? r : 'sin definir', archivos: tag(s, 'archivos').split(',').map(x => slash(x.trim()).replace(/^\.\//, '')).filter(Boolean) };
}

// Código del proyecto que ninguna prueba dice cubrir, y código sin flags.
function revisarCodigo(funciones) {
  const cubre = funciones.flatMap(f => f.archivos);
  const code = walk(root).filter(f => /\.(js|mjs|cjs|ts|tsx|jsx|vue|svelte|html|py|java|kt|go|rs|rb|php|cs|swift|dart)$/i.test(f)
    && !/^(tests?|scripts)\//.test(f) && !/(^|\/)flags\.\w+$/i.test(f) && !/(\.config\.\w+|\.d\.ts|(^|\/)__init__\.py)$/.test(f) && !/(^|\/)test\//.test(f)
    && !(/\.html$/i.test(f) && !/<script(?![^>]*\bsrc=)(?![^>]*json)[^>]*>\s*\S/i.test(read(path.join(root, f)))));
  return {
    sinQa: code.filter(f => !cubre.some(c => c === f || (c.endsWith('/') && f.startsWith(c)))),
    // Sólo vale en el código: escrito en un comentario o en un texto no instrumenta nada.
    sinFlags: code.filter(f => !/\bpaso\s*\(|@paso\b|\bflag\s*\(/i.test(soloCodigo(read(path.join(root, f)), f))),
    code,
  };
}

function matriz(funciones, extra) {
  const c = s => String(s || '—').replace(/\|/g, '\\|');
  const orden = { alto: 0, medio: 1, 'sin definir': 1, bajo: 2 };
  const estado = f => (f.ok ? '✓ pasa' : '✗ falla');
  const accion = f => (f.ok ? (f.riesgo === 'sin definir' ? 'Definir el riesgo' : f.riesgo === 'alto' && f.pruebas != null && f.pruebas < 2 ? 'Sumar casos: es de riesgo alto y tiene 1 sola prueba' : 'Ninguna') : f.riesgo === 'alto' ? 'FRENAR: no publicar' : 'Arreglar antes de cerrar');
  const list = [...funciones].sort((a, b) => (a.ok - b.ok) || (orden[a.riesgo] - orden[b.riesgo]) || a.funcion.localeCompare(b.funcion));
  const md = ['# MATRIZ DE PRUEBAS Y RIESGO', '', '_La arma `node scripts/qa.js` a partir de las pruebas. No se edita a mano._', '', '## Pruebas', '',
    '| Función | Qué se comprueba | Código | Prueba | Casos | Estado |', '|---|---|---|---|---|---|',
    ...(list.length ? list.map(f => `| ${c(f.funcion)} | ${c(f.criterio)} | ${c(f.archivos.join(', '))} | \`${f.archivo}\` | ${f.pruebas ?? '—'} | ${estado(f)} |`) : ['| — | Todavía no hay funciones registradas | — | — | — | — |']),
    '', '## Riesgo', '', '| Función | Riesgo si se rompe | Estado | Qué hacer |', '|---|---|---|---|',
    ...(list.length ? list.map(f => `| ${c(f.funcion)} | ${f.riesgo} | ${estado(f)} | ${accion(f)} |`) : ['| — | — | — | — |'])];
  if (extra.sinQa.length) md.push('', '## Código sin QA', '', ...extra.sinQa.map(f => `- \`${f}\``));
  if (extra.sinFlags.length) md.push('', '## Código sin flags', '', ...extra.sinFlags.map(f => `- \`${f}\``));
  const sueltas = extra.sinEjecutar || [];
  if (sueltas.length) md.push('', `## Funciones que ninguna prueba ejecuta (${sueltas.length})`, '', ...Object.entries(sueltas.reduce((a, f) => { (a[f.archivo] = a[f.archivo] || []).push(f.funcion); return a; }, {})).map(([a, l]) => `- \`${a}\`: ${c(l.join(', '))}`));
  if ((extra.sinMedir || []).length) md.push('', '## Código sin medir', '', 'Acá no se sabe qué ejecutan las pruebas (corre en el navegador, en otro lenguaje o ninguna lo carga):', '', ...extra.sinMedir.map(f => `- \`${f}\``));
  const text = `${md.join('\n')}\n`;
  const file = path.join(root, 'MATRIZ.md');
  if (read(file).replace(/\r\n/g, '\n') !== text) fs.writeFileSync(file, text);
}

async function run() {
  const started = Date.now();
  const cfg = json(path.join(root, 'qa.config.json'), {});
  const all = walk(testsDir);
  const files = all.map(f => `tests/${slash(path.relative(testsDir, path.join(root, f)))}`);
  const failures = [];
  const funciones = [];
  let tests = 0;
  let pass = 0;
  let output = '';
  let cmdOk = true;
  if (cfg.cmd) {
    const r = spawnSync(cfg.cmd, { cwd: root, shell: true, encoding: 'utf8', env, timeout: 6e5, windowsHide: true });
    output = `${r.stdout || ''}${r.stderr || ''}`;
    cmdOk = r.status === 0;
    if (!cmdOk) failures.push({ name: cfg.cmd, error: output.trim().split('\n').slice(-5).join(' | '), where: '' });
  }
  let ran = 0;
  const medicion = cfg.cmd ? null : iniciar(root, env);
  if (!cfg.cmd) await correrPython(files.filter(f => /(^|\/)(test_[^/]*|[^/]*_test)\.py$/.test(f)));
  for (const f of files) {
    const kind = cfg.cmd ? null : /\.test\.(c|m)?js$/.test(f) ? runNode : /(^|\/)(test_[^/]*|[^/]*_test)\.py$/.test(f) ? runPython : null;
    const fn = funcionDe(f);
    if (!kind) { if (fn) funciones.push({ ...fn, pruebas: null, ok: cfg.cmd ? cmdOk : false, sinCorrer: !cfg.cmd }); continue; }
    ran++;
    const t = kind(f);
    if (!t.tests && !t.failures.length) t.failures.push({ name: f, error: 'el archivo no tiene ninguna prueba', where: f });
    tests += t.tests; pass += t.pass; failures.push(...t.failures);
    if (fn) funciones.push({ ...fn, pruebas: t.pass, ok: !t.failures.length });
  }
  for (const f of funciones.filter(x => x.sinCorrer)) failures.push({ name: f.funcion, error: `no sé correr ${f.archivo}: creá qa.config.json con { "cmd": "…" }`, where: f.archivo });
  if (!cfg.cmd && !ran) failures.push({ name: 'no hay tests', error: 'Creá al menos una prueba en tests/', where: 'tests/' });

  // Funcionalidad perdida: estaba registrada y ya no tiene pruebas, o tiene menos.
  const lock = fs.existsSync(LOCK) ? json(LOCK, null) : {};
  if (!lock || typeof lock !== 'object' || Array.isArray(lock) ||
      Object.values(lock).some(l => !l || !l.archivo || !(l.pruebas === null || Number.isInteger(l.pruebas)))) {
    failures.push({ name: 'Registro dañado', error: 'Recuperá tests/funciones.json antes de continuar', where: 'tests/funciones.json' });
    return { ok:false, tests, pass, ms:Date.now()-started, failures, funciones, sinQa: [], sinFlags: [], sinEjecutar: [], sinMedir: [] };
  }
  for (const f of funciones) {
    const defectos = [];
    if (funciones.some(g => g !== f && g.funcion === f.funcion)) defectos.push('nombre duplicado');
    if (!f.criterio.trim()) defectos.push('falta @criterio');
    if (f.riesgo === 'sin definir') defectos.push('falta @riesgo válido');
    if (!f.archivos.length) defectos.push('falta @archivos');
    for (const a of f.archivos) {
      if (path.isAbsolute(a) || a.split('/').includes('..') || !fs.existsSync(path.join(root,a))) defectos.push('referencia inválida en @archivos ' + a);
    }
    if (defectos.length) {
      f.ok = false;
      failures.push({ name:f.funcion, error:defectos.join(', '), where:f.archivo });
    }
  }
  const q = process.argv.indexOf('--quitar');
  if (q > -1) { if (!lock[process.argv[q + 1]]) failures.push({ name: '--quitar', error: `no existe la función "${process.argv[q + 1]}"`, where: 'tests/funciones.json' }); delete lock[process.argv[q + 1]]; }
  const perdidas = [];
  for (const [name, l] of Object.entries(lock)) {
    const now = funciones.find(f => f.funcion === name);
    if (!now) { perdidas.push(name); failures.push({ name: `Se perdió la funcionalidad "${name}"`, error: `ya no está su prueba (${l.archivo}). Recuperala; si el dueño decidió sacarla: node scripts/qa.js --quitar "${name}"`, where: l.archivo }); } else if (now.ok && l.pruebas != null && now.pruebas != null && now.pruebas < l.pruebas) {
      now.ok = false;
      failures.push({ name: `"${name}" perdió pruebas`, error: `tenía ${l.pruebas} y pasan ${now.pruebas}. Recuperalas; si el dueño lo decidió: node scripts/qa.js --quitar "${name}"`, where: now.archivo });
    }
  }
  const next = { ...lock };
  for (const f of funciones) if (f.ok) next[f.funcion] = { archivo: f.archivo, pruebas: f.pruebas == null ? null : Math.max(f.pruebas, (lock[f.funcion] || {}).pruebas || 0) };
  const sorted = Object.fromEntries(Object.entries(next).sort(([a], [b]) => a.localeCompare(b)));
  const extra = revisarCodigo(funciones);
  Object.assign(extra, medicion ? medicion.cerrar(extra.code, python()) : { sinEjecutar: [], sinMedir: extra.code });
  delete extra.code;
  if (cfg.estricto) for (const f of extra.sinEjecutar) failures.push({ name: `Ninguna prueba ejecuta ${f.funcion}`, error: 'Sumá un caso que la use y compruebe el resultado', where: `${f.archivo}:${f.linea}` });
  for (const where of extra.sinQa) failures.push({name:'Sin QA',error:'Falta una prueba con @archivos',where});
  for (const where of extra.sinFlags) failures.push({name:'Sin flags',error:'Falta instrumentar con paso o flag',where});
  if (!failures.length && (Object.keys(sorted).length || fs.existsSync(LOCK)) && JSON.stringify(sorted) !== JSON.stringify(json(LOCK, null))) fs.writeFileSync(LOCK, `${JSON.stringify(sorted, null, 2)}\n`);
  matriz([...funciones, ...perdidas.map(n => ({ funcion: n, criterio: 'SE PERDIÓ: ya no está su prueba', archivos: [], archivo: lock[n].archivo, pruebas: 0, riesgo: 'alto', ok: false }))], extra);
  return { ok: !failures.length, tests: cfg.cmd ? null : tests, pass: cfg.cmd ? null : pass, ms: Date.now() - started, output, failures, funciones: funciones.map(f => ({ funcion: f.funcion, riesgo: f.riesgo, ok: f.ok, pruebas: f.pruebas })), ...extra };
}

function saveFlags(res) {
  fs.mkdirSync(qaDir, { recursive: true });
  const at = new Date().toISOString();
  fs.writeFileSync(path.join(qaDir, 'last.json'), JSON.stringify({ at, ok: res.ok, tests: res.tests, pass: res.pass, failures: res.failures }, null, 2));
  const flags = json(path.join(qaDir, 'flags.json'), []);
  for (const f of res.failures) flags.push({ at, source: 'qa', message: `${f.name}: ${f.error}`, where: f.where, resolved: false });
  if (res.ok) for (const f of flags) if (f.source === 'qa') f.resolved = true; // QA verde: las de QA quedan resueltas
  fs.writeFileSync(path.join(qaDir, 'flags.json'), JSON.stringify(flags.slice(-200), null, 2));
}

if (hook && !shouldRun()) process.exit(0);
(async () => {
const res = await run();
saveFlags(res);
const okF = res.funciones.filter(f => f.ok).length;
const summary = `QA ${res.ok ? '✓ OK' : '✗ FALLÓ'}${res.tests != null ? ` — ${res.pass}/${res.tests} tests` : ''}${res.funciones.length ? ` · ${okF}/${res.funciones.length} funciones` : ''} ${(res.sinEjecutar || []).length ? ` · ⚠ ${res.sinEjecutar.length} sin ejecutar` : ''} en ${(res.ms / 1000).toFixed(1)}s`;
const details = res.failures.map(f => `  ⚑ ${f.name}\n      ${f.error || '(sin mensaje)'}\n      @ ${f.where || '?'}`).join('\n');
if (has('--json')) {
  console.log(JSON.stringify({ ...res, output: undefined, summary }));
  if (!res.ok) process.exitCode = hook ? 2 : 1;
}
else if (res.ok) {
  console.log(summary);
  if (!hook && res.sinQa.length) console.log(`⚠ Sin QA: ${res.sinQa.join(', ')}`);
  if (!hook && res.sinEjecutar.length) console.log(`⚠ Ninguna prueba ejecuta: ${res.sinEjecutar.slice(0, 15).map(f => `${f.funcion} (${f.archivo}:${f.linea})`).join(', ')}${res.sinEjecutar.length > 15 ? ` y ${res.sinEjecutar.length - 15} más en MATRIZ.md` : ''}`);
  if (!hook && res.sinFlags.length) console.log(`⚠ Sin flags: ${res.sinFlags.join(', ')}`);
} else if (hook) {
  process.stderr.write(`${summary}\n${details}\nAlgo se rompió con el último cambio: arreglá el código, no la prueba. (Flags en qa/flags.json)\n`);
  process.exitCode = 2;
} else {
  console.error(`${summary}\n${details}`);
  process.exitCode = 1;
}
})();
