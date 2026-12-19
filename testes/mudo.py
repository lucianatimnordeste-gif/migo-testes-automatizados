"""Padrão de TESTE MUDO da Lúh (obrigatório em todo teste): Chromium com --mute-audio; Chrome e WebKit com script de início que força
muted=true e volume=0 em todo áudio/vídeo, suspende o AudioContext e desliga o speechSynthesis. Voz gravada = conferida pelo arquivo, nunca tocada."""
ARGS_CHROMIUM = ["--mute-audio", "--autoplay-policy=user-gesture-required"]
INIT = """(()=>{
 const mu=m=>{try{m.muted=true;m.volume=0}catch(e){}};
 const P=HTMLMediaElement.prototype, play=P.play; P.play=function(){mu(this);try{this.pause()}catch(e){}return Promise.resolve()};
 try{Object.defineProperty(P,'muted',{configurable:true,get(){return true},set(v){}});Object.defineProperty(P,'volume',{configurable:true,get(){return 0},set(v){}})}catch(e){}
 const mk=()=>{document.querySelectorAll('audio,video').forEach(mu)}; setInterval(mk,200);
 for(const n of ['AudioContext','webkitAudioContext']){const C=window[n]; if(C){const P2=C.prototype; try{P2.resume=function(){return this.suspend()};}catch(e){} window[n]=function(){const c=new C(...arguments); try{c.suspend()}catch(e){} return c}; window[n].prototype=P2}}
 try{const AN=window.AudioNode&&AudioNode.prototype; if(AN){const oc=AN.connect; AN.connect=function(d){ if(d&&d.constructor&&/AudioDestinationNode/.test(d.constructor.name)){const g=(this.context||{}).createGain&&this.context.createGain(); if(g){g.gain.value=0; oc.call(this,g); return d} } return oc.apply(this,arguments)}}}catch(e){}
 try{const s=window.speechSynthesis; window.__FALAS=[]; if(s){s.speak=function(u){try{window.__FALAS.push(String(u&&u.text));console.log('FALA-BLOQUEADA: '+(u&&u.text))}catch(e){}}; s.resume=function(){}; s.getVoices=function(){return []}}}catch(e){}
 try{window.SpeechSynthesisUtterance=window.SpeechSynthesisUtterance||function(){}}catch(e){}
})();"""
import re as _re
AUDIO_RE = _re.compile(r"\.(m4a|mp3|wav|ogg|oga|aac|opus|flac|webm)(\?.*)?$", _re.I)
BLOQUEADOS = []
def _bloqueia(route):
    BLOQUEADOS.append(route.request.url); route.abort()
_FEITOS = set()
def contexto_mudo(ctx):
    """Instala TUDO: script de início + bloqueio na rede de qualquer arquivo de áudio (o navegador nunca recebe o que tocar). Idempotente."""
    if id(ctx) in _FEITOS: return
    _FEITOS.add(id(ctx)); ctx.add_init_script(INIT); ctx.route(AUDIO_RE, _bloqueia)
def confirma(pg, nome=""):
    """Antes de cada rodada: prova que o bloqueio está ativo (um .m4a de teste tem de falhar) e que play()/speechSynthesis estão desligados."""
    r = pg.evaluate("""async()=>{let bloqueado=false;try{await fetch('https://exemplo.invalid/teste.m4a')}catch(e){bloqueado=true}
      const a=new Audio();let p=a.play();return {bloqueado,mudo:a.muted===true&&a.volume===0,speak:(()=>{try{return String(speechSynthesis.speak).indexOf('native')<0}catch(e){return true}})()}}""")
    ok = r["bloqueado"] and r["mudo"] and r["speak"]
    print("BLOQUEIO DE AUDIO ATIVO" if ok else "BLOQUEIO DE AUDIO FALHOU", nome, r, flush=True)
    if not ok: raise SystemExit("bloqueio de áudio não está ativo: teste cancelado")
    return ok


def lanca(p, motor="chromium"):
    """Sempre sem janela (headless) e só no navegador do próprio Playwright, nunca no Chrome/Edge da Lúh."""
    # PROIBIDO PERMANENTE (04/12, Lúh): WebKit e Firefox tocam som no Windows mesmo "mudos". Qualquer pedido de webkit/firefox
    # vira Chromium mudo aqui, na raiz, para nenhum teste antigo ou novo conseguir abrir esses navegadores.
    if motor != "chromium": print("AVISO: motor", motor, "proibido (toca som); usando Chromium mudo", flush=True)
    b = p.chromium.launch(headless=True, args=ARGS_CHROMIUM)
    # CAUSA DO SOM (ORDEM 36): sem service_workers="block" o sw.js do app serve o .m4a do cache e o bloqueio de rede (route) nunca o vê.
    # Agora TODO contexto novo nasce com SW bloqueado e já com o mudo instalado, mesmo que o teste esqueça de chamar contexto_mudo.
    orig = b.new_context
    def novo(**kw):
        kw.setdefault("service_workers", "block"); c = orig(**kw); contexto_mudo(c); return c
    b.new_context = novo
    return b

def prova_mudo(pg):
    """Tenta tocar som DE PROPÓSITO (elemento de áudio, oscilador, fala) e confirma que nada ficou tocando."""
    r = pg.evaluate("""async()=>{const o={};
      const a=new Audio('data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=');a.loop=true;try{await a.play()}catch(e){}
      o.audio_parado=a.paused||a.muted===true; o.vol0=a.volume===0;
      const C=window.AudioContext||window.webkitAudioContext;try{const c=new C();const osc=c.createOscillator();osc.connect(c.destination);osc.start();await new Promise(r=>setTimeout(r,200));o.ctx=c.state}catch(e){o.ctx='erro'}
      try{speechSynthesis.speak(new SpeechSynthesisUtterance('teste'));o.fala_bloqueada=(window.__FALAS||[]).length>0}catch(e){o.fala_bloqueada=true}
      return o}""")
    ok = r["audio_parado"] and r["vol0"] and r["ctx"] in ("suspended", "erro", "closed") and r["fala_bloqueada"]
    print("PROVA MUDO", "OK" if ok else "FALHOU", r, flush=True)
    if not ok: raise SystemExit("prova de mudo falhou: teste cancelado")
    return ok
