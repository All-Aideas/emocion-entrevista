'use strict';
// @funcion El QA ve las funciones sin probar
// @criterio Avisa si ninguna prueba ejecuta una función y no acepta un flag escrito como texto; no marca lo que está bien
// @riesgo alto
// @archivos scripts/
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const raiz = path.join(__dirname, '..');
// Cada caso corre el QA de verdad en un proyecto chico y temporal.
function correr(codigo, prueba, config) {
  const d = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'qa-casos-')));
  try {
    for (const c of ['scripts', 'src', 'tests']) fs.mkdirSync(path.join(d, c));
    for (const f of ['qa.js', 'cobertura.js']) fs.copyFileSync(path.join(raiz, 'scripts', f), path.join(d, 'scripts', f));
    fs.writeFileSync(path.join(d, 'src', 'flags.js'), 'exports.paso = (nombre, fn) => fn;\n');
    fs.writeFileSync(path.join(d, 'src', 'demo.js'), `const { paso } = require('./flags');\n${codigo}`);
    if (config) fs.writeFileSync(path.join(d, 'qa.config.json'), JSON.stringify(config));
    fs.writeFileSync(path.join(d, 'tests', 'demo.test.js'), `// @funcion Demo\n// @criterio da el resultado\n// @riesgo bajo\n// @archivos src/demo.js\nconst { test } = require('node:test');\nconst assert = require('node:assert/strict');\nconst d = require('../src/demo');\ntest('demo', () => { ${prueba} });\n`);
    const env = { ...process.env };
    for (const k of ['NODE_TEST_CONTEXT', 'NODE_V8_COVERAGE']) delete env[k];
    const r = spawnSync(process.execPath, ['scripts/qa.js', '--json'], { cwd: d, encoding: 'utf8', env });
    return JSON.parse(r.stdout);
  } finally { fs.rmSync(d, { recursive: true, force: true }); }
}
const A = "exports.A = paso('A', () => 1);\n";
const B = "exports.B = paso('B', () => 2);\n";
const nombres = r => r.sinEjecutar.map(f => f.funcion);

test('lo que está bien no da aviso', () => {
  const r = correr(A + B, 'assert.equal(d.A(), 1); assert.equal(d.B(), 2);');
  assert.equal(r.ok, true, JSON.stringify(r.failures));
  assert.deepEqual(nombres(r), []);
});
test('una función que ninguna prueba ejecuta se ve, con o sin flag', () => {
  assert.deepEqual(nombres(correr(A + B, 'assert.equal(d.A(), 1);')), ['B']);
  assert.deepEqual(nombres(correr(`${A}function B() { return 2; }\nexports.B = B;\n`, 'assert.equal(d.A(), 1);')), ['B']);
});
test('con "estricto" eso frena', () => {
  const r = correr(A + B, 'assert.equal(d.A(), 1);', { estricto: true });
  assert.equal(r.ok, false);
  assert.match(r.failures[0].name, /Ninguna prueba ejecuta B/);
});
test('un flag escrito como texto no vale', () => {
  const r = correr('exports.A = () => "flag(";\n', "assert.equal(d.A(), 'flag(');");
  assert.equal(r.ok, false);
  assert.deepEqual(r.sinFlags, ['src/demo.js']);
});
test('ejecutarse no alcanza: un resultado malo falla', () => {
  assert.equal(correr("exports.A = paso('A', () => 9);\n", 'assert.equal(d.A(), 1);').ok, false);
});
