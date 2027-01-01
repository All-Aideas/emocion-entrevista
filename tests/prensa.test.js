// @funcion Informe de prensa y captura
// @criterio Solo admite enlaces de YouTube válidos, SRT limpio, picos relativos, identidades temporales y exportación auditable
// @riesgo alto
// @archivos prensa/publico/informe.js, prensa/publico/estudio.js, prensa/publico/audio.js
const {test} = require("node:test")
const assert = require("node:assert/strict")
const {youtube, srt, cambios, seguir, agrupar, csv} = require("../prensa/publico/informe.js")
test("regula el archivo y conserva el directo",()=>{
  const {regular}=require("../prensa/publico/informe.js")
  assert.equal(regular("archivo",2),"esperar")
  assert.equal(regular("archivo",1),"seguir")
  assert.equal(regular("pantalla",2),"seguir")
  assert.equal(regular("camara",3),"informar")
})
test("YouTube sin inyectar enlaces ni conservar parámetros",()=>{
  const ok="https://www.youtube.com/watch?v=abcdefghijk"
  for(const url of [ok+"&t=4","https://youtu.be/abcdefghijk","https://youtube.com/live/abcdefghijk"])assert.equal(youtube(url),ok)
  for(const url of ["javascript:alert(1)","https://youtube.com.evil/live/abcdefghijk","http://localhost","https://youtu.be/abc"])assert.throws(()=>youtube(url))
})
test("SRT y CSV",()=>{
  assert.equal(srt([]),"")
  const t=srt([{inicio:59.9999,fin:61.2,texto:"<b> hola\nmundo"}])
  assert.match(t,/00:01:00,000 --> 00:01:01,200/)
  assert.ok(!t.includes("<b>") && t.includes("hola mundo"))
  assert.match(csv([{inicio:1,db:-20,hz:null}]),/1,-20,/)
})
test("subidas sin contar ruido, sin comparar a otra pista",()=>{
  let a=Array.from({length:6},(_,i)=>({inicio:i,db:-30,hz:120}))
  assert.deepEqual(cambios(a),[])
  assert.deepEqual(cambios([{inicio:1,db:-5,hz:320}]),[])
  const p=cambios([...a,{inicio:6,db:-10,hz:180},{inicio:7,db:-1,hz:null}])
  assert.equal(p.length,1)
  assert.equal(p[0].inicio,6)
  assert.equal(p[0].delta,20)
})
test("números por proximidad, sin reutilizar al perder el plano",()=>{
  const caja={x:.3,y:.25,w:.1,h:.1}
  const a=seguir([], [caja], 1,0)
  assert.equal(a[0].id,1)
  const b=seguir(a,[{...caja,x:.31},{...caja,x:.75}],2,1)
  assert.deepEqual(b.map(x=>x.id),[1,2])
  assert.equal(seguir(b,[caja],6,3)[0].id,4)
  assert.deepEqual(seguir(b,[],3,2),[])
})
test("cuenta por idioma sin mezclar",()=>{
  const f=idioma=>({idioma,resumen:{palabras:{agua:1}}})
  assert.deepEqual(agrupar([f("es"),f("es"),f("pt")],"palabras"),[["agua · es",2],["agua · pt",1]])
})
