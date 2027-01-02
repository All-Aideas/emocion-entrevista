// @funcion Cierre de la iteración
// @criterio Bloquea código huérfano, sin señales, pruebas perdidas y registros incompletos o repetidos
// @riesgo alto
// @archivos scripts/qa.js
'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const caso = [
  '// @funcion Leer', '// @criterio Lee un registro', '// @riesgo alto', '// @archivos leer.js',
  "const test = require('node:test');",
  "test('lee', () => require('node:assert/strict').equal(require('../leer')(), 1));"
].join('\n');
function repo(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'control-qa-'));
  t.after(() => fs.rmSync(dir, {recursive:true,force:true}));
  const ruta = f => path.join(dir, f);
  const poner = (f,s) => fs.writeFileSync(ruta(f), s);
  for (const d of ['tests','scripts']) fs.mkdirSync(ruta(d));
  for (const f of ['qa.js','cobertura.js']) fs.copyFileSync(path.join(__dirname,'../scripts',f), ruta('scripts/'+f));
  poner('tests/leer.test.js', caso);
  poner('leer.js',"const paso=(n,f)=>f; module.exports=paso('Leer',()=>1)");
  const correr = (ok=false) => {
    const r = spawnSync(process.execPath,['scripts/qa.js','--json'],{cwd:dir,encoding:'utf8',timeout:15000});
    const j=JSON.parse(r.stdout);
    assert.equal(j.ok,ok,JSON.stringify(j.failures));
    assert.equal(r.status,ok ? 0 : 1);
    return j;
  };
  return { ruta, poner, correr };
}
test('acepta el caso válido y conserva el registro si desaparece la prueba',t=>{
  const {ruta,correr}=repo(t);
  assert.equal(correr(true).pass,1);
  fs.unlinkSync(ruta('tests/leer.test.js'));
  assert.match(JSON.stringify(correr().failures),/perdió la funcionalidad/);
});
test('falta responsable y falta señal de error',t=>{
  const {poner,correr}=repo(t);
  poner('nuevo.js','module.exports=3');
  const j=correr();
  assert.deepEqual(j.sinQa,['nuevo.js']);
  assert.deepEqual(j.sinFlags,['nuevo.js']);
});
test('un comentario no reemplaza el registro de un paso',t=>{
  const {poner,correr}=repo(t);
  poner('leer.js','// paso("Leer")\nmodule.exports=()=>1');
  assert.deepEqual(correr().sinFlags,['leer.js']);
});
test('dos archivos no pueden registrar el mismo nombre',t=>{
  const {poner,correr,ruta}=repo(t);
  poner('tests/dos.test.js',caso);
  assert.match(JSON.stringify(correr().failures),/duplicad/i);
  assert.equal(fs.existsSync(ruta('tests/funciones.json')),false);
});
test('no acepta metadatos incompletos o vacíos',t=>{
  const {poner,correr}=repo(t);
  poner('tests/leer.test.js',caso.replace('Lee un registro',''));
  assert.match(JSON.stringify(correr().failures),/criterio/);
});
test('un registro dañado no se regenera en silencio',t=>{
  const {poner,correr,ruta}=repo(t);
  poner('tests/funciones.json','{');
  assert.match(JSON.stringify(correr().failures),/funciones.json/);
  assert.equal(fs.readFileSync(ruta('tests/funciones.json'),'utf8'),'{');
});
test('falla si el archivo declarado no existe',t=>{
  const {poner,correr}=repo(t);
  poner('tests/leer.test.js',caso.replace('leer.js','leer.js, perdido.js'));
  assert.match(JSON.stringify(correr().failures),/perdido.js/);
});
