"""Confere as regras da Lúh em cada cartão e cada pergunta + foto. Uso: python regras.py URL PASTA [--webkit] --mute-audio"""
import os
AULA=os.environ.get('AULA','m1a01')
import sys,os,json,time
from playwright.sync_api import sync_playwright
import mudo
URL=sys.argv[1]; OUT=sys.argv[2]; MOTOR="webkit" if "--webkit" in sys.argv else "chromium"
os.makedirs(OUT,exist_ok=True); falhas=[]; rel={}
JS_CARTAO="""()=>{const R=s=>{const e=document.querySelector(s);return e?e.getBoundingClientRect():null};const c=R('.chip'),st=R('.stage'),fr=R('.frase'),ro=R('.rodape'),h=innerHeight;
 return {chip_fora:!!c&&!!st&&c.bottom<=st.top+0.5,stage_h:Math.round(st.height),frase_ok:fr.bottom<=ro.top+1,rola:document.documentElement.scrollHeight>h+1||document.querySelector('.tela.ativa').scrollHeight>h+1,lateral:document.documentElement.scrollWidth>innerWidth+1}}"""
JS_PERG="""()=>{const R=e=>e.getBoundingClientRect();const co=document.querySelector('.corpo'),ro=R(document.querySelector('.rodape')),ops=[...document.querySelectorAll('.opcao')].map(R),pil=R(document.querySelector('.pilula')),t=R(document.querySelector('.titulo-p'));
 const inter=(a,b)=>!(a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top);
 const menor=[];document.querySelectorAll('.tela.ativa *').forEach(e=>{if([...e.childNodes].some(c=>c.nodeType===3&&c.textContent.trim())&&e.offsetParent!==null){const f=parseFloat(getComputedStyle(e).fontSize);if(f<16)menor.push(e.className+' '+f)}});
 const peq=[...document.querySelectorAll('.tela.ativa button')].filter(b=>{const r=R(b);return r.width&&(r.width<48||r.height<48)}).length;
 return {corpo_rola:co.scrollHeight>co.clientHeight+1,opcoes_acima_rodape:Math.max(...ops.map(o=>o.bottom))<=ro.top+1,opcoes_no_ecra:Math.max(...ops.map(o=>o.right))<=innerWidth&&Math.min(...ops.map(o=>o.left))>=0,pilula_cobre:ops.some(o=>inter(o,pil)),titulo_cobre:ops.some(o=>inter(o,t)),pagina_rola:document.documentElement.scrollHeight>innerHeight+1,letra_menor:menor,botoes_peq:peq,lateral:document.documentElement.scrollWidth>innerWidth+1,corpo_h:co.clientHeight,usado:co.scrollHeight}}"""
LENTO="--lento" in sys.argv
def esp(pg):
    pg.wait_for_function("window.MigoV2 && MigoV2.cenasProntas()",timeout=20000); time.sleep(0.45)
def cena_ok(pg,quer):
    return pg.evaluate("(q)=>{const e=document.querySelector('.tela.ativa .cena, .tela.ativa .cena-p');if(!e)return !q;const cs=getComputedStyle(e);return !!q&&e.complete&&e.naturalWidth>0&&parseFloat(cs.opacity)>0.99&&e.getBoundingClientRect().height>60}",quer)
def roda(p,w,h):
    b=mudo.lanca(p,MOTOR)
    ctx=b.new_context(viewport={"width":w,"height":h},device_scale_factor=2,is_mobile=True,has_touch=True,locale="pt-BR"); mudo.contexto_mudo(ctx)
    pg=ctx.new_page(); log=[]
    if LENTO: pg.route("**/assets/cenas/*",lambda r:(time.sleep(1.5),r.continue_()))
    pg.on("pageerror",lambda e:log.append(str(e))); pg.on("requestfailed",lambda r:log.append("FALHA "+r.url))  # ORDEM 115: erro de JavaScript sempre anotado (antes so com --lento)
    n=f"{MOTOR}_{w}x{h}"; rel[n]={"cartoes":[],"perguntas":[],"console":log}
    pg.goto(URL+("&" if "?" in URL else "?")+"p=tst0migo&pular=1"); mudo.confirma(pg,n); mudo.prova_mudo(pg); pg.wait_for_selector("#t-inicio.ativa"); pg.click("#btnContinuar") if AULA=="m1a01" else pg.click(".item-aula[data-aula=%s]"%AULA); pg.wait_for_selector("#t-aula.ativa")
    qs=pg.evaluate("AULAS_V2."+AULA+".perguntas.map((q,i)=>ORDEM_OPCOES(AULAS_V2."+AULA+",q,i).indexOf(q.ok))")
    QI=pg.evaluate("AULAS_V2."+AULA+".perguntas.map(q=>!!q.img&&!q.cod)")  # ORDEM 115: pergunta com codigo mostra o codigo no lugar da cena
    NC=pg.evaluate("AULAS_V2."+AULA+".cartoes.length")
    for i in range(NC):
        esp(pg); r=pg.evaluate(JS_CARTAO); r['cena_ok']=cena_ok(pg,True); rel[n]["cartoes"].append(r); pg.screenshot(path=f"{OUT}/{n}_cartao{i+1:02d}.png")
        if not(r["cena_ok"] and r["chip_fora"] and r["frase_ok"] and not r["rola"] and not r["lateral"]): falhas.append((n,"cartao",i+1,r))
        pg.click("#btnProximo")
    for i,ok in enumerate(qs):
        pg.wait_for_selector(".opcoes"); esp(pg); r=pg.evaluate(JS_PERG); r['cena_ok']=cena_ok(pg,QI[i]); rel[n]["perguntas"].append(r); pg.screenshot(path=f"{OUT}/{n}_pergunta{i+1}.png")
        if not r["cena_ok"] or r["corpo_rola"] or not r["opcoes_acima_rodape"] or not r["opcoes_no_ecra"] or r["pilula_cobre"] or r["titulo_cobre"] or r["pagina_rola"] or r["letra_menor"] or r["botoes_peq"] or r["lateral"]: falhas.append((n,"pergunta",i+1,r))
        if QI[i]:  # estado de erro (dica aparece)
            pg.click(".opcao >> nth=%d"%((ok+1)%4)); pg.click("#btnProximo"); time.sleep(0.5); r=pg.evaluate(JS_PERG); pg.screenshot(path=f"{OUT}/{n}_pergunta{i+1}_errou.png"); rel[n]["perguntas_erro_q4"]=r
            if r["pilula_cobre"] or r["pagina_rola"] or r["corpo_rola"]: falhas.append((n,"erro",i+1,r))
        pg.click(f".opcao >> nth={ok}"); pg.click("#btnProximo"); pg.wait_for_selector("#t-acerto.ativa"); time.sleep(0.3); pg.click("#btnContinuarAcerto")
    ctx.close(); b.close()
with sync_playwright() as p:
    TELAS=[tuple(map(int,x.split('x'))) for x in os.environ.get('TELAS','375x667,390x844').split(',')]  # ORDEM 115: TELAS=375x667,1366x768
    for (w,h) in TELAS:
        try: roda(p,w,h)
        except Exception as e: falhas.append(("erro",str(e)[:200]))
json.dump(rel,open(f"{OUT}/relatorio.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
print("FALHAS:",len(falhas)); [print(f) for f in falhas[:8]]
