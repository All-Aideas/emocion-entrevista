// @funcion Ritmo y cortes de bloque
// @criterio El ritmo se compara con la mediana del mismo idioma y el audio se corta en la pausa, sin perder ni repetir muestras
// @riesgo alto
// @archivos prensa/publico/informe.js
const {test}=require('node:test')
const assert=require('node:assert/strict')
const {ritmos,corte}=require('../prensa/publico/informe.js')
const f=(inicio,ritmo,idioma='es')=>({inicio,ritmo,idioma})
test('un idioma más veloz no marca al otro',()=>{
  const r=ritmos([f(0,150),f(5,150),f(9,152),f(14,148),f(20,210),f(25,90,'de'),f(30,92,'de'),f(35,91,'de'),f(40,89,'de')])
  assert.deepEqual(r.habitual,[{idioma:'es',ritmo:150,frases:5},{idioma:'de',ritmo:91,frases:4}])
  assert.deepEqual(r.cambios,[{inicio:20,idioma:'es',ritmo:210,cambio:40}])
})
test('pocas frases o sin medida no comparan',()=>{
  assert.deepEqual(ritmos([f(0,150),f(3,300),f(5,null)]),{habitual:[],cambios:[]})
  assert.deepEqual(ritmos([]),{habitual:[],cambios:[]})
})
test('corta en la pausa de los últimos segundos',()=>{
  const x=new Float32Array(12*16000).fill(.3)
  x.fill(0,10.8*16000,11.2*16000)
  const n=corte(x)
  assert.ok(n>=10.8*16000&&n<=11.2*16000,String(n/16000))
})
test('sin pausa o demasiado corto usa todo el bloque',()=>{
  assert.equal(corte(new Float32Array(12*16000).fill(.3)),12*16000)
  assert.equal(corte(new Float32Array(8000)),8000)
})
