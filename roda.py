"""Testador continuo da Fase 1 (66 modulos) contra o site publicado, SEM precisar do clone com midia.
Roda em lotes (--limite-min), commitando a cada modulo, para sobreviver a reinicios do runner.
Uso: python3 roda.py URL --limite-min 300
Le/grava resultados/testador_fase1_progresso.json (ids ja feitos) e resultados/testador_fase1_rodada1.md (resumo).
Nunca marca um modulo como "passou" sem 0 falhas nas duas telas; falha ou erro de execucao fica 'falhou' e eh
retestado na proxima rodada (nao entra em progresso.json ate passar limpo)."""
import json, os, subprocess, sys, time

IDS = ["m0","m1","m2","m3","m4","m5","m6","m6b","m6c","m6d","m6e","m7","m8","m8b","m9","m9b",
       "m10","m11","m11b","m12","m12b","m12c","m13","m13b","m14","m14b","m15","m15b","m15c",
       "m16","m16b","m16c","m30","m17","m18","m19","m20","m20b","m21","m22","m22b","m22c",
       "m23","m23b","m24","m25","m25b","m26","m26b","m27","m28","m28b","m29","m31","m31b",
       "m31c","m31d","m32","m32b","m32c","m33","m33b","m33c","m34","m34b","m35"]
assert len(IDS) == 66, len(IDS)

URL = sys.argv[1]
LIMITE_MIN = int(sys.argv[sys.argv.index('--limite-min') + 1]) if '--limite-min' in sys.argv else 300
RAIZ = os.path.dirname(os.path.abspath(__file__))
AQUI = os.path.join(RAIZ, 'testes')
PROG_PATH = os.path.join(RAIZ, 'resultados', 'testador_fase1_progresso.json')
MD_PATH = os.path.join(RAIZ, 'resultados', 'testador_fase1_rodada1.md')
SCRIPT_TESTE = os.path.join(RAIZ, 'testes', 'testa_modulo.py')
os.makedirs(os.path.join(RAIZ, 'resultados'), exist_ok=True)  # correcao 19/12: garantir a pasta ANTES de qualquer open() em MD_PATH ou PROG_PATH

def le_json(p, default):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return default

def grava_json(p, obj):
    # Item 4 da lista ranqueada (escrita atomica): grava em arquivo temporario no MESMO diretorio,
    # fsync antes de fechar, so depois os.replace (atomico no mesmo filesystem). Isso impede que
    # uma queda de energia/processo no meio da escrita deixe o progresso.json corrompido ou truncado,
    # o que faria a rodada inteira ser perdida sem a gente saber ate a proxima falha estranha.
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, p)

def git(*args):
    return subprocess.run(['git', '-C', RAIZ] + list(args), capture_output=True, text=True)

def commit_e_push(msg):
    git('add', 'resultados/testador_fase1_progresso.json', 'resultados/testador_fase1_rodada1.md')
    r = git('commit', '-q', '-m', msg)
    if r.returncode != 0:
        return  # nada para commitar (sem mudanca real)
    for _ in range(3):
        git('pull', '-q', '--rebase', 'origin', 'main')
        if git('push', '-q', 'origin', 'main').returncode == 0:
            return
    print('AVISO: push falhou apos 3 tentativas para', msg, file=sys.stderr)

RODADAS_PATH = os.path.join(RAIZ, 'resultados', 'testador_fase1_rodadas.json')
FECHADA_PATH = os.path.join(RAIZ, 'resultados', 'FASE1_FECHADA.flag')

if os.path.exists(FECHADA_PATH):
    print('FASE 1 ja fechada (3 rodadas seguidas sem falha). Nada a fazer.', flush=True)
    sys.exit(0)

rodadas = le_json(RODADAS_PATH, {'rodada_atual': 1, 'limpas_seguidas': 0, 'historico': []})
progresso = le_json(PROG_PATH, {'feitos': {}, 'falhou': {}})

# Rodada completa (todos os 66 ids ja tentados nesta rodada)? Fecha a rodada ANTES de continuar.
if len(progresso['feitos']) + len(progresso['falhou']) >= len(IDS):
    limpa = (len(progresso['falhou']) == 0 and len(progresso['feitos']) == len(IDS))
    rodadas['historico'].append({'rodada': rodadas['rodada_atual'], 'limpa': limpa,
                                  'feitos': len(progresso['feitos']), 'falhou': len(progresso['falhou']),
                                  'quando': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())})
    rodadas['limpas_seguidas'] = (rodadas['limpas_seguidas'] + 1) if limpa else 0
    if rodadas['limpas_seguidas'] >= 3:
        grava_json(RODADAS_PATH, rodadas)
        with open(FECHADA_PATH, 'w', encoding='utf-8') as fh:
            fh.write('FASE 1 FECHADA: 3 rodadas seguidas sem falha, confirmado em %s (66 de 66 modulos, mobile+desktop) - decisao da Luh 21/12/2026, reduzido de 5 para 3\n' %
                      time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        git('add', 'resultados/testador_fase1_rodadas.json', 'resultados/FASE1_FECHADA.flag')
        git('commit', '-q', '-m', 'FASE 1 FECHADA: 3 rodadas seguidas sem falha nos 66 modulos (decisao Luh 21/12: 3 em vez de 5)')
        for _ in range(3):
            git('pull', '-q', '--rebase', 'origin', 'main')
            if git('push', '-q', 'origin', 'main').returncode == 0:
                break
        print('FASE 1 FECHADA: 3 rodadas limpas seguidas confirmadas (66 de 66).', flush=True)
        sys.exit(0)
    rodadas['rodada_atual'] += 1
    progresso = {'feitos': {}, 'falhou': {}}
    grava_json(PROG_PATH, progresso)
    grava_json(RODADAS_PATH, rodadas)
    git('add', 'resultados/testador_fase1_progresso.json', 'resultados/testador_fase1_rodadas.json')
    ultima = rodadas['historico'][-1]
    git('commit', '-q', '-m', 'rodada %d fechada (%s); iniciando rodada %d' % (ultima['rodada'], 'LIMPA' if limpa else 'COM FALHA', rodadas['rodada_atual']))
    for _ in range(3):
        git('pull', '-q', '--rebase', 'origin', 'main')
        if git('push', '-q', 'origin', 'main').returncode == 0:
            break
    print('Rodada %d fechada (%s, limpas seguidas=%d). Iniciando rodada %d.' %
          (ultima['rodada'], 'LIMPA' if limpa else 'COM FALHA', rodadas['limpas_seguidas'], rodadas['rodada_atual']), flush=True)

inicio = time.time()
parou_por_tempo = False

for mid in IDS:
    if mid in progresso['feitos']:
        continue
    if (time.time() - inicio) / 60 > LIMITE_MIN:
        parou_por_tempo = True
        break
    out = os.path.join(RAIZ, '.tmp_testador', mid)
    try:
        r = subprocess.run([sys.executable, SCRIPT_TESTE, URL, mid, out], cwd=AQUI, capture_output=True, text=True, timeout=3300)
    except subprocess.TimeoutExpired as e:
        stdout_parcial = (e.stdout or b'').decode('utf-8', 'replace') if isinstance(e.stdout, bytes) else (e.stdout or '')
        linhas = [l for l in stdout_parcial.splitlines() if l.strip()]
        progresso['falhou'][mid] = {'erro_execucao': 1, 'stderr_1a_linha': 'TIMEOUT apos 55 min (travou numa aula)'}
        grava_json(PROG_PATH, progresso)
        with open(MD_PATH, 'a', encoding='utf-8') as fh:
            fh.write('| %s | %d | - | - | FALHOU (timeout 55 min) |\n' % (mid, len(linhas)))
        commit_e_push('testador continuo: %s FALHOU por timeout (%d de 66 ok, %d com falha medida)' %
                       (mid, len(progresso['feitos']), len(progresso['falhou'])))
        print('%s -> FALHOU (timeout)' % mid, flush=True)
        continue
    linhas = [l for l in r.stdout.splitlines() if l.strip()]
    falhas_total, erros_js_total, aulas_com_erro_execucao = 0, 0, 0
    detalhe = []
    for l in linhas:
        try: d = json.loads(l)
        except Exception: continue
        detalhe.append(d)
        if d.get('erro_teste'): aulas_com_erro_execucao += 1
        for tela, info in d.items():
            if isinstance(info, dict) and 'falhas' in info:
                falhas_total += info['falhas']
                erros_js_total += len(info.get('erros_js', []))
    ok = (r.returncode == 0 and aulas_com_erro_execucao == 0 and falhas_total == 0)
    resumo = '| %s | %d | %d | %d | %s |' % (mid, len(detalhe), falhas_total, erros_js_total, 'OK' if ok else 'FALHOU')
    precisa_cabecalho = not os.path.exists(MD_PATH) or os.path.getsize(MD_PATH) == 0
    with open(MD_PATH, 'a', encoding='utf-8') as fh:
        if precisa_cabecalho:
            fh.write('# Testador de qualidade, rodada 1 (continuo, via site publicado)\n\n')
            fh.write('| Modulo | Aulas lidas | Falhas | Erros JS | Estado |\n|---|---|---|---|---|\n')
        fh.write(resumo + '\n')
    if ok:
        progresso['feitos'][mid] = {'quando': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        progresso['falhou'].pop(mid, None)
    else:
        progresso['falhou'][mid] = {'falhas': falhas_total, 'erros_js': erros_js_total, 'erro_execucao': aulas_com_erro_execucao,
                                     'stderr_1a_linha': (r.stderr.splitlines() or [''])[0][:200]}
    grava_json(PROG_PATH, progresso)
    n_ok = len(progresso['feitos']); n_falhou = len(progresso['falhou'])
    commit_e_push('testador continuo: %s %s (%d de 66 ok, %d com falha medida)' % (mid, 'OK' if ok else 'FALHOU', n_ok, n_falhou))
    print('%s -> %s (ok=%d falhou=%d)' % (mid, 'OK' if ok else 'FALHOU', n_ok, n_falhou), flush=True)

n_ok = len(progresso['feitos']); n_falhou = len(progresso['falhou'])
print('FIM DA RODADA: %d de 66 ok, %d com falha, %d ainda nao testados. parou_por_tempo=%s' %
      (n_ok, n_falhou, 66 - n_ok - n_falhou, parou_por_tempo))
sys.exit(0)
