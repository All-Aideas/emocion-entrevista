'use strict';
// Pruebas base del proyecto (no son de una función: por eso no llevan @funcion).
// Cada función de SPEC.md tiene su propio archivo acá. Ejemplo, tests/login.test.js:
//   (arroba)funcion Login · (arroba)criterio … · (arroba)riesgo alto · (arroba)archivos src/login.js
// El formato exacto está arriba de scripts/qa.js.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { paso, recorrido, whereFromStack } = require('../src/flags');

const root = path.join(__dirname, '..');

test('el proyecto tiene sus reglas y docs', () => {
  for (const f of ['CLAUDE.md', 'AGENTS.md', 'README.md', 'STATUS.md', 'MEMORY.md', 'BITACORA.md', 'SPEC.md']) {
    assert.ok(fs.existsSync(path.join(root, f)), `falta ${f}`);
  }
});

test('las flags dicen en qué línea fue el error', () => {
  assert.match(whereFromStack(new Error('prueba').stack), /^tests\/proyecto\.test\.js:\d+:\d+$/);
});

test('las flags muestran hasta dónde llegó y dónde se rompió', async () => {
  const leer = paso('Leer datos', () => 1);
  const guardar = paso('Guardar', async () => { throw new Error('disco lleno'); });
  const todo = paso('Proceso', async () => { leer(); await guardar(); });
  await assert.rejects(todo(), /disco lleno/, 'el error no se tapa');
  assert.match(recorrido(), /↳ Proceso.*\n {2}✓ Leer datos.*\n.*✗ Guardar.*disco lleno @ tests\/proyecto\.test\.js:\d+/);
});
