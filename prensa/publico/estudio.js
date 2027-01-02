'use strict'
;(()=>{
  const $=id=>document.getElementById(id)
  const {youtube,reloj,srt,csv,cambios,seguir,agrupar,ritmos,corte}=Informe
  const {t:T}=Textos
  const poner=(id,clave,datos)=>Textos.poner($(id),clave,datos)
  const libre=(id,texto='')=>Textos.libre($(id),texto)
  const canvas=$('vista'), ctx=canvas.getContext('2d',{alpha:false})
  let modo='archivo', equipo, sesion, fuente, reproductor
  const avisar=paso('Avisar',clave=>{
    $('aviso').hidden=!clave
    if(clave)poner('aviso',clave)
    else libre('aviso')
  })
  const solicitar=paso('Procesar en este equipo',async (ruta,body,headers={})=>{
    const r=await fetch('/'+ruta,{method:'POST',body,headers:{'X-Prensa':'1','Content-Type':'application/octet-stream',...headers},
      signal:AbortSignal.timeout(ruta==='texto'?120000:12000)})
    if(!r.ok){
      const {diagnostico:d}=await r.json()
      throw Error(d ? d.funcion+' · '+d.donde+' · '+d.tipo+' · '+d.motivo
        : 'No se pudo procesar '+ruta+' (HTTP '+r.status+').')
    }
    return r.json()
  })
  const elegir=paso('Elegir fuente',tipo=>{
    modo=tipo
    for(const b of $('modos').children)b.setAttribute('aria-pressed',String(b.dataset.tipo===tipo))
    $('archivo').hidden=tipo!=='archivo'
    $('youtube').hidden=tipo!=='youtube'
    poner('ayuda',{archivo:'aArchivo',youtube:'aYoutube',pantalla:'aPantalla',camara:'aCamara'}[tipo])
    poner('iniciar',['youtube','pantalla'].includes(tipo)?'compartir':'empezar')
    avisar('')
  })
  const mostrarEquipo=paso('Mostrar equipo',()=>{
    $('revision').replaceChildren()
    for(const [clave,datos] of [
      ['dPython',{v:equipo.python,cpu:equipo.cpu,ram:equipo.ram_gb}],['dLibre',{libre:equipo.libre_gb,disco:equipo.disco_gb}],
      ['dVoz',{v:equipo.voz?.modelo||T('pendiente')}],['dTexto',{v:equipo.texto?.modelo||T('lexico')}],
      ['dGestos',{v:T(equipo.versiones.mediapipe?'conMp':'sinMp')}],['dRostros',{v:T(equipo.edad?'conEdad':'sinEdad')}],
      ...equipo.codigos.map(([c,v])=>['c_'+c,{v}])]){
      const p=document.createElement('p')
      p.textContent=T(clave,datos)
      $('revision').append(p)
    }
  })
  const diagnosticar=paso('Comprobar equipo',async()=>{
    equipo=await (await fetch('/estado')).json()
    if(!window.AudioWorkletNode || !window.AudioContext || !equipo.puede_iniciar)
      throw Error('Revisá el equipo y abrí el enlace local en Chrome o Edge.')
    $('equipo').classList.toggle('ok',!!equipo.listo)
    poner('estado',!equipo.edad?'sinEdad':equipo.voz?'listo':'soloVoz')
    $('sinEdad').hidden=!!equipo.edad
    $('asr').checked=!!equipo.voz
    $('asr').disabled=!equipo.voz
    $('neural').disabled=!equipo.texto || !equipo.voz
    $('grabar').disabled=!window.MediaRecorder || !canvas.captureStream || !MediaRecorder.isTypeSupported('video/webm')
    $('opciones').disabled=$('iniciar').disabled=false
    mostrarEquipo()
    if(!equipo.voz)avisar('eSinVoz')
  })
  const dibujar=paso('Graficar volumen',voz=>{
    const g=$('grafico').getContext('2d'), v=voz.at(-1)
    g.clearRect(0,0,960,118)
    $('db').textContent=v && v.db>-100?v.db.toFixed(1):'—'
    $('hz').textContent=v?.hz?Math.round(v.hz):'—'
    for(const r of voz.slice(-60)){
      const h=Math.max(2,(60+r.db)*1.9)
      g.fillStyle=r.hz?'#175ed0':'#94aac3'
      g.fillRect(945-16*Math.round(v.inicio-r.inicio),118-h,11,h)
    }
  })
  const fila=paso('Mostrar fragmento',(grupo,s,t,texto,nota)=>{
    const div=document.createElement('div'), b=document.createElement('button'), txt=document.createElement('div')
    div.className='fila'
    b.textContent=reloj(t)
    b.disabled=s.activo||s.tipo!=='archivo'
    b.title=T(b.disabled?'desdeInicio':'escuchar')
    b.onclick=()=>revisar(s,t)
    txt.textContent=texto
    if(nota){
      const small=document.createElement('small')
      small.textContent=nota
      txt.append(small)
    }
    div.append(b,txt)
    $(grupo).append(div)
  })
  const revisar=paso('Escuchar fragmento',async(s,t)=>{
    if(!s.url || s.activo)return
    if(!reproductor){
      reproductor=document.createElement('video')
      reproductor.playsInline=true
      reproductor.src=s.url
      reproductor.onended=()=>{poner('estado','revisado')}
      reproductor.ontimeupdate=()=>{
        if(!reproductor||s!==sesion)return
        const tiempo=reproductor?.currentTime??0
        $('tiempo').textContent=reloj(tiempo)
        libre('sub',s.frases.find(f=>f.inicio<=tiempo && tiempo<f.fin)?.texto||T('revisando'))
        proteger(s,reproductor,[])
      }
    }
    if(!reproductor.paused && s.salto===t){
      reproductor.pause()
      poner('estado','revisionPausa')
      return
    }
    s.salto=t
    reproductor.currentTime=t
    await reproductor.play()
    poner('estado','reproduciendo')
  })
  const mostrarTexto=paso('Revisar transcripción',s=>{
    const q=$('buscar').value.trim().toLocaleLowerCase()
    libre('frases')
    poner('cantidad','frases',{n:s.frases.length})
    const {habitual,cambios:veloces}=ritmos(s.frases)
    const destacado=new Map(veloces.map(r=>[r.inicio,r.cambio]))
    if(habitual.length)poner('ritmo','ritmo',{r:habitual.map(h=>h.idioma.toUpperCase()+' '+h.ritmo).join(' / ')})
    else poner('ritmo','ritmoVacio')
    const lista=s.frases.filter(f=>f.texto.toLocaleLowerCase().includes(q))
    for(const f of lista.slice(-200)){
      const pol=f.polaridad
      const cambio=destacado.get(f.inicio)
      const nota=[f.idioma.toUpperCase(),pol?T(pol.clase)+' · '+(pol.metodo.startsWith('lexico')?T('cortoLexico'):'XLM-T'):T('sinIndicador'),
        ...(f.ritmo?[T('ppm',{n:f.ritmo})]:[]),
        ...(cambio?[T(cambio>0?'rapido':'lento',{n:Math.abs(cambio)})]:[])].join(' · ')
      fila('frases',s,f.inicio,f.texto,nota)
    }
    if(lista.length>200)$('frases').prepend(T('recorte'))
    if(!lista.length)poner('frases',q?'sinResultados':'sinFrases')
    if(!q && s.activo)$('frases').scrollTop=$('frases').scrollHeight
    for(const k of ['pares','palabras','muletillas','repetidas']){
      libre(k)
      for(const [t,n] of agrupar(s.frases,k)){
        if(k==='pares' && n<2)continue
        const chip=document.createElement('span')
        chip.textContent=t+' × '+n
        $(k).append(chip)
      }
      if(k!=='pares' && !$(k).childElementCount)poner(k,'sinCoincidencias')
    }
  })
  const mostrarPicos=paso('Mostrar cambios',s=>{
    libre('picos')
    const picos=cambios(s.voz)
    for(const r of picos) fila('picos',s,r.inicio,'+'+r.delta+' dB · '+Math.round(r.hz)+' Hz',
      s.frases.find(f=>f.inicio<=r.inicio && r.inicio<f.fin)?.texto)
    if(!picos.length)poner('picos',s.voz.length<6?'referencia':'sinSubidas')
  })

  // Solo el lienzo reducido de 16 × 9 llega al lienzo visible. Sin acceso a píxeles
  // sin proteger desde el grabador, incluso si la detección no responde.
  function proteger(s,video,caras){
    if(video.readyState<2 || !video.videoWidth)return
    $('vacio').hidden=true
    const w=canvas.width,h=canvas.height, escala=Math.min(w/video.videoWidth,h/video.videoHeight)
    const ancho=video.videoWidth*escala,alto=video.videoHeight*escala,x=(w-ancho)/2,y=(h-alto)/2
    s.mini.getContext('2d').drawImage(video,0,0,16,9)
    ctx.fillStyle='#0b1e3b'
    ctx.fillRect(0,0,w,h)
    ctx.filter='blur(20px)'
    ctx.drawImage(s.mini,x,y,ancho,alto)
    ctx.filter='none'
    ctx.lineWidth=4
    ctx.strokeStyle='#6de4d2'
    for(const cuerpo of (video===s.video?s.cuerpos:[])){
      for(const [a,b] of [[11,12],[11,13],[13,15],[12,14],[14,16],[11,23],[12,24],[23,24]]){
        if(!cuerpo[a]||!cuerpo[b])continue
        ctx.beginPath()
        ctx.moveTo(x+cuerpo[a][0]*ancho,y+cuerpo[a][1]*alto)
        ctx.lineTo(x+cuerpo[b][0]*ancho,y+cuerpo[b][1]*alto)
        ctx.stroke()
      }
    }
    for(const a of caras){
      const l=x+(a.x-.18*a.w)*ancho, top=y+(a.y-.2*a.h)*alto
      ctx.fillStyle='#112846'
      ctx.fillRect(l,top,a.w*1.36*ancho,a.h*1.4*alto)
      ctx.strokeStyle='#6de4d2'
      ctx.lineWidth=2
      ctx.strokeRect(l,top,a.w*1.36*ancho,a.h*1.4*alto)
      ctx.fillStyle='white'
      ctx.font='bold 17px sans-serif'
      ctx.fillText('#'+a.id,Math.max(3,l+4),Math.max(20,top+20))
    }
  }
  const detectar=paso('Revisar plano',async s=>{
    if(!s.activo||s.pausa||s.video.readyState<2||!s.video.videoWidth)return
    proteger(s,s.video,s.caras)
    if(s.ocupado||s.sinDetector||performance.now()-s.ultimo<500)return
    s.ocupado=true
    s.ultimo=performance.now()
    const t=+(s.stream?s.seg:s.video.currentTime).toFixed(2)
    try {
      const img=s.captura, escala=Math.min(1,512/Math.max(s.video.videoWidth,s.video.videoHeight))
      img.width=Math.max(32,Math.round(escala*s.video.videoWidth))
      img.height=Math.max(32,Math.round(escala*s.video.videoHeight))
      img.getContext('2d').drawImage(s.video,0,0,img.width,img.height)
      const jpeg=await new Promise(res=>img.toBlob(res,'image/jpeg',.85))
      if(!jpeg||!s.activo)return
      s.ultimoPlano=solicitar('caras',jpeg)
      const {caras,cuerpos,motor}=await s.ultimoPlano
      if(s!==sesion)return
      s.caras=seguir(s.caras,caras,t,s.numero)
      s.cuerpos=cuerpos
      s.numero=Math.max(s.numero,...s.caras.map(c=>c.id))
      s.planos.push({inicio:t,motor,cuerpos,caras:s.caras.map(({id,estado,gestos})=>({id,estado,gestos}))})
      if(caras.length)libre('caras',s.caras.map(c=>'#'+c.id+' · '+T(c.estado)).join(' / '))
      else poner('caras','sinCaras')
    } catch(e){
      flag(e,'Vista protegida')
      s.sinDetector=true
      s.faltantes.push({tipo:'detector',inicio:t})
      poner('caras','sinDetector')
    } finally {
      s.ocupado=false
    }
  })
  const encolar=paso('Preparar subtítulos',s=>{
    if(!s.bloques.length)return
    const muestras=s.bloques.reduce((n,x)=>n+x.length,0)
    const todo=new Float32Array(muestras)
    let offset=0
    for(const bloque of s.bloques){todo.set(bloque,offset);offset+=bloque.length}
    const inicio=s.seg-muestras/16000
    const n=s.activo?corte(todo):muestras
    const audio=todo.slice(0,n), hasta=inicio+n/16000
    s.bloques=n<muestras?[todo.slice(n)]:[]
    if(Informe.regular(s.tipo,s.cola)==='informar'){
      s.faltantes.push({tipo:'subtítulos demorados',inicio,fin:hasta})
      avisar('atraso')
      return
    }
    s.cola++
    if(s.activo && !s.pausa && Informe.regular(s.tipo,s.cola)==='esperar'){
      s.espera=true
      s.video.pause()
      s.ac.suspend()
      s.rec?.pause()
      $('pausar').disabled=true
      poner('estado','esperandoSub')
    }
    s.texto=s.texto.then(async()=>{
      try{
        const filas=await solicitar('texto',audio,{'X-Idioma':s.idioma,'X-Inicio':String(inicio),
          'X-Glosario':encodeURIComponent(s.glosario),'X-Modelo':s.neural?'1':'0'})
        s.frases.push(...filas)
        if(filas.length)libre('sub',filas.at(-1).texto)
        mostrarTexto(s)
      } catch(e){
        flag(e,'Transcripción')
        s.faltantes.push({tipo:'texto',inicio,fin:hasta})
        avisar('eTexto')
      } finally {
        s.cola--
        if(s.activo && s.espera && s.cola<2){
          s.espera=false
          $('pausar').disabled=false
          await s.ac.resume()
          await s.video.play()
          s.rec?.resume()
          poner('estado','analizando')
        }
      }
    })
  })
  const recibir=paso('Recibir audio',(s,x)=>{
    if(!x){s.vaciado();return}
    if(x.error==='Muestras.process' && s===sesion){
      s.vaciado()
      flag(new Error('Muestra no finita en '+x.donde),x.error)
      s.faltantes.push({tipo:'muestra inválida',inicio:s.seg})
      avisar('eMuestra')
      finalizar(s)
      return
    }
    if(!x.length || s!==sesion)return
    const inicio=s.seg
    s.seg+=x.length/16000
    $('tiempo').textContent=reloj(s.seg)
    if(s.asr){
      s.bloques.push(x)
      if(s.bloques.reduce((n,b)=>n+b.length,0)>=12*16000)encolar(s)
    }
    if(s.pendientes.size>=4){
      s.faltantes.push({tipo:'audio demorado',inicio})
      avisar('eDemora')
      return
    }
    const pedido=solicitar('voz',x).then(v=>{
      s.voz.push({inicio,...v})
      if(s.voz.length>1 && s.voz.at(-2).inicio>inicio)s.voz.sort((a,b)=>a.inicio-b.inicio)
      dibujar(s.voz)
      mostrarPicos(s)
    }).catch(e=>{
      flag(e,'Lectura de voz')
      s.faltantes.push({tipo:'voz',inicio})
      avisar('eVoz')
    }).finally(()=>s.pendientes.delete(pedido))
    s.pendientes.add(pedido)
  })
  const finalizar=paso('Finalizar captura',async s=>{
    if(!s?.activo)return
    s.activo=false
    clearInterval(s.timer)
    $('acciones').hidden=true
    poner('estado','completando')
    s.video.pause()
    s.stream?.getTracks().forEach(t=>t.stop())
    s.video.onerror=s.video.onended=null
    if(s.stream)s.video.srcObject=null
    if(s.rec?.state==='recording'){
      s.rec.stop()
      s.rec.stream.getTracks().forEach(t=>t.stop())
    }
    if(s.nodo){
      s.origen?.disconnect()
      if((s.pausa||s.espera) && s.ac.state==='suspended')await s.ac.resume()
      if(s.ac.state==='running'){
        s.nodo.port.postMessage('fin')
        await Promise.race([s.fin,new Promise(r=>setTimeout(r,1200))])
      }
      s.nodo.port.onmessage=null
      s.nodo.disconnect()
    }
    if(s.ac && s.ac.state!=='closed')await s.ac.close()
    if(s.bloques.length)encolar(s)
    if(s.ultimoPlano)await Promise.allSettled([s.ultimoPlano])
    await Promise.all([s.texto,...s.pendientes])
    mostrarPicos(s)
    mostrarTexto(s)
    if(s.voz.length && s.seg>1 && !s.voz.some(r=>r.db>-90))avisar('eSinSenal')
    $('srt').disabled=!s.frases.length
    $('csv').disabled=!s.voz.length
    $('json').disabled=!s.voz.length&&!s.planos.length
    $('iniciar').hidden=false
    $('opciones').disabled=false
    poner('estado',s.seg?'fin':'sinAudio',{t:reloj(s.seg)})
  })
  const iniciar=paso('Iniciar sesión',async()=>{
    if(modo==='archivo'&&!fuente)return avisar('eArchivo')
    if(modo==='youtube'){
      if(!youtube($('url').value,true))return avisar('eYoutube')
    }
    avisar(modo!=='archivo'&&$('asr').checked&&equipo.codigos.some(([c])=>c==='pesado')?'eVivo':'')
    if(reproductor){
      reproductor.ontimeupdate=reproductor.onended=null
      reproductor.pause()
    }
    reproductor=null
    if(sesion?.url)URL.revokeObjectURL(sesion.url)
    const s=sesion={activo:true,seg:0,pendientes:new Set(),bloques:[],voz:[],frases:[],planos:[],caras:[],cuerpos:[],
      cola:0,numero:0,ultimo:-1000,texto:Promise.resolve(),tipo:modo,asr:$('asr').checked,
      video:document.createElement('video'),mini:document.createElement('canvas'),captura:document.createElement('canvas'),
      idioma:$('idioma').value,glosario:$('glosario').value,neural:$('neural').checked,faltantes:[],partes:[]}
    s.mini.width=16
    s.mini.height=9
    s.fin=new Promise(resolve=>{s.vaciado=resolve})
    $('iniciar').hidden=$('opciones').disabled=$('webm').hidden=true
    $('json').disabled=$('csv').disabled=$('srt').disabled=true
    $('buscar').value=''
    poner('estado','conectando')
    $('vacio').hidden=false
    $('tiempo').textContent='00:00:00'
    poner('espera','escuchando')
    poner('pista','cadaSegundo')
    poner('sub',s.asr?'primeros':'desactivados')
    poner('metodo','polaridadDe',{m:s.neural?'XLM-T':T('lexico')})
    poner('caras','difuminada')
    ctx.clearRect(0,0,canvas.width,canvas.height)
    dibujar([])
    mostrarTexto(s)
    mostrarPicos(s)
    try{
      s.ac=new AudioContext()
      const activacion=s.ac.resume()
      if(modo!=='archivo'){
        const audio={echoCancellation:false,noiseSuppression:false,autoGainControl:false}
        s.stream=await (modo==='camara'?navigator.mediaDevices.getUserMedia({video:true,audio})
          :navigator.mediaDevices.getDisplayMedia({video:true,audio:true,preferCurrentTab:false}))
        if(!s.stream.getAudioTracks().some(t=>t.readyState==='live'))throw Error('sinAudio')
        const sinCamara=()=>{
          s.soloAudio=true
          $('vacio').hidden=false
          poner('caras','sinImagen')
          avisar('eCamara')
          s.faltantes.push({tipo:'cámara',inicio:s.seg})
        }
        if(modo==='camara' && !s.stream.getVideoTracks().some(t=>t.readyState==='live'))sinCamara()
        if(!s.soloAudio)s.video.srcObject=s.stream
        s.video.muted=true
        s.stream.getTracks().forEach(t=>t.onended=()=>{
          if(s.tipo==='camara' && t.kind==='video' && s.stream.active)sinCamara()
          else finalizar(s)
        })
      }else{
        s.url=URL.createObjectURL(fuente)
        s.video.src=s.url
      }
      await activacion
      await s.ac.audioWorklet.addModule('/audio.js')
      s.video.playsInline=true
      s.origen=s.stream?s.ac.createMediaStreamSource(s.stream):s.ac.createMediaElementSource(s.video)
      s.nodo=new AudioWorkletNode(s.ac,'muestras')
      s.nodo.port.onmessage=e=>recibir(s,e.data)
      s.origen.connect(s.nodo)
      s.nodo.connect(s.ac.destination)
      if(!s.stream)s.origen.connect(s.ac.destination)
      s.video.onended=()=>{if(!s.soloAudio)finalizar(s)}
      if(!s.soloAudio)await s.video.play()
      if(!s.activo)return
      s.video.onerror=()=>{avisar('eInterrumpida');finalizar(s)}
      if($('grabar').checked&&s.video.videoWidth){
        s.rec=new MediaRecorder(canvas.captureStream(10),{mimeType:'video/webm'})
        s.rec.ondataavailable=e=>{if(e.data.size)s.partes.push(e.data)}
        s.rec.onstop=()=>{if(s===sesion)$('webm').hidden=!s.partes.length}
        s.rec.start(2000)
      }
      poner('estado','analizando')
      $('acciones').hidden=false
      $('pausar').hidden=!!s.stream
      $('pausar').disabled=false
      poner('pausar','pausar')
      s.timer=setInterval(()=>{if(!s.soloAudio)detectar(s)},100)
    }catch(e){
      console.warn('Etapa de captura', e.name, s.video.readyState, s.ac?.state, s.stream?.active)
      flag(new Error(e.name),'Conectar fuente')
      await finalizar(s)
      avisar(e.message==='sinAudio'?'eCompartir':e.name==='NotAllowedError'?'ePermiso':'eFuente')
    }
  })
  const descargar=paso('Descargar informe',ext=>{
    const s=sesion
    const informe={version:'prensa-2',pantalla:Textos.actual(),tipo:s.tipo,idioma:s.idioma,glosario:s.glosario,
      modelos:{voz:s.asr?equipo.voz:null,edad:equipo.edad,texto:s.neural?equipo.texto:'lexico-v2'},
      versiones:equipo.versiones,python:equipo.python,frecuencia:16000,entradaHz:s.ac.sampleRate,
      configuracion:{bloque_s:'9,5 a 12, cortado en una pausa',beam_size:1,vad:true,precision:'int8',referencia_s:30,minimo_s:5,
        umbral_db:6,alternativa:'3 dB y 30% de tono',proteccion:'vista completa y máscaras'},
      voz:s.voz,cambios:cambios(s.voz),ritmo:ritmos(s.frases),frases:s.frases,planos:s.planos,faltantes:s.faltantes,
      advertencia:'Medidas de la mezcla. Sin identificación de personas, diagnóstico ni determinación de edad.'}
    const blob=ext==='webm'?new Blob(s.partes,{type:'video/webm'}):
      new Blob([ext==='json'?JSON.stringify(informe,null,2):ext==='csv'?csv(s.voz):srt(s.frases)],
        {type:({json:'application/json',csv:'text/csv',srt:'text/plain'})[ext]+';charset=utf-8'})
    const a=document.createElement('a')
    a.href=URL.createObjectURL(blob)
    a.download='prensa.'+ext
    a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  })
  $('modos').onclick=e=>{if(e.target.dataset.tipo)elegir(e.target.dataset.tipo)}
  $('file').onchange=()=>{
    fuente=$('file').files[0]
    if(fuente)libre('nombre',fuente.name)
    else poner('nombre','elegir')
    avisar('')
  }
  $('abrir').onclick=()=>{
    const url=youtube($('url').value,true)
    if(!url)return avisar('eYoutube')
    window.open(url,'_blank','noopener,noreferrer')
    avisar('')
  }
  $('equipo').onclick=()=>$('detalle').showModal()
  $('iniciar').onclick=iniciar
  $('parar').onclick=()=>finalizar(sesion)
  $('pausar').onclick=paso('Pausar archivo',async()=>{
    const s=sesion
    s.pausa=!s.pausa
    if(s.pausa){s.video.pause();await s.ac.suspend();s.rec?.pause()}
    else{await s.ac.resume();await s.video.play();s.rec?.resume()}
    poner('pausar',s.pausa?'continuar':'pausar')
    poner('estado',s.pausa?'enPausa':'analizando')
  })
  $('buscar').oninput=()=>{if(sesion)mostrarTexto(sesion)}
  const hablar=paso('Mostrar en otro idioma',(lang,guardar)=>{
    Textos.cambiar(lang,document)
    $('pantalla').value=lang
    if(guardar)try{localStorage.setItem('pantalla',lang)}catch(e){flag(e,'Recordar idioma')}
    if(equipo)mostrarEquipo()
    if(sesion){mostrarTexto(sesion);mostrarPicos(sesion)}
  })
  $('pantalla').onchange=()=>hablar($('pantalla').value,true)
  let guardado=null
  try{guardado=localStorage.getItem('pantalla')}catch(e){flag(e,'Leer idioma')}
  poner('cantidad','frases',{n:0})
  hablar(Textos.inicial(guardado,navigator.language))
  for(const ext of ['json','srt','csv','webm'])$(ext).onclick=()=>descargar(ext)
  window.addEventListener('pagehide',()=>sesion?.stream?.getTracks().forEach(t=>t.stop()))
  diagnosticar().catch(()=>avisar('eEquipo'))
})()
