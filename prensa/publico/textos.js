'use strict'
// Textos de la pantalla. Cada clave existe en los tres idiomas. tests/textos.test.js lo controla.
;(function(root) {
  const {paso} = typeof module === 'object' ? require('../../src/flags') : root
  const es={
    titulo:'Emoción entrevista · Modo prensa',marca:'Emoción entrevista',ceja:'MODO PRENSA',h1:'Revisión de audio y video',
    equipo:'Mi equipo',pantalla:'Idioma de la pantalla',cerrar:'Cerrar',
    comprobando:'Comprobando el equipo…',listo:'Listo para analizar',soloVoz:'Solo análisis acústico y visual',
    fuente:'Fuente',ingreso:'Elegí cómo ingresar el material',mArchivo:'Archivo',mYoutube:'YouTube',mPantalla:'Pestaña',mCamara:'Cámara',
    elegir:'Elegí un video o audio',arrastrar:'O arrastralo acá · MP4, WebM, MP3 o WAV',enlace:'Enlace de YouTube',abrir:'Abrir',
    aArchivo:'El archivo se analiza a medida que se reproduce.',
    aYoutube:'Abrí el enlace, volvé acá y elegí esa pestaña con «Compartir audio» activado.',
    aPantalla:'Elegí la pestaña que está reproduciendo el video y activá «Compartir audio».',
    aCamara:'El navegador te va a pedir permiso para usar cámara y micrófono.',
    idiomaAudio:'Idioma del audio',auto:'Automático',opciones:'Subtítulos, glosario y video',asr:'Generar subtítulos',
    glosario:'Nombres y términos para la transcripción',comas:'Separados por comas',neural:'Usar XLM-T para el texto',
    grabar:'Guardar vista protegida sin sonido',memoria:'El video WebM ocupa memoria hasta que lo descargues. Usalo en recortes cortos.',
    empezar:'Empezar análisis',compartir:'Compartir pestaña y analizar',pausar:'Pausar',continuar:'Continuar',finalizar:'Finalizar',
    lienzo:'Video protegido en este equipo',protegida:'Vista protegida',local:'El análisis se procesa en tu equipo.',difuminada:'Imagen difuminada',
    subVacio:'Acá vas a ver los subtítulos a medida que avance el audio.',
    senal:'Señal de voz',ultimos:'Últimos 60 s',volumen:'Volumen RMS',tono:'Tono fundamental',grafico:'Volumen por segundo, de menos 60 a 0 dBFS',
    senalNota:'Se mide el audio completo. El ruido, la distancia al micrófono y los cambios de hablante pueden alterar ambos valores.',
    cambios:'Cambios de voz',cambiosNota:'Subidas frente a la mediana de los últimos 30 segundos con señal periódica. No indican nerviosismo por sí solas.',
    referencia:'Se necesitan al menos 5 segundos de referencia.',sinSubidas:'Sin subidas destacadas con referencia suficiente.',
    temas:'Palabras y temas',esperando:'Esperando texto.',muletillas:'Posibles muletillas',repeticiones:'Repeticiones seguidas',sinCoincidencias:'Sin coincidencias.',
    transcripcion:'Transcripción',frases:'{n} frases',polaridad:'La polaridad describe palabras, no a la persona.',
    polaridadDe:'Polaridad del texto · {m}. Revisá en contexto.',lexico:'Léxico breve por idioma',
    ritmoVacio:'El ritmo habitual aparece después de 4 frases medidas.',
    ritmo:'Ritmo habitual · {r} palabras por minuto. Se compara solo dentro del mismo idioma.',
    ppm:'{n} palabras/min',rapido:'{n} % más rápido que lo habitual',lento:'{n} % más lento que lo habitual',
    buscarEn:'Buscar en la transcripción',buscar:'Buscar una frase o un tema',
    frasesVacio:'Cuando termines un archivo, tocá un tiempo para volver a escucharlo.',
    sinResultados:'No hay coincidencias.',sinFrases:'Todavía no hay frases.',recorte:'Últimos 200 resultados. Descargá el informe para ver todos.',
    pos:'Positiva',neg:'Negativa',neu:'Neutra',cortoLexico:'Léxico',sinIndicador:'Sin indicador textual',
    descargar:'Descargar resultados',personales:'El texto puede incluir datos personales. Revisalo antes de compartirlo.',
    json:'Informe JSON',csv:'Voz CSV',srt:'Subtítulos SRT',webm:'Video WebM',
    pie:'Solo se protege esta vista. La fuente original y su emisión siguen intactas. Los números de cara identifican posiciones temporales en un plano. No identifican personas ni vinculan una cara con una voz.',
    menores:'Los avisos de posible minoría son orientativos. La imagen completa permanece difuminada, incluso sin detector.',
    dPython:'Python {v} · {cpu} procesadores lógicos · {ram} GB de RAM',dLibre:'{libre} GB de RAM disponible · {disco} GB de disco libre',
    dVoz:'Subtítulos · {v}',pendiente:'Modelo pendiente',dTexto:'Texto · {v}',dGestos:'Gestos y postura · {v}',
    conMp:'MediaPipe instalado',sinMp:'MediaPipe opcional sin instalar',dRostros:'Rostros · Detector frontal local · {v}',
    conEdad:'Avisos de edad disponibles',sinEdad:'Sin estimación de edad',
    c_python:'Usá Python de 64 bits entre 3.10 y 3.13. Se recomienda 3.12.',c_versiones:'Revisá las versiones de {v}.',
    c_recursos:'Pocos recursos disponibles. Cerrá otras aplicaciones o usá solo voz acústica.',
    c_disco:'Liberá espacio antes de descargar modelos. Se recomiendan 3 GB libres.',
    c_sinvoz:'Falta el modelo de subtítulos. Ejecutá python iniciar.py --preparar.',
    c_pesado:'El modelo medium es preciso y lento. Para vivos sumá el liviano con python iniciar.py --rapido. Descarga unos 490 MB.',
    c_sinedad:'Modo parcial. Sin detección de posibles menores. La imagen sigue difuminada.',
    eEquipo:'No se pudo iniciar. Revisá Python con el chequeo y usá Chrome o Edge.',
    eSinVoz:'Falta el modelo de subtítulos. Consultá Mi equipo. Podés analizar voz e imagen.',
    eVivo:'Con el modelo medium los subtítulos en vivo pueden atrasarse en este equipo. Elegí el idioma o sumá el modelo liviano, como indica Mi equipo.',
    revisando:'Revisión del archivo',revisado:'Revisión terminada',revisionPausa:'Revisión en pausa',reproduciendo:'Reproduciendo · Tocá el mismo tiempo para pausar',
    desdeInicio:'Tiempo desde el inicio',escuchar:'Escuchar desde este instante',
    sinCaras:'Vista protegida · Sin detecciones',sinDetector:'Vista protegida · Detector no disponible',sinImagen:'Sin imagen',
    atraso:'El equipo se atrasó. Los intervalos sin texto figuran en el informe.',esperandoSub:'Esperando subtítulos · Reanudación automática',
    eTexto:'No se pudo procesar un bloque de texto. La voz se sigue midiendo.',analizando:'Analizando en este equipo',
    eMuestra:'La señal de audio se interrumpió. Revisá la fuente.',eDemora:'Hubo una demora en el audio. Revisá los faltantes del informe.',
    eVoz:'No se pudo medir un tramo de audio.',completando:'Completando el análisis…',
    eSinSenal:'No llegó señal de audio. Revisá el micrófono o la opción Compartir audio.',
    fin:'Análisis finalizado · {t}',sinAudio:'Sin audio procesado',eArchivo:'Elegí un archivo de video o audio.',
    eYoutube:'Pegá un enlace HTTPS de YouTube con un video válido.',conectando:'Conectando la fuente…',escuchando:'Escuchando el audio',
    cadaSegundo:'Las medidas se actualizan cada segundo.',primeros:'Primeros subtítulos después de 12 segundos o al finalizar.',
    desactivados:'Subtítulos desactivados.',eCamara:'La cámara no entrega imagen. Continúa el análisis del micrófono.',
    eInterrumpida:'La reproducción se interrumpió.',eCompartir:'Elegí una pestaña y activá Compartir audio.',
    ePermiso:'No se concedió permiso. Podés elegir un archivo.',
    eFuente:'No se pudo abrir la fuente. Probá Chrome o Edge y un archivo MP4, WebM, MP3 o WAV compatible.',enPausa:'En pausa',
    'sin estimar':'sin estimar',incierto:'incierto','posible menor':'posible menor',protegido:'protegido'
  }
  const en={
    titulo:'Emoción entrevista · Press mode',marca:'Emoción entrevista',ceja:'PRESS MODE',h1:'Audio and video review',
    equipo:'My computer',pantalla:'Screen language',cerrar:'Close',
    comprobando:'Checking your computer…',listo:'Ready to analyze',soloVoz:'Sound and image analysis only',
    fuente:'Source',ingreso:'Choose how to add your material',mArchivo:'File',mYoutube:'YouTube',mPantalla:'Tab',mCamara:'Camera',
    elegir:'Choose a video or audio file',arrastrar:'Or drop it here · MP4, WebM, MP3 or WAV',enlace:'YouTube link',abrir:'Open',
    aArchivo:'The file is analyzed as it plays.',
    aYoutube:'Open the link, come back here and choose that tab with “Share audio” turned on.',
    aPantalla:'Choose the tab that is playing the video and turn on “Share audio”.',
    aCamara:'The browser will ask for permission to use your camera and microphone.',
    idiomaAudio:'Audio language',auto:'Automatic',opciones:'Subtitles, glossary and video',asr:'Create subtitles',
    glosario:'Names and terms for the transcript',comas:'Separated by commas',neural:'Use XLM-T for the text',
    grabar:'Save the protected view without sound',memoria:'The WebM video stays in memory until you download it. Use it for short clips.',
    empezar:'Start analysis',compartir:'Share tab and analyze',pausar:'Pause',continuar:'Resume',finalizar:'Finish',
    lienzo:'Protected video on this computer',protegida:'Protected view',local:'The analysis runs on your computer.',difuminada:'Blurred image',
    subVacio:'Subtitles will appear here as the audio plays.',
    senal:'Voice signal',ultimos:'Last 60 s',volumen:'RMS volume',tono:'Fundamental pitch',grafico:'Volume per second, from minus 60 to 0 dBFS',
    senalNota:'The whole audio mix is measured. Noise, distance to the microphone and changes of speaker can affect both values.',
    cambios:'Voice changes',cambiosNota:'Rises compared with the median of the last 30 seconds of voiced sound. They do not show nervousness on their own.',
    referencia:'At least 5 seconds of reference are needed.',sinSubidas:'No notable rises with enough reference.',
    temas:'Words and topics',esperando:'Waiting for text.',muletillas:'Possible filler words',repeticiones:'Immediate repetitions',sinCoincidencias:'No matches.',
    transcripcion:'Transcript',frases:'{n} phrases',polaridad:'Polarity describes words, not the person.',
    polaridadDe:'Text polarity · {m}. Check it in context.',lexico:'Short word list per language',
    ritmoVacio:'The usual pace appears after 4 measured phrases.',
    ritmo:'Usual pace · {r} words per minute. Compared only within the same language.',
    ppm:'{n} words/min',rapido:'{n}% faster than usual',lento:'{n}% slower than usual',
    buscarEn:'Search the transcript',buscar:'Search for a phrase or topic',
    frasesVacio:'When a file ends, click a time to listen to it again.',
    sinResultados:'No matches.',sinFrases:'No phrases yet.',recorte:'Last 200 results. Download the report to see them all.',
    pos:'Positive',neg:'Negative',neu:'Neutral',cortoLexico:'Word list',sinIndicador:'No text indicator',
    descargar:'Download results',personales:'The text may include personal data. Review it before sharing.',
    json:'JSON report',csv:'Voice CSV',srt:'SRT subtitles',webm:'WebM video',
    pie:'Only this view is protected. The original source and its broadcast stay untouched. Face numbers mark temporary positions in a shot. They do not identify people or link a face to a voice.',
    menores:'Possible minor warnings are only a guide. The whole image stays blurred, even without a detector.',
    dPython:'Python {v} · {cpu} logical processors · {ram} GB of RAM',dLibre:'{libre} GB of RAM available · {disco} GB of free disk space',
    dVoz:'Subtitles · {v}',pendiente:'Model not installed',dTexto:'Text · {v}',dGestos:'Gestures and posture · {v}',
    conMp:'MediaPipe installed',sinMp:'MediaPipe optional, not installed',dRostros:'Faces · Local frontal detector · {v}',
    conEdad:'Age warnings available',sinEdad:'No age estimate',
    c_python:'Use 64-bit Python between 3.10 and 3.13. Version 3.12 is recommended.',c_versiones:'Check the versions of {v}.',
    c_recursos:'Few resources available. Close other apps or use sound analysis only.',
    c_disco:'Free up space before downloading models. 3 GB free is recommended.',
    c_sinvoz:'The subtitle model is missing. Run python iniciar.py --preparar.',
    c_pesado:'The medium model is accurate but slow. For live sources add the lighter one with python iniciar.py --rapido. It downloads about 490 MB.',
    c_sinedad:'Limited mode. Possible minors cannot be flagged. The image stays blurred.',
    eEquipo:'Could not start. Check Python with the system check and use Chrome or Edge.',
    eSinVoz:'The subtitle model is missing. See My computer. You can still analyze voice and image.',
    eVivo:'With the medium model, live subtitles can fall behind on this computer. Choose the language or add the lighter model, as explained in My computer.',
    revisando:'Reviewing the file',revisado:'Review finished',revisionPausa:'Review paused',reproduciendo:'Playing · Click the same time to pause',
    desdeInicio:'Time from the start',escuchar:'Listen from this moment',
    sinCaras:'Protected view · Nothing detected',sinDetector:'Protected view · Detector unavailable',sinImagen:'No image',
    atraso:'Your computer fell behind. Intervals without text are listed in the report.',esperandoSub:'Waiting for subtitles · Resumes automatically',
    eTexto:'A block of text could not be processed. Voice is still being measured.',analizando:'Analyzing on this computer',
    eMuestra:'The audio signal was interrupted. Check the source.',eDemora:'The audio was delayed. Check the missing intervals in the report.',
    eVoz:'A stretch of audio could not be measured.',completando:'Finishing the analysis…',
    eSinSenal:'No audio signal arrived. Check the microphone or the Share audio option.',
    fin:'Analysis finished · {t}',sinAudio:'No audio processed',eArchivo:'Choose a video or audio file.',
    eYoutube:'Paste an HTTPS YouTube link to a valid video.',conectando:'Connecting the source…',escuchando:'Listening to the audio',
    cadaSegundo:'Measurements update every second.',primeros:'First subtitles after 12 seconds or when you finish.',
    desactivados:'Subtitles are off.',eCamara:'The camera is not sending an image. Microphone analysis continues.',
    eInterrumpida:'Playback was interrupted.',eCompartir:'Choose a tab and turn on Share audio.',
    ePermiso:'Permission was not granted. You can choose a file.',
    eFuente:'The source could not be opened. Try Chrome or Edge and a compatible MP4, WebM, MP3 or WAV file.',enPausa:'Paused',
    'sin estimar':'not estimated',incierto:'uncertain','posible menor':'possible minor',protegido:'protected'
  }
  const pt={
    titulo:'Emoción entrevista · Modo imprensa',marca:'Emoción entrevista',ceja:'MODO IMPRENSA',h1:'Revisão de áudio e vídeo',
    equipo:'Meu computador',pantalla:'Idioma da tela',cerrar:'Fechar',
    comprobando:'Verificando o computador…',listo:'Pronto para analisar',soloVoz:'Somente análise acústica e visual',
    fuente:'Fonte',ingreso:'Escolha como enviar o material',mArchivo:'Arquivo',mYoutube:'YouTube',mPantalla:'Aba',mCamara:'Câmera',
    elegir:'Escolha um vídeo ou áudio',arrastrar:'Ou arraste para cá · MP4, WebM, MP3 ou WAV',enlace:'Link do YouTube',abrir:'Abrir',
    aArchivo:'O arquivo é analisado enquanto é reproduzido.',
    aYoutube:'Abra o link, volte aqui e escolha essa aba com “Compartilhar áudio” ativado.',
    aPantalla:'Escolha a aba que está reproduzindo o vídeo e ative “Compartilhar áudio”.',
    aCamara:'O navegador vai pedir permissão para usar a câmera e o microfone.',
    idiomaAudio:'Idioma do áudio',auto:'Automático',opciones:'Legendas, glossário e vídeo',asr:'Gerar legendas',
    glosario:'Nomes e termos para a transcrição',comas:'Separados por vírgulas',neural:'Usar XLM-T para o texto',
    grabar:'Salvar a visualização protegida sem som',memoria:'O vídeo WebM ocupa memória até você baixá-lo. Use em trechos curtos.',
    empezar:'Iniciar análise',compartir:'Compartilhar aba e analisar',pausar:'Pausar',continuar:'Continuar',finalizar:'Finalizar',
    lienzo:'Vídeo protegido neste computador',protegida:'Visualização protegida',local:'A análise é feita no seu computador.',difuminada:'Imagem desfocada',
    subVacio:'As legendas aparecerão aqui conforme o áudio avançar.',
    senal:'Sinal de voz',ultimos:'Últimos 60 s',volumen:'Volume RMS',tono:'Tom fundamental',grafico:'Volume por segundo, de menos 60 a 0 dBFS',
    senalNota:'O áudio completo é medido. Ruído, distância do microfone e troca de falante podem alterar os dois valores.',
    cambios:'Mudanças de voz',cambiosNota:'Aumentos em relação à mediana dos últimos 30 segundos com sinal periódico. Sozinhos, não indicam nervosismo.',
    referencia:'São necessários ao menos 5 segundos de referência.',sinSubidas:'Nenhum aumento de destaque com referência suficiente.',
    temas:'Palavras e temas',esperando:'Aguardando texto.',muletillas:'Possíveis vícios de linguagem',repeticiones:'Repetições seguidas',sinCoincidencias:'Nenhuma ocorrência.',
    transcripcion:'Transcrição',frases:'{n} frases',polaridad:'A polaridade descreve palavras, não a pessoa.',
    polaridadDe:'Polaridade do texto · {m}. Revise no contexto.',lexico:'Lista breve de palavras por idioma',
    ritmoVacio:'O ritmo habitual aparece depois de 4 frases medidas.',
    ritmo:'Ritmo habitual · {r} palavras por minuto. Comparado apenas dentro do mesmo idioma.',
    ppm:'{n} palavras/min',rapido:'{n}% mais rápido que o habitual',lento:'{n}% mais lento que o habitual',
    buscarEn:'Buscar na transcrição',buscar:'Buscar uma frase ou um tema',
    frasesVacio:'Quando um arquivo terminar, toque em um tempo para ouvi-lo de novo.',
    sinResultados:'Nenhuma ocorrência.',sinFrases:'Ainda não há frases.',recorte:'Últimos 200 resultados. Baixe o relatório para ver todos.',
    pos:'Positiva',neg:'Negativa',neu:'Neutra',cortoLexico:'Léxico',sinIndicador:'Sem indicador textual',
    descargar:'Baixar resultados',personales:'O texto pode incluir dados pessoais. Revise antes de compartilhar.',
    json:'Relatório JSON',csv:'Voz CSV',srt:'Legendas SRT',webm:'Vídeo WebM',
    pie:'Somente esta visualização é protegida. A fonte original e sua transmissão continuam intactas. Os números dos rostos marcam posições temporárias em um plano. Não identificam pessoas nem ligam um rosto a uma voz.',
    menores:'Os avisos de possível menor de idade são apenas orientativos. A imagem inteira permanece desfocada, mesmo sem detector.',
    dPython:'Python {v} · {cpu} processadores lógicos · {ram} GB de RAM',dLibre:'{libre} GB de RAM disponível · {disco} GB de disco livre',
    dVoz:'Legendas · {v}',pendiente:'Modelo pendente',dTexto:'Texto · {v}',dGestos:'Gestos e postura · {v}',
    conMp:'MediaPipe instalado',sinMp:'MediaPipe opcional não instalado',dRostros:'Rostos · Detector frontal local · {v}',
    conEdad:'Avisos de idade disponíveis',sinEdad:'Sem estimativa de idade',
    c_python:'Use Python de 64 bits entre 3.10 e 3.13. Recomenda-se 3.12.',c_versiones:'Verifique as versões de {v}.',
    c_recursos:'Poucos recursos disponíveis. Feche outros aplicativos ou use só a análise acústica.',
    c_disco:'Libere espaço antes de baixar modelos. Recomendam-se 3 GB livres.',
    c_sinvoz:'Falta o modelo de legendas. Execute python iniciar.py --preparar.',
    c_pesado:'O modelo medium é preciso, mas lento. Para transmissões ao vivo, adicione o leve com python iniciar.py --rapido. Baixa cerca de 490 MB.',
    c_sinedad:'Modo parcial. Sem alertas de possíveis menores. A imagem continua desfocada.',
    eEquipo:'Não foi possível iniciar. Verifique o Python e use Chrome ou Edge.',
    eSinVoz:'Falta o modelo de legendas. Consulte Meu computador. Você ainda pode analisar voz e imagem.',
    eVivo:'Com o modelo medium, as legendas ao vivo podem atrasar neste computador. Escolha o idioma ou adicione o modelo leve, como indica Meu computador.',
    revisando:'Revisão do arquivo',revisado:'Revisão concluída',revisionPausa:'Revisão em pausa',reproduciendo:'Reproduzindo · Toque no mesmo tempo para pausar',
    desdeInicio:'Tempo desde o início',escuchar:'Ouvir a partir deste instante',
    sinCaras:'Visualização protegida · Nada detectado',sinDetector:'Visualização protegida · Detector indisponível',sinImagen:'Sem imagem',
    atraso:'O computador se atrasou. Os intervalos sem texto constam no relatório.',esperandoSub:'Aguardando legendas · Retomada automática',
    eTexto:'Não foi possível processar um bloco de texto. A voz continua sendo medida.',analizando:'Analisando neste computador',
    eMuestra:'O sinal de áudio foi interrompido. Verifique a fonte.',eDemora:'Houve atraso no áudio. Veja os intervalos ausentes no relatório.',
    eVoz:'Não foi possível medir um trecho de áudio.',completando:'Concluindo a análise…',
    eSinSenal:'Nenhum sinal de áudio chegou. Verifique o microfone ou a opção Compartilhar áudio.',
    fin:'Análise concluída · {t}',sinAudio:'Nenhum áudio processado',eArchivo:'Escolha um arquivo de vídeo ou áudio.',
    eYoutube:'Cole um link HTTPS do YouTube com um vídeo válido.',conectando:'Conectando a fonte…',escuchando:'Ouvindo o áudio',
    cadaSegundo:'As medidas são atualizadas a cada segundo.',primeros:'Primeiras legendas após 12 segundos ou ao finalizar.',
    desactivados:'Legendas desativadas.',eCamara:'A câmera não envia imagem. A análise do microfone continua.',
    eInterrumpida:'A reprodução foi interrompida.',eCompartir:'Escolha uma aba e ative Compartilhar áudio.',
    ePermiso:'A permissão não foi concedida. Você pode escolher um arquivo.',
    eFuente:'Não foi possível abrir a fonte. Tente Chrome ou Edge e um arquivo MP4, WebM, MP3 ou WAV compatível.',enPausa:'Em pausa',
    'sin estimar':'sem estimativa',incierto:'incerto','posible menor':'possível menor',protegido:'protegido'
  }
  const idiomas={es,en,pt}
  let actual='es'
  // Quien no lee español ni portugués entra en inglés.
  const inicial=paso('Elegir idioma inicial',(guardado,navegador)=>{
    if(idiomas[guardado])return guardado
    const corto=String(navegador||'').slice(0,2).toLowerCase()
    return idiomas[corto]?corto:'en'
  })
  const t=(clave,datos={})=>{
    const texto=idiomas[actual][clave]
    if(texto===undefined)throw Error('Falta el texto '+clave)
    return texto.replace(/\{(\w+)\}/g,(_,k)=>datos[k]??'—')
  }
  // Cada elemento recuerda su clave. Cambiar de idioma no reinicia el análisis.
  const recordados=new WeakMap()
  const poner=(el,clave,datos)=>{
    el.dataset.t=clave
    recordados.set(el,datos)
    el.textContent=t(clave,datos)
  }
  const libre=(el,texto)=>{
    delete el.dataset.t
    el.textContent=texto
  }
  const cambiar=paso('Cambiar idioma de la pantalla',(lang,doc)=>{
    if(!idiomas[lang])throw Error('Idioma sin textos')
    actual=lang
    doc.documentElement.lang=lang
    doc.title=t('titulo')
    for(const el of doc.querySelectorAll('[data-t]'))el.textContent=t(el.dataset.t,recordados.get(el))
    for(const el of doc.querySelectorAll('[data-tp]'))el.placeholder=t(el.dataset.tp)
    for(const el of doc.querySelectorAll('[data-ta]'))el.setAttribute('aria-label',t(el.dataset.ta))
  })
  const api={idiomas,inicial,t,poner,libre,cambiar,actual:()=>actual}
  if(typeof module==='object') module.exports=api
  else root.Textos=api
})(globalThis)
