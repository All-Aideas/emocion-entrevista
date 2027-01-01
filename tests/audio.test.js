// @funcion Remuestreo de audio en segundo plano
// @criterio Promedia canales, vacía el último bloque y marca una entrada inválida sin filtrar muestras
// @riesgo alto
// @archivos prensa/publico/audio.js
const {test}=require('node:test')
const assert=require('node:assert/strict')
const vm=require('node:vm')
const fs=require('node:fs')
function simular(){
  let nodo
  const mensajes=[]
  vm.runInNewContext(fs.readFileSync(require.resolve('../prensa/publico/audio.js'),'utf8'),{
    sampleRate:48000,
    AudioWorkletProcessor:class {constructor(){this.port={postMessage:m=>mensajes.push(m)}}},
    registerProcessor:(n,Clase)=>{assert.equal(n,'muestras');nodo=new Clase()}
  },{filename:'audio.js'})
  return {nodo,mensajes}
}
test('estéreo a mono y último bloque antes del cierre',()=>{
  const {nodo,mensajes}=simular()
  assert.equal(nodo.process([[[1,1,1],[0,0,0]]]),true)
  nodo.port.onmessage()
  assert.deepEqual(Array.from(mensajes[0]),[0.5])
  assert.equal(mensajes[1],null)
  assert.equal(nodo.process([]),false)
})
test('sin canales espera mientras la fuente esté activa',()=>{
  const {nodo,mensajes}=simular()
  assert.equal(nodo.process([[]]),true)
  assert.equal(mensajes.length,0)
})
test('interrumpe el bloque con datos no finitos y da ubicación sin muestras',()=>{
  const {nodo,mensajes}=simular()
  assert.equal(nodo.process([[[.13827,NaN,1]]]),false)
  assert.equal(mensajes[0].error,'Muestras.process')
  assert.match(mensajes[0].donde,/audio.js:\d+/)
  assert.doesNotMatch(JSON.stringify(mensajes),/13827/)
})
