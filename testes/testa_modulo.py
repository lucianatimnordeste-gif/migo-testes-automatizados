"""ORDEM 115 (nuvem): testa um modulo inteiro (10 aulas + prova) com o regras.py, uma aula por vez, sempre mudo.
Uso: python3 testa_modulo.py URL m6b PASTA_SAIDA  (telas 375x667 e 1366x768; ver TELAS)
Imprime uma linha por aula: aula, cartoes, perguntas, falhas no celular e no computador, erros de JavaScript.
A falha 'letra_menor btn-problema 12' (botao "Deu problema" com 12 px) existe em TODAS as aulas antigas (medido em m6a06): vai
separada como 'antiga' e nao conta contra o modulo novo."""
import json, os, subprocess, sys
URL, MID, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
AQUI = os.path.dirname(os.path.abspath(__file__))
TELAS = os.environ.get('TELAS', '375x667,1366x768')
ids = ['%sa%02d' % (MID, i) for i in range(1, 11)] + [MID + 'pg']
linhas = []
for aid in ids:
    pasta = os.path.join(OUT, aid)
    r = subprocess.run([sys.executable, os.path.join(AQUI, 'regras.py'), URL, pasta, '--mute-audio'], cwd=AQUI,
                       env=dict(os.environ, AULA=aid, TELAS=TELAS), capture_output=True, text=True, timeout=900)
    try: rel = json.load(open(os.path.join(pasta, 'relatorio.json'), encoding='utf8'))
    except Exception: rel = {}
    res = {'aula': aid, 'erro_teste': r.returncode != 0 or not rel, 'stderr': r.stderr[-300:]}
    for tela, d in rel.items():
        nova, antiga = 0, 0
        for c in d.get('cartoes', []):
            if not (c['cena_ok'] and c['chip_fora'] and c['frase_ok'] and not c['rola'] and not c['lateral']): nova += 1
        for q in d.get('perguntas', []):
            menor = [m for m in q['letra_menor'] if 'btn-problema' not in m]
            if q['letra_menor'] and not menor: antiga += 1
            if (not q['cena_ok'] or q['corpo_rola'] or not q['opcoes_acima_rodape'] or not q['opcoes_no_ecra'] or q['pilula_cobre']
                    or q['titulo_cobre'] or q['pagina_rola'] or menor or q['botoes_peq'] or q['lateral']): nova += 1
        res[tela] = {'cartoes': len(d.get('cartoes', [])), 'perguntas': len(d.get('perguntas', [])), 'falhas': nova,
                     'antiga_btn_problema': antiga, 'erros_js': [e for e in d.get('console', []) if not e.startswith('FALHA ')][:3],
                     'lateral': any(x.get('lateral') for x in d.get('cartoes', []) + d.get('perguntas', []))}
    linhas.append(res); print(json.dumps(res, ensure_ascii=False), flush=True)
json.dump(linhas, open(os.path.join(OUT, 'resumo_%s.json' % MID), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
