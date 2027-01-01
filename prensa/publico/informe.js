'use strict'
;(function(root) {
  const {paso} = typeof module === 'object' ? require('../../src/flags') : root
  const youtube = paso('Validar enlace', (entrada, formulario=false) => {
    let url
    try { url=new URL(entrada) } catch {
      if(formulario)return null
      throw Error('Revisá la dirección de YouTube.')
    }
    const {hostname:h,pathname:p} = url
    const largo=['youtube.com','www.youtube.com','m.youtube.com'].includes(h)
    const id=h==='youtu.be' ? p.slice(1) : largo && (p==='/watch'
      ? url.searchParams.get('v') : p.match(/^\/(?:live|shorts|embed)\/([\w-]+)\/?$/)?.[1])
    if (url.protocol!=='https:' || url.username || url.password || url.port || !/^[\w-]{11}$/.test(id||'')){
      if(formulario)return null
      throw Error('Pegá un enlace HTTPS de YouTube con un video válido.')
    }
    return 'https://www.youtube.com/watch?v='+id
  })
  const reloj = (t,ms=false)=>{
    const n=Math.round(t*1000)
    const dos=v=>String(Math.floor(v)).padStart(2,'0')
    return dos(n/3600000)+':'+dos(n/60000%60)+':'+dos(n/1000%60)+(ms?','+String(n%1000).padStart(3,'0'):'')
  }
  const srt = paso('Subtítulos', frases=>frases.map((r,i)=>[
    i+1,reloj(r.inicio,true)+' --> '+reloj(r.fin,true),
    r.texto.replace(/[<>]/g,'').replace(/\s+/g,' ').trim(),'\n'
  ].join('\n')).join(''))
  const csv = paso('Medidas CSV',voz=>['inicio_s,rms_dbfs,f0_hz,duracion_s,marcos_periodicos',
    ...voz.map(r=>[r.inicio,r.db,r.hz,r.segundos,r.periodicos].join(','))].join('\r\n'))
  const mediana = valores=>{
    const a=[...valores].sort((a,b)=>a-b), m=Math.floor(a.length/2)
    return a.length%2?a[m]:(a[m-1]+a[m])/2
  }
  const cambios = paso('Comparar voz', voz=>{
    const picos=[], base=[]
    for (const v of voz) {
      if(!v.hz || v.db<=-55) continue
      while(base.length && base[0].inicio<v.inicio-30) base.shift()
      if(base.length>=5){
        const delta=+(v.db-mediana(base.map(r=>r.db))).toFixed(1)
        const tono=Math.round(100*(v.hz/mediana(base.map(r=>r.hz))-1))
        if(delta>=6 || (tono>=30 && delta>=3)) picos.push({...v,delta,tono})
      }
      base.push(v)
    }
    return picos.sort((a,b)=>b.delta-a.delta || b.tono-a.tono)
      .filter((r,i,a)=>!a.slice(0,i).some(x=>Math.abs(x.inicio-r.inicio)<4)).slice(0,8)
  })
  const seguir=paso('Numerar planos',(prev,caras,t,ultimo)=>{
    const disponibles=prev.filter(a=>t>=a.t && t-a.t<1.6)
    return caras.map(c=>{
      const dist=a=>Math.hypot(a.x+a.w/2-c.x-c.w/2,a.y+a.h/2-c.y-c.h/2)
      disponibles.sort((a,b)=>dist(a)-dist(b))
      const id=disponibles.length && dist(disponibles[0])<Math.max(.07,c.w*.7)
        ?disponibles.shift().id:++ultimo
      return {...c,t,id}
    })
  })
  const agrupar=paso('Términos', (frases,tipo)=>{
    const conteo=new Map()
    for(const f of frases) for(const [t,n] of Object.entries(f.resumen[tipo]||{})){
      const clave=t+' · '+f.idioma
      conteo.set(clave,(conteo.get(clave)||0)+n)
    }
    return [...conteo].sort((a,b)=>b[1]-a[1]).slice(0,10)
  })
  const regular=paso('Control de demora',(tipo,cola)=>{
    if(tipo==='archivo' && cola>=2)return 'esperar'
    return cola>=3?'informar':'seguir'
  })
  const api={youtube,reloj,srt,csv,cambios,seguir,agrupar,regular}
  if(typeof module==='object') module.exports=api
  else root.Informe=api
})(globalThis)
