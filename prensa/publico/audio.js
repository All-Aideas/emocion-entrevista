// AudioWorklet. Se procesa en el reloj de la fuente, aun si la pestaña pasa al fondo.
// El hilo de audio no tiene DOM. Se envía un único aviso al hilo de la interfaz.
function flag(nodo,err){
  nodo.fin=true
  const donde=String(err.stack).match(/audio\.js:\d+/)?.[0] || 'audio.js'
  nodo.port.postMessage({error:'Muestras.process',donde})
  return false
}
class Muestras extends AudioWorkletProcessor {
  constructor(){
    super()
    this.fase=0
    this.total=0
    this.n=0
    this.bloque=new Float32Array(16000)
    this.i=0
    this.fin=false
    this.port.onmessage=()=>{
      this.fin=true
      if(this.i) this.port.postMessage(this.bloque.slice(0,this.i))
      this.port.postMessage(null)
    }
  }
  process([canales]){
    if(this.fin) return false
    if(!canales?.length) return true
    for(let j=0;j<canales[0].length;j++){
      let x=0
      for(const c of canales) x+=c[j]/canales.length
      if(!Number.isFinite(x))return flag(this,new RangeError('Muestra inválida'))
      this.total+=x
      this.n++
      this.fase+=16000
      if(this.fase>=sampleRate){
        this.fase-=sampleRate
        this.bloque[this.i++]=Math.min(1,Math.max(-1,this.total/this.n))
        this.n=this.total=0
        if(this.i===16000){
          this.port.postMessage(this.bloque,[this.bloque.buffer])
          this.bloque=new Float32Array(16000)
          this.i=0
        }
      }
    }
    return true
  }
}
registerProcessor('muestras',Muestras)
