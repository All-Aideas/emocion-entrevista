// @funcion Textos de la pantalla en tres idiomas
// @criterio Español, inglés y portugués tienen las mismas claves y variables, nada queda vacío y todo lo que usa la página existe
// @riesgo alto
// @archivos prensa/publico/textos.js, prensa/publico/index.html, prensa/publico/estudio.js
const {test}=require('node:test')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const {idiomas,inicial,t}=require('../prensa/publico/textos.js')
const leer=f=>fs.readFileSync(path.join(__dirname,'../prensa',f),'utf8')
const variables=s=>(s.match(/\{\w+\}/g)||[]).sort()
test('mismas claves y mismas variables',()=>{
  for(const lang of ['en','pt']){
    assert.deepEqual(Object.keys(idiomas[lang]).sort(),Object.keys(idiomas.es).sort())
    for(const [k,v] of Object.entries(idiomas[lang])){
      assert.ok(v.trim(),lang+' '+k)
      assert.deepEqual(variables(v),variables(idiomas.es[k]),lang+' '+k)
    }
  }
})
test('la página arranca con el texto en español de cada clave',()=>{
  const html=leer('publico/index.html')
  const marcas=[...html.matchAll(/data-t="([^"]+)"[^>]*>([^<]*)</g)]
  assert.ok(marcas.length>50)
  for(const [,k,texto] of marcas)assert.equal(texto,idiomas.es[k],k)
  for(const [,k] of html.matchAll(/data-t[pa]="([^"]+)"/g))assert.ok(idiomas.es[k],k)
})
test('cada clave que usa el código existe, también los avisos de Python',()=>{
  const js=leer('publico/estudio.js')
  const usadas=[...js.matchAll(/(?:avisar|T)\('([^']+)'/g),...js.matchAll(/poner\('\w+','([^']+)'/g)].map(m=>m[1])
  assert.ok(usadas.length>30)
  for(const k of usadas)assert.ok(idiomas.es[k],k)
  const codigos=[...leer('equipo.py').matchAll(/avisar\("(\w+)"/g)].map(m=>m[1])
  assert.ok(codigos.length>=7)
  for(const c of codigos)assert.ok(idiomas.es['c_'+c],c)
  for(const m of leer('caras.py').matchAll(/"(sin estimar|incierto|posible menor|protegido)"/g))assert.ok(idiomas.en[m[1]])
})
test('idioma inicial',()=>{
  assert.equal(inicial(null,'es-AR'),'es')
  assert.equal(inicial(null,'pt-BR'),'pt')
  assert.equal(inicial(null,'en-US'),'en')
  assert.equal(inicial(null,'ja'),'en')
  assert.equal(inicial('pt','en-US'),'pt')
  assert.equal(inicial('xx','es'),'es')
  assert.throws(()=>t('no existe'))
})
