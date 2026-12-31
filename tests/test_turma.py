# Turma (Ciclo 470): regras do banco e telas do app, com pessoas fictícias e um PostgreSQL temporário.
# Executar após: python3 tools/build_web.py --repo dono/repositorio. Só uma parte: acrescente banco, telas ou aovivo.
import sys
from turma_servidor import Banco, Servidor

ok = 0


def check(cond, label):
    global ok
    assert cond, label
    ok += 1
    print('OK', label)


def nega(erro, f, label):
    try:
        f()
    except RuntimeError as e:
        return check(erro in str(e), f'{label} ({e})')
    raise AssertionError(label + ': passou')


def regras(B):
    P, cod = {}, {}
    for n in ('ana', 'bia', 'caio', 'davi', 'eva'):
        P[n] = B.conta()
        cod[n] = B.rpc(P[n], 'tm_criar', apelido=n.title(), avatar={'pele': 'p5', 'foto': {'img': 'x'}}, regras='1', maior=True)['codigo']
    R = lambda n, f, **a: B.rpc(P[n], f, **a)
    eid = lambda n: R(n, 'tm_estado')['id']
    check(all(len(c) == 20 for c in cod.values()) and len(set(cod.values())) == 5, 'conta: cada pessoa recebe um código só seu')
    check('foto' not in R('ana', 'tm_estado')['avatar'], 'conta: a foto da camiseta não é guardada')
    check(B.sql(f"select count(*) from turma.pessoas where chave like '%{cod['ana']}%'") == '0', 'conta: o código não fica legível no banco')
    x = B.conta()
    nega('idade', lambda: B.rpc(x, 'tm_criar', apelido='Novo', avatar=None, regras='1', maior=False), 'conta: só para maiores de 18')
    nega('sem_perfil', lambda: B.rpc(x, 'tm_estado'), 'conta: sem perfil não vê nada')
    # portas fechadas
    for papel, conta in (('anon', None), ('authenticated', None)):
        nega('permission denied' if papel == 'anon' else 'sem_conta', lambda: B.rpc(conta, 'tm_estado', papel=papel), f'acesso: {papel} sem conta é recusado')
    for t in ('pessoas', 'publicacoes', 'denuncias'):
        nega('permission denied', lambda: B.sql(f'set role authenticated; select * from turma.{t};'), f'acesso: a tabela {t} não abre direto')
    nega('permission denied', lambda: B.sql("set role authenticated; select turma.resumo('a');"), 'acesso: função interna não abre')
    check(B.sql("select count(*) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and proname like 'tm\\_%' and ((has_function_privilege('anon',p.oid,'execute') and proname<>'tm_mensagem' and proname not like 'tm\\_aovivo\\_%') or not prosecdef or not 'search_path=\"\"'=any(proconfig))") == '0', 'acesso: toda função tem dono, caminho fixo e nega visitante, menos a de mensagens e as do ao vivo')
    # grupo e convite
    g = R('ana', 'tm_grupo', nome='  Amigos \n do Parque ')
    G = R('ana', 'tm_estado')['grupos'][0]
    check(G['nome'] == 'Amigos do Parque' and G['dono'] and len(G['codigo']) == 8, 'grupo: quem cria cuida e tem o código')
    check(R('bia', 'tm_convite', codigo=G['codigo'].lower()[:4] + '-' + G['codigo'][4:])['nome'] == 'Amigos do Parque', 'convite: mostra o nome antes de entrar')
    nega('fora_do_grupo', lambda: R('bia', 'tm_feed', grupo=g), 'grupo: quem não entrou não vê o feed')
    nega('fora_do_grupo', lambda: R('bia', 'tm_publicar', grupo=g, texto='oi', dados={}), 'grupo: quem não entrou não publica')
    for n in ('bia', 'caio', 'davi'):
        R(n, 'tm_entrar', codigo=G['codigo'])
    check(R('bia', 'tm_estado')['grupos'][0]['codigo'] is None, 'convite: só quem cuida vê o código')
    check(R('bia', 'tm_entrar', codigo=G['codigo']) == g and len(R('bia', 'tm_pessoas', grupo=g)) == 4, 'convite: entrar de novo não duplica')
    for _ in range(10):
        assert R('eva', 'tm_convite', codigo='ZZZZZZZZ') is None
    nega('muitas_tentativas', lambda: R('eva', 'tm_convite', codigo=G['codigo']), 'convite: 10 códigos errados travam por uma hora')
    # publicação: só entra o que está na lista
    d = {'esporte': 'run', 'metros': 5012.4, 'segundos': 1800, 'ritmo': 359, 'hr': 170, 'll': 'abc', 'lat': -29.6, 'traco': '[1]'}
    p = R('bia', 'tm_publicar', grupo=g, texto='Treino\u0000 leve'.replace('\u0000', '\n'), dados=d)
    f = R('ana', 'tm_feed', grupo=g)[0]
    check(f['dados'] == {'esporte': 'run', 'metros': 5012, 'segundos': 1800, 'ritmo': 359} and f['texto'] == 'Treino leve', 'publicar: batimentos, coordenadas e o que não está na lista são descartados')
    for ruim in ([1, 2, 3, 1001], [1, 2, 3, -29.68], [1, 2, 3, 'a'], [1, 2]):
        q = R('davi', 'tm_publicar', grupo=g, texto='x', dados={'traco': ruim})
        assert 'traco' not in R('davi', 'tm_feed', grupo=g)[0]['dados']
        R('davi', 'tm_apagar_publicacao', publicacao=q)
    check(True, 'publicar: traço fora do quadro de 0 a 1000 é descartado')
    nega('vazia', lambda: R('bia', 'tm_publicar', grupo=g, texto=' ', dados={}), 'publicar: vazia não passa')
    # incentivo
    R('ana', 'tm_incentivar', publicacao=p, tipo=1)
    R('ana', 'tm_incentivar', publicacao=p, tipo=2)
    f = R('ana', 'tm_feed', grupo=g)[0]
    check(f['incentivos'] == 1 and f['dei'] == 2, 'incentivo: um por pessoa, e dá para trocar')
    nega('sem_permissao', lambda: R('bia', 'tm_incentivar', publicacao=p, tipo=1), 'incentivo: não vale para si')
    nega('nao_achei', lambda: R('eva', 'tm_incentivar', publicacao=p, tipo=1), 'incentivo: de fora do grupo não vale')
    # denúncia
    R('caio', 'tm_denunciar', publicacao=p, motivo='ofensa')
    R('caio', 'tm_denunciar', publicacao=p, motivo='spam')
    check(not R('caio', 'tm_feed', grupo=g) and len(R('davi', 'tm_feed', grupo=g)) == 1, 'denúncia: some na hora para quem denunciou')
    R('davi', 'tm_denunciar', publicacao=p, motivo='ofensa')
    check(not R('ana', 'tm_feed', grupo=g) and R('bia', 'tm_feed', grupo=g)[0]['analise'], 'denúncia: com duas pessoas some para todos até alguém conferir')
    D = R('ana', 'tm_denuncias', grupo=g)
    check(D[0]['vezes'] == 2 and 'quem' not in D[0] and R('ana', 'tm_estado')['grupos'][0]['denuncias'] == 1, 'denúncia: quem cuida vê, sem saber quem denunciou')
    nega('sem_permissao', lambda: R('bia', 'tm_denuncias', grupo=g), 'denúncia: os outros não veem a lista')
    nega('sem_permissao', lambda: R('bia', 'tm_manter', publicacao=p), 'denúncia: o autor não se absolve')
    R('ana', 'tm_manter', publicacao=p)
    check(len(R('ana', 'tm_feed', grupo=g)) == 1 and not R('ana', 'tm_denuncias', grupo=g), 'denúncia: mantida, volta para o grupo')
    pa = R('ana', 'tm_publicar', grupo=g, texto='da dona', dados={})
    R('bia', 'tm_denunciar', publicacao=pa, motivo='outro')
    nega('sem_permissao', lambda: R('ana', 'tm_manter', publicacao=pa), 'denúncia: quem cuida não absolve a própria publicação')
    R('ana', 'tm_apagar_publicacao', publicacao=pa)
    check(B.sql("select texto||situacao from turma.denuncias where publicacao is null") == 'da dononova'.replace('dono', 'dona'), 'denúncia: a cópia continua se o autor apagar')
    nega('sem_permissao', lambda: R('caio', 'tm_apagar_publicacao', publicacao=p), 'apagar: só o autor ou quem cuida')
    # bloqueio nos dois sentidos
    R('bia', 'tm_bloquear', pessoa=eid('caio'), sim=True)
    pc = R('caio', 'tm_publicar', grupo=g, texto='do caio', dados={})
    ve = lambda n: {i['id'] for i in R(n, 'tm_feed', grupo=g)}
    check(pc not in ve('bia') and pc in ve('ana') and p not in ve('caio') and len(R('caio', 'tm_pessoas', grupo=g)) == 3, 'bloqueio: um não vê mais o outro')
    nega('nao_achei', lambda: R('caio', 'tm_incentivar', publicacao=p, tipo=0), 'bloqueio: também impede o incentivo')
    nega('nao_achei', lambda: R('eva', 'tm_bloquear', pessoa=eid('ana'), sim=True), 'bloqueio: não serve para descobrir pessoas de fora')
    check(R('bia', 'tm_estado')['bloqueados'][0]['apelido'] == 'Caio', 'bloqueio: aparece na lista de quem bloqueou')
    R('bia', 'tm_bloquear', pessoa=eid('caio'), sim=False)
    check(pc in ve('bia'), 'bloqueio: dá para desfazer')
    # semana
    hoje = B.sql("select (now() at time zone 'America/Sao_Paulo')::date")
    R('ana', 'tm_dias', dias=[hoje])
    check(R('ana', 'tm_semana', grupo=g) == [] and B.sql('select count(*) from turma.dias') == '0', 'ranking: sem ligar, nenhum dia é guardado')
    R('ana', 'tm_ranking', grupo=g, sim=True)
    R('ana', 'tm_dias', dias=[hoje, hoje, '2020-01-01', '2099-01-01'])
    s = R('bia', 'tm_semana', grupo=g)
    check([(x['apelido'], x['pontos']) for x in s] == [('Ana', 10)], 'ranking: 10 pontos por dia desta semana, sem repetir')
    R('ana', 'tm_ranking', grupo=g, sim=False)
    check(B.sql('select count(*) from turma.dias') == '0', 'ranking: ao desligar, os dias somem')
    # dupla
    X = lambda n: R(n, 'tm_dupla')
    seg = B.sql('select turma.segunda()')
    ant = B.sql('select turma.segunda() - 7')
    check(X('ana') is None, 'dupla: sem convite, não existe')
    nega('meta', lambda: R('ana', 'tm_dupla_criar', meta=6), 'dupla: a meta vai de 2 a 5 dias')
    k = R('ana', 'tm_dupla_criar', meta=3)
    check(len(k) == 8 and X('ana')['codigo'] == k and X('ana')['par'] is None, 'dupla: o convite espera a outra pessoa')
    nega('ja_tem_dupla', lambda: R('ana', 'tm_dupla_criar', meta=3), 'dupla: uma por pessoa')
    nega('propria', lambda: R('ana', 'tm_dupla_aceitar', codigo=k), 'dupla: ninguém aceita o próprio convite')
    R('eva', 'tm_dupla_criar', meta=2)
    B.sql('delete from turma.tentativas')
    q = R('eva', 'tm_dupla_convite', codigo=k.lower())
    check(q['apelido'] == 'Ana' and q['meta'] == 3 and 'foto' not in (q['avatar'] or {}), 'dupla: mostra quem convidou e a meta antes de aceitar')
    check(R('eva', 'tm_dupla_aceitar', codigo=k) is True and X('eva')['par']['apelido'] == 'Ana' and X('ana')['par']['apelido'] == 'Eva' and X('ana')['codigo'] is None, 'dupla: aceitar troca o convite que estava sem resposta')
    check(R('bia', 'tm_dupla_aceitar', codigo=k) is False, 'dupla: o código vale uma vez')
    R('bia', 'tm_dupla_criar', meta=2)
    nega('ja_tem_dupla', lambda: R('eva', 'tm_dupla_aceitar', codigo=X('bia')['codigo']), 'dupla: quem já tem dupla não entra em outra')
    R('bia', 'tm_dupla_sair')
    D = lambda n, dias, antes=0, semana=seg: R(n, 'tm_dupla_dias', semana=semana, dias=dias, antes=antes)
    D('ana', 3, 7)
    check(X('eva')['par']['dias'] == 3 and X('eva')['dias'] == 0 and X('eva')['semanas'] == 0, 'dupla: a outra pessoa vê só quantos dias')
    check(set(X('eva')['par']) == {'id', 'apelido', 'avatar', 'dias', 'mandou'}, 'dupla: nada além de apelido, avatar, dias e incentivo')
    D('eva', 2)
    check(X('ana')['semanas'] == 0, 'dupla: com a meta de uma só, a semana ainda não conta')
    D('eva', 3)
    D('eva', 4)
    D('ana', 3)
    check(X('ana')['semanas'] == X('eva')['semanas'] == 1, 'dupla: as duas cumpriram, a semana conta uma vez')
    D('eva', 1)
    check(X('ana')['semanas'] == 1, 'dupla: apagar uma atividade não tira a semana conquistada')
    D('eva', 7, 7, ant)
    check(X('eva')['dias'] == 1 and B.sql('select count(*) from turma.dupla_semanas') == '1', 'dupla: semana trocada ou de antes da dupla não entra')
    B.sql("update turma.duplas set inicio = inicio - 70; insert into turma.dupla_semanas(dupla, semana, dias_a) select id, turma.segunda() - 7, 3 from turma.duplas; insert into turma.dupla_semanas(dupla, semana) select id, turma.segunda() - 35 from turma.duplas;")
    D('eva', 0, 3)
    check(X('ana')['semanas'] == 2 and B.sql('select count(*) from turma.dupla_semanas') == '2', 'dupla: domingo conta mesmo abrindo na segunda, semana parada não zera, e as antigas somem')
    R('ana', 'tm_dupla_incentivar', tipo=2)
    D('ana', 3)
    check(X('eva')['par']['mandou'] == 2 and X('ana')['dei'] == 2 and X('eva')['dei'] is None, 'dupla: o incentivo chega para a outra pessoa')
    R('eva', 'tm_dupla_meta', meta=2)
    check(X('ana')['meta'] == 2, 'dupla: qualquer uma ajusta a meta')
    nega('nao_achei', lambda: R('davi', 'tm_dupla_incentivar', tipo=1), 'dupla: sem dupla, não há a quem incentivar')
    R('eva', 'tm_bloquear', pessoa=eid('ana'), sim=True)
    check(X('ana') is None and X('eva') is None and B.sql('select count(*) from turma.dupla_semanas') == '0', 'dupla: bloquear desfaz e apaga tudo')
    k = R('ana', 'tm_dupla_criar', meta=2)
    check(R('eva', 'tm_dupla_aceitar', codigo=k) is False, 'dupla: convite de pessoa bloqueada não abre')
    R('eva', 'tm_bloquear', pessoa=eid('ana'), sim=False)
    check(R('eva', 'tm_dupla_aceitar', codigo=k) is True, 'dupla: dá para refazer')
    # duelo
    L = lambda n: R(n, 'tm_duelos')
    cria = lambda n, tipo='km', esporte='run', metros=None, prazo=0: R(n, 'tm_duelo_criar', tipo=tipo, esporte=esporte, metros=metros, prazo=prazo)
    env = lambda n, i, t, g=False: R(n, 'tm_duelo_treinos', duelo=i, treinos=t, gravando=g)
    vivo = lambda n, *t: R(n, 'tm_duelo_vivo', dia=hoje, vivos=[{'duelo': i, 'valor': x, 'metros': m, 'segundos': s} for i, x, m, s in t])
    for ruim in (dict(tipo='outro'), dict(tipo='tempo'), dict(tipo='pontos'), dict(prazo=30), dict(metros=3000)):
        nega('check constraint', lambda: cria('ana', **ruim), f'duelo: combinação inválida não passa {ruim}')
    k = cria('ana')
    check(L('ana')[0]['codigo'] == k and L('ana')[0]['par'] is None and L('ana')[0]['fim'] is None, 'duelo: o convite espera a outra pessoa')
    nega('propria', lambda: R('ana', 'tm_duelo_aceitar', codigo=k), 'duelo: ninguém aceita o próprio desafio')
    q = R('eva', 'tm_duelo_convite', codigo=k.lower())
    check(q['apelido'] == 'Ana' and q['tipo'] == 'km' and q['esporte'] == 'run', 'duelo: mostra o desafio antes de aceitar')
    check(R('eva', 'tm_duelo_aceitar', codigo=k) is True and R('bia', 'tm_duelo_aceitar', codigo=k) is False, 'duelo: o código vale uma vez')
    d = L('eva')[0]
    i = d['id']
    check(d['par']['apelido'] == 'Ana' and d['codigo'] is None and B.sql("select extract(isodow from fim at time zone 'America/Sao_Paulo')||'|'||(fim at time zone 'America/Sao_Paulo')::time||'|'||(fim > now() + interval '1 day' or extract(isodow from now() at time zone 'America/Sao_Paulo') < 7) from turma.duelos") == '1|00:00:00|true', 'duelo: até domingo, à meia-noite de Brasília')
    env('ana', i, [{'dia': hoje, 'valor': 5000}, {'dia': hoje, 'valor': 1200, 'lat': 1}, {'dia': '2020-01-01', 'valor': 9000}, {'dia': hoje, 'valor': 500000}, {'dia': hoje, 'valor': -5}])
    check(L('eva')[0]['par']['valor'] == 6200 and L('ana')[0]['eu'] == 6200, 'duelo: soma os treinos; os de fora do prazo e os impossíveis ficam de fora')
    check(env('ana', i, [{'dia': hoje, 'valor': 5000}]) is False, 'duelo: antes do prazo, o servidor espera mais treinos')
    check(L('eva')[0]['par']['valor'] == 5000, 'duelo: treino apagado sai do placar')
    r = vivo('eva', (i, 4900, 4900, 1500))
    check(r == [{'id': i, 'valor': 5000, 'msg': None, 'em': None, 'vivo': False, 'metros': None, 'segundos': None, 'idade': None}], 'duelo ao vivo: a resposta traz só os números do outro')
    vivo('eva', (i, 5080, None, None))
    r = vivo('ana')
    check(r[0]['valor'] == 5080 and r[0]['vivo'] is True and r[0]['metros'] is None and L('ana')[0]['par']['vivo'], 'duelo ao vivo: o outro vê na hora, e o treino em andamento é um só')
    env('eva', i, [], True)
    check(vivo('ana')[0]['valor'] == 5080, 'duelo ao vivo: mandar os treinos salvos não apaga o que está em andamento')
    B.sql("update turma.duelo_treinos set atual = now() - interval '2 minutes' where vivo")
    check(vivo('ana')[0]['vivo'] is False and vivo('ana')[0]['valor'] == 5080, 'duelo ao vivo: sem sinal, deixa de aparecer como treinando, e o placar fica')
    env('eva', i, [{'dia': hoje, 'valor': 5100}])
    check(vivo('ana')[0]['valor'] == 5100, 'duelo ao vivo: ao salvar, vale o treino pronto')
    R('ana', 'tm_duelo_mensagem', duelo=i, msg=1)
    check(vivo('eva')[0]['msg'] == 1 and vivo('eva')[0]['em'] and vivo('ana')[0]['msg'] is None, 'duelo: a mensagem pronta chega para a outra pessoa')
    nega('espera', lambda: R('ana', 'tm_duelo_mensagem', duelo=i, msg=2), 'duelo: uma mensagem a cada 15 segundos')
    nega('msg', lambda: R('eva', 'tm_duelo_mensagem', duelo=i, msg=8), 'duelo: só mensagens da lista')
    for f, a in (('tm_duelo_mensagem', dict(duelo=i, msg=1)), ('tm_duelo_revanche', dict(duelo=i))):
        nega('sem_duelo', lambda: R('bia', f, **a), f'duelo: quem é de fora não mexe ({f})')
    env('bia', i, [{'dia': hoje, 'valor': 9000}])
    vivo('bia', (i, 9000, None, None))
    R('bia', 'tm_duelo_sair', duelo=i)
    check(L('bia') == [] and B.sql('select count(*) from turma.duelo_treinos') == '2' and L('ana')[0]['par']['valor'] == 5100, 'duelo: quem é de fora não vê, não soma e não apaga')
    # pontos e tempo
    j = R('eva', 'tm_duelo_aceitar', codigo=cria('ana', 'pontos', None, prazo=7)) and next(x for x in L('ana') if x['tipo'] == 'pontos')['id']
    env('ana', j, [{'dia': hoje, 'valor': 90}, {'dia': hoje, 'valor': 60}, {'dia': hoje, 'valor': 200}])
    check(next(x for x in L('eva') if x['id'] == j)['par']['valor'] == 120, 'duelo por pontos: no máximo 120 por dia')
    t = R('eva', 'tm_duelo_aceitar', codigo=cria('ana', 'tempo', 'run', 3000, 1)) and next(x for x in L('ana') if x['tipo'] == 'tempo')['id']
    check(next(x for x in L('ana') if x['id'] == t)['eu'] is None and B.sql(f"select (fim at time zone 'America/Sao_Paulo')::date - '{hoje}'::date from turma.duelos where id='{t}'") == '1', 'duelo por tempo: começa sem tempo; "só hoje" termina à meia-noite')
    env('ana', t, [{'dia': hoje, 'valor': 1100}, {'dia': hoje, 'valor': 1062}, {'dia': hoje, 'valor': 200}])
    vivo('eva', (t, None, 1200, 400))
    r = next(x for x in vivo('ana') if x['id'] == t)
    check(r['valor'] is None and r['metros'] == 1200 and r['segundos'] == 400 and next(x for x in vivo('eva') if x['id'] == t)['valor'] == 1062, 'duelo por tempo: vale o melhor, tempo impossível não entra, e o andamento aparece ao vivo')
    nega('limite_duelos', lambda: cria('ana'), 'duelo: até 3 ao mesmo tempo')
    # fim, resultado e revanche
    nega('sem_duelo', lambda: R('ana', 'tm_duelo_revanche', duelo=i), 'duelo: revanche só depois do fim')
    B.sql(f"update turma.duelos set inicio = now() - interval '3 days', fim = now() - interval '1 minute' where id = '{i}'")
    env('ana', i, [{'dia': hoje, 'valor': 5300}])
    check(L('eva')[-1]['fechado'] is False and next(x for x in L('eva') if x['id'] == i)['par']['valor'] == 5300, 'duelo: depois do fim, o que faltava ainda entra')
    env('eva', i, [{'dia': hoje, 'valor': 5100}], True)
    check(not any(x['fechado'] for x in L('ana')), 'duelo: espera quem ainda está gravando')
    check(env('eva', i, [{'dia': hoje, 'valor': 5100}]) is True, 'duelo: depois do prazo, o servidor confirma que recebeu tudo')
    env('eva', i, [{'dia': hoje, 'valor': 50000}])
    d = next(x for x in L('ana') if x['id'] == i)
    check(d['fechado'] and d['eu'] == 5300 and d['par']['valor'] == 5100 and i not in [x['id'] for x in vivo('ana')], 'duelo: com os treinos das duas pessoas, o resultado sai e não muda mais')
    B.sql(f"update turma.duelos set visto_a = false, fim = now() - interval '13 hours' where id = '{i}'")
    check(next(x for x in L('ana') if x['id'] == i)['fechado'], 'duelo: se um celular não voltar, fecha sozinho em 12 horas')
    R('ana', 'tm_duelo_revanche', duelo=i)
    nega('ja_chamou', lambda: R('eva', 'tm_duelo_revanche', duelo=i), 'revanche: um pedido de cada vez')
    d = next(x for x in L('eva') if x['chamado'])
    check(d['par']['apelido'] == 'Ana' and d['codigo'] and R('bia', 'tm_duelo_convite', codigo=d['codigo']) is None, 'revanche: aparece direto para a outra pessoa, e só para ela')
    check(R('eva', 'tm_duelo_aceitar', codigo=d['codigo']) is True and sum(not x['fechado'] for x in L('ana')) == 3, 'revanche: aceita, começa outro duelo')
    R('eva', 'tm_duelo_sair', duelo=j)
    check(j not in [x['id'] for x in L('ana')], 'duelo: quem sai apaga para as duas pessoas')
    R('eva', 'tm_bloquear', pessoa=eid('ana'), sim=True)
    check(L('ana') == [] and B.sql('select count(*) from turma.duelo_treinos') == '0', 'duelo: bloquear apaga todos')
    R('eva', 'tm_bloquear', pessoa=eid('ana'), sim=False)
    # treino marcado
    hora = lambda x: B.sql(f"select now() + interval '{x}'")
    marca = lambda n, **a: R(n, 'tm_marcado_criar', **{**dict(grupo=None, nome='Longão', metros=5000, mapa=1, largada=hora('1 day'), semanal=False, esporte='run'), **a})
    um = lambda n, i: R(n, 'tm_marcado', marcado=i)
    ir = lambda n, i, c=None, vai=True, e='run': R(n, 'tm_marcado_ir', marcado=i, codigo=c, vai=vai, esporte=e)
    anda = lambda n, i, m=0, s=0, f=None, x=False: {p['id']: p for p in R(n, 'tm_marcado_vivo', marcado=i, metros=m, segundos=s, chegou=f, saiu=x)['pessoas'] or []}
    em = lambda i, x: B.sql(f"update turma.marcados set largada = now() + interval '{x}' where id = '{i}'")
    nega('data', lambda: marca('ana', largada=hora('-1 hour')), 'marcado: não dá para marcar no passado')
    nega('fora_do_grupo', lambda: marca('eva', grupo=g), 'marcado: só quem é do grupo marca no grupo')
    nega('check constraint', lambda: marca('ana', metros=100), 'marcado: distância mínima de 1 km')
    m = marca('ana', grupo=g)
    d = R('bia', 'tm_marcados')[0]
    check(d['id'] == m and d['vai'] is None and d['vao'] == 1 and d['codigo'] is None and d['pessoas'][0]['apelido'] == 'Ana', 'marcado no grupo: todos do grupo veem')
    check(R('eva', 'tm_marcados') == [], 'marcado no grupo: quem é de fora não vê')
    nega('sem_marcado', lambda: um('eva', m), 'marcado: quem é de fora não abre')
    nega('sem_marcado', lambda: ir('eva', m), 'marcado: quem é de fora não entra')
    R('ana', 'tm_marcado_sair', marcado=m)
    check(R('bia', 'tm_marcados') == [], 'marcado: quem marcou cancela para todos')
    m = marca('ana')
    k = um('ana', m)['codigo']
    q = R('eva', 'tm_marcado_convite', codigo=k.lower())
    check(q['nome'] == 'Longão' and q['metros'] == 5000 and q['vao'] == 1, 'marcado por convite: mostra o treino antes de responder')
    ir('eva', m, k, e='wheel')
    ir('bia', m, k, vai=False)
    check(um('eva', m)['vao'] == 2 and um('eva', m)['esporte'] == 'wheel' and um('bia', m)['vai'] is False, 'marcado: quem vai e quem não pode')
    nega('atrasado', lambda: anda('eva', m), 'marcado: um dia antes, a largada ainda não abriu')
    em(m, '10 minutes')
    check(list(anda('ana', m, 900, 100)) == [] and um('eva', m)['pessoas'][0]['pronto'] and um('eva', m)['pessoas'][0]['metros'] == 0, 'marcado: antes da hora, entra na largada, mas nada conta')
    nega('sem_marcado', lambda: anda('bia', m), 'marcado: quem disse que não vai não larga')
    em(m, '-10 minutes')
    anda('eva', m, 1500, 500)
    x = anda('ana', m, 2000, 600)[eid('eva')]
    check(x['metros'] == 1500 and x['vivo'] and set(x) == {'id', 'metros', 'segundos', 'chegou', 'saiu', 'msg', 'em', 'vivo', 'idade'}, 'marcado ao vivo: vem só a quilometragem de cada pessoa')
    R('ana', 'tm_marcado_mensagem', marcado=m, msg=3)
    check(anda('eva', m, 1600, 520)[eid('ana')]['msg'] == 3, 'marcado: a mensagem chega para todos')
    nega('espera', lambda: R('ana', 'tm_marcado_mensagem', marcado=m, msg=1), 'marcado: uma mensagem a cada 15 segundos')
    em(m, '-20 minutes')
    ir2 = lambda: ir('davi', m, k)
    nega('sem_marcado', ir2, 'marcado: depois de 15 minutos, o convite não abre mais')
    anda('ana', m, 4000, 1200, 1100)
    check(um('ana', m)['pessoas'][0]['chegou'] is None, 'marcado: só chega quem fez a distância')
    anda('ana', m, 5010, 1500, 1498)
    anda('ana', m, 5400, 1600, 1200)
    check(um('ana', m)['pessoas'][0]['chegou'] == 1498 and not um('ana', m)['fechado'], 'marcado: a chegada vale uma vez, e o resultado espera quem falta')
    anda('eva', m, 3200, 1700, None, True)
    d = um('eva', m)
    check(d['fechado'] and [p['apelido'] for p in d['pessoas']] == ['Ana', 'Eva'] and d['pessoas'][1]['metros'] == 3200, 'marcado: quem parou antes entra no resultado com o que fez')
    B.sql(f"update turma.marcados set semanal = true, largada = now() - interval '9 days' where id = '{m}'")
    L2 = R('eva', 'tm_marcados')
    R('ana', 'tm_marcados')
    check(len(L2) == 2 and L2[0]['semanal'] and L2[0]['codigo'] == k and L2[0]['vai'] is None and L2[0]['vao'] == 1 and L2[1]['fechado'] and B.sql(f"select extract(epoch from (select largada from turma.marcados where semanal) - largada)/86400 from turma.marcados where id='{m}'").startswith('14') and B.sql('select count(*) from turma.marcados') == '2', 'marcado toda semana: a próxima data nasce uma vez, no mesmo dia e hora, e cada pessoa responde de novo')
    R('eva', 'tm_bloquear', pessoa=eid('ana'), sim=True)
    check(R('eva', 'tm_marcados') == [], 'marcado: bloquear esconde os treinos da pessoa')
    R('eva', 'tm_bloquear', pessoa=eid('ana'), sim=False)
    for _ in range(4):
        marca('ana')
    nega('limite_marcados', lambda: marca('ana'), 'marcado: até 5 abertos por pessoa')
    marca('bia', grupo=g)
    # liga: níveis, pontos, temporada e ranking (Ciclos 572 e 573)
    B.sql('delete from turma.marcados; delete from turma.duelos')
    liga = lambda n: R(n, 'tm_liga')
    niv = lambda n, e='run': next((x for x in liga(n)['niveis'] if x['esporte'] == e), None)
    check(liga('ana') is None, 'liga: só participa quem entra')
    nega('faixa', lambda: R('ana', 'tm_liga_entrar', faixa='x', cidade=None, aparece=False), 'liga: a faixa é escolhida pela pessoa')
    for n, fx in (('ana', 'f'), ('bia', 'm'), ('eva', 'm')):
        R(n, 'tm_liga_entrar', faixa=fx, cidade='  Santa   Maria ', aparece=n == 'bia')
    B.sql("update turma.liga_pessoas set desde = now() - interval '1 year'")
    d = liga('ana')
    check(d['temporada']['nome'] == 'Temporada Fundadores' and d['temporada']['fim'] is None and d['cidade'] == 'Santa Maria' and d['niveis'] == [], 'temporada: a primeira fica aberta, sem data para acabar')
    semana = lambda: B.sql("update turma.liga_resultados set em = em - interval '7 days'")

    def corre(tempos, m=5000, e='run'):
        i = marca('ana', metros=m, esporte=e)
        c = um('ana', i)['codigo']
        for n in tempos:
            if n != 'ana':
                ir(n, i, c, e=e)
        em(i, '-9 hours')
        for n, t in tempos.items():
            B.sql(f"update turma.marcado_pessoas set pronto = now(), saiu = true, metros = {m}, segundos = {t}, chegou = {t} where marcado = '{i}' and pessoa = '{eid(n)}'")
        return i

    def duelo(x, y, a, b, tipo='tempo'):
        c = R(x, 'tm_duelo_criar', tipo=tipo, esporte='run', metros=5000, prazo=1)
        R(y, 'tm_duelo_aceitar', codigo=c)
        i = B.sql('select id from turma.duelos where not apurado and b is not null')
        for n, v in ((x, a), (y, b)):
            if v is not None:
                B.sql(f"insert into turma.duelo_treinos(duelo, pessoa, dia, valor) values ('{i}', '{eid(n)}', current_date, {v})")
        B.sql(f"update turma.duelos set fim = now() - interval '13 hours', inicio = now() - interval '14 hours' where id = '{i}'")
        return i
    corre({'ana': 1700, 'bia': 1640})
    corre({'ana': 1690, 'bia': 1630})
    check(niv('ana')['pelotao'] is None and liga('ana')['semana'] == 2 and niv('bia')['pelotao'] is None, 'classificação: com duas disputas, ainda sem pelotão')
    corre({'ana': 1680, 'bia': 1620})
    a, b = niv('ana'), niv('bia')
    check((a['pelotao'], a['divisao'], a['pontos']) == (2, 1, 0) and (b['pelotao'], b['divisao']) == (2, 2), f'classificação: a média das três diz o pelotão e a divisão, cada pessoa na sua faixa {a} {b}')
    corre({'ana': 1500})
    check(liga('ana')['semana'] == 3 and liga('ana')['feitos'][0]['evento'] == 'semana' and niv('ana')['pontos'] == 0, 'semana: só três disputas valem pontos')
    semana()
    i = duelo('bia', 'ana', 1600, 1660)
    b = liga('bia')['feitos'][0]
    check(b['delta'] == 40 and b['com'] == 'Ana' and b['ganho'] == 30 and niv('bia')['pontos'] == 40, f'pontos: vencer vale 25, e melhorar o próprio tempo, 15 {b}')
    check(liga('ana')['feitos'][0]['vitoria'] == -1 and niv('ana')['pontos'] == 0, 'pontos: não ficam abaixo de zero')
    check(liga('bia')['semana'] == 1 and niv('bia')['pontos'] == 40, 'pontos: cada disputa conta uma vez')
    duelo('bia', 'ana', 40, 0, 'evol')
    check(niv('bia')['pontos'] == 80 and liga('bia')['feitos'][0]['ritmo'] is None, 'evolução: vence quem melhora mais o próprio tempo, sem mandar o tempo')
    i = duelo('bia', 'ana', 1620, 1700)
    R('ana', 'tm_duelo_sair', duelo=i)
    b = niv('bia')
    check((b['pelotao'], b['divisao'], b['pontos']) == (2, 1, 20) and liga('bia')['feitos'][0]['evento'] == 'divisao', f'pontos: com 100, sobe de divisão, e apagar o duelo não desfaz {b}')
    semana()
    duelo('bia', 'ana', None, 1700)
    check(liga('bia')['semana'] == 0, 'duelo: sem resultado dos dois lados, não vale')
    # aviso e descida
    for t in (1850, 1860):
        corre({'bia': t})
    b = niv('bia')
    check(b['abaixo'] == 2 and b['pelotao'] == 2 and liga('bia')['feitos'][0]['evento'] == 'aviso' and b['pontos'] == 20, 'descida: avisa antes, e treino em grupo não tira pontos')
    R('bia', 'tm_liga_pausa', esporte='run', sim=True)
    corre({'bia': 1900})
    check(niv('bia')['abaixo'] == 2 and niv('bia')['pelotao'] == 2 and liga('bia')['feitos'][0]['evento'] == 'pausa', 'pausa: nada muda até voltar')
    R('bia', 'tm_liga_pausa', esporte='run', sim=False)
    check(niv('bia')['abaixo'] == 0, 'pausa: ao voltar, a conta começa do zero')
    semana()
    for t in (1850, 1860, 1870):
        corre({'bia': t})
    b = niv('bia')
    check((b['pelotao'], b['divisao'], b['pontos'], b['abaixo']) == (1, 1, 50, 0) and liga('bia')['feitos'][0]['evento'] == 'desceu', f'descida: só na terceira seguida {b}')
    # prova de subida
    prova = lambda n, t, u: R(n, 'tm_liga_prova', esporte='run', segundos=t, ref=u)
    U = lambda: B.sql('select gen_random_uuid()')
    nega('sem_prova', lambda: prova('bia', 1500, U()), 'prova de subida: só com 100 pontos na divisão I')
    B.sql(f"update turma.liga set pontos = 95 where pessoa = '{eid('bia')}'")
    semana()
    duelo('bia', 'ana', 1810, 1820)
    b = niv('bia')
    check(b['prova'] and b['tentativas'] == 3 and b['pontos'] == 100 and b['pelotao'] == 1, f'prova de subida: libera com 100 pontos {b}')
    u = U()
    check(prova('bia', 1801, u) == 'tentou' and prova('bia', 1801, u) == 'tentou' and niv('bia')['tentativas'] == 2, 'prova de subida: a mesma tentativa conta uma vez')
    check(prova('bia', 1900, U()) == 'tentou' and prova('bia', 1900, U()) == 'naopassou' and niv('bia')['pontos'] == 70 and niv('bia')['divisao'] == 1, 'prova de subida: depois de três, continua com 70 pontos')
    B.sql(f"update turma.liga set pontos = 100, prova = true, tentativas = 3 where pessoa = '{eid('bia')}'")
    check(prova('bia', 1500, U()) == 'passou' and (niv('bia')['pelotao'], niv('bia')['divisao'], niv('bia')['pontos']) == (2, 3, 0), 'prova de subida: no tempo, entra no pelotão seguinte')
    B.sql(f"update turma.liga set divisao = 1, pontos = 100, prova = true, tentativas = 3 where pessoa = '{eid('bia')}'")
    i = corre({'bia': 1450, 'ana': 1600})
    x = {p['apelido']: p for p in um('bia', i)['pessoas']}
    check(niv('bia')['pelotao'] == 3 and x['Bia']['nivel']['pelotao'] == 3 and x['Ana']['ganho'] > 0 and x['Bia']['ganho'] > 0, 'prova de subida: também vale em treino marcado, e o resultado mostra nível e evolução')
    # rival, ranking e desafio direto
    x = next(p for p in liga('ana')['gente'] if p['esporte'] == 'run')
    check(x['apelido'] == 'Bia' and x['rival'] is True and set(x) == {'id', 'apelido', 'avatar', 'esporte', 'rival', 'pelotao', 'divisao', 'pontos', 'moldura', 'fundador'}, 'rival: sai dos meus grupos, sem mostrar faixa, cidade ou tempo')
    rk = lambda n, o, gr=None: [p['apelido'] for p in R(n, 'tm_liga_ranking', esporte='run', onde=o, grupo=gr)]
    check(rk('ana', 'turma', g) == ['Bia', 'Ana'] and rk('ana', 'brasil') == ['Bia', 'Ana'] and rk('bia', 'brasil') == ['Bia'] and rk('bia', 'cidade') == ['Bia'], 'ranking: cidade e Brasil só mostram quem quis aparecer')
    nega('fora_do_grupo', lambda: rk('eva', 'turma', g), 'ranking: o da Turma é só do grupo')
    # denunciar e bloquear a partir do ranking aberto, sem grupo em comum
    den = lambda n, x, m='ofensa': R(n, 'tm_denunciar_pessoa', pessoa=eid(x), motivo=m)
    R('bia', 'tm_liga_entrar', faixa='m', cidade='', aparece=False)
    nega('sem_pessoa', lambda: den('eva', 'bia'), 'denunciar pessoa: não serve para descobrir quem não aparece')
    nega('nao_achei', lambda: R('eva', 'tm_bloquear', pessoa=eid('bia'), sim=True), 'bloqueio: quem não aparece no ranking continua fora')
    R('bia', 'tm_liga_entrar', faixa='m', cidade='Santa Maria', aparece=True)
    check(R('eva', 'tm_liga_ranking', esporte='run', onde='brasil', grupo=None)[0]['id'] == eid('bia'), 'ranking: traz quem denunciar ou bloquear')
    den('eva', 'bia')
    den('eva', 'bia', 'spam')
    check(B.sql('select count(*)||min(motivo)||min(apelido)||min(situacao) from turma.denuncias_pessoas') == '1spamBianova', 'denunciar pessoa: uma por pessoa, com o apelido da hora')
    nega('sem_pessoa', lambda: den('eva', 'eva'), 'denunciar pessoa: não vale para si')
    nega('check', lambda: den('eva', 'bia', 'nada'), 'denunciar pessoa: motivo da lista')
    R('eva', 'tm_bloquear', pessoa=eid('bia'), sim=True)
    check(rk('eva', 'brasil') == [], 'bloqueio: some do ranking do Brasil')
    den('eva', 'bia')
    R('eva', 'tm_bloquear', pessoa=eid('bia'), sim=False)
    B.sql('delete from turma.denuncias_pessoas')
    des = lambda n, x: R(n, 'tm_liga_desafiar', pessoa=eid(x), esporte='run', tipo='evol', metros=5000, prazo=0)
    nega('sem_permissao', lambda: des('ana', 'eva'), 'desafio direto: só para quem está no mesmo grupo')
    des('ana', 'bia')
    check(any(q['chamado'] and q['tipo'] == 'evol' for q in R('bia', 'tm_duelos')), 'desafio direto: aparece para a outra pessoa')
    nega('ja_chamou', lambda: des('bia', 'ana'), 'desafio direto: um de cada vez')
    # fim da temporada
    nega('14 dias', lambda: B.sql('select turma.encerra(current_date + 3)'), 'temporada: encerrar exige avisar 14 dias antes')
    B.sql('select turma.encerra(current_date + 30)')
    check(liga('ana')['temporada']['fim'] is None, 'temporada: longe do fim, sem contagem')
    B.sql("update turma.temporadas set fim = now() + interval '10 days'")
    check(liga('ana')['temporada']['fim'] is not None, 'temporada: o aviso sai nas duas últimas semanas')
    B.sql("update turma.temporadas set fim = now() - interval '1 minute'")
    n0 = niv('bia')
    a = liga('bia')
    b = a['niveis'][0]
    check(a['temporada']['n'] == 2 and a['temporada']['fim'] and a['fins'][0]['nome'] == 'Temporada Fundadores' and a['fins'][0]['pelotao'] == 3 and (b['pelotao'], b['divisao'], b['pontos'], b['disputas']) == (3, 3, 0, 0), f'temporada: guarda como cada pessoa terminou e recomeça no mesmo pelotão {b}')
    check(R('ana', 'tm_liga_ranking', esporte='run', onde='brasil', grupo=None)[0]['fundador'] is True, 'prêmio: quem participou da Temporada Fundadores fica marcado')
    R('bia', 'tm_liga_sair')
    check(liga('bia') is None and B.sql(f"select count(*) from turma.liga_resultados where pessoa = '{eid('bia')}'") == '0', 'liga: sair apaga nível, resultados e prêmios')
    B.sql('delete from turma.duelos; delete from turma.marcados')
    marca('bia', grupo=g)
    R('ana', 'tm_duelo_criar', tipo='km', esporte='run', metros=None, prazo=7)
    k = R('ana', 'tm_dupla_criar', meta=2)
    R('eva', 'tm_dupla_aceitar', codigo=k)
    R('eva', 'tm_duelo_aceitar', codigo=cria('ana'))
    # celular novo
    novo = B.conta()
    check(B.rpc(novo, 'tm_recuperar', codigo='A' * 20) is False and B.rpc(novo, 'tm_recuperar', codigo=cod['caio'].lower()) is True, 'celular novo: o código devolve a conta')
    nega('sem_perfil', lambda: R('caio', 'tm_estado'), 'celular novo: o antigo perde o acesso')
    P['caio'] = novo
    # tirar, sair e apagar
    R('ana', 'tm_tirar', grupo=g, pessoa=eid('caio'))
    check(R('ana', 'tm_estado')['grupos'][0]['codigo'] != G['codigo'] and pc not in ve('ana'), 'tirar: as publicações saem e o convite muda')
    nega('sem_permissao', lambda: R('bia', 'tm_tirar', grupo=g, pessoa=eid('davi')), 'tirar: só quem cuida')
    R('ana', 'tm_apagar')
    check(R('bia', 'tm_estado')['grupos'][0]['dono'] and B.sql(f"select count(*) from auth.users where id='{P['ana']}'") == '0', 'apagar conta: some do banco, e o grupo passa para quem entrou primeiro')
    check(X('eva') is None and L('eva') == [], 'apagar conta: a dupla e os duelos vão junto')
    R('bia', 'tm_apagar')
    R('davi', 'tm_apagar')
    check(B.sql('select (select count(*) from turma.grupos)+(select count(*) from turma.publicacoes)+(select count(*) from turma.membros)+(select count(*) from turma.marcados)') == '0', 'apagar conta: sem ninguém, o grupo some inteiro')
    # limites
    g = R('eva', 'tm_grupo', nome='Limites')
    for i in range(20):
        R('eva', 'tm_publicar', grupo=g, texto=str(i), dados={})
    nega('limite_dia', lambda: R('eva', 'tm_publicar', grupo=g, texto='21', dados={}), 'limite: 20 publicações por dia')
    f = R('eva', 'tm_feed', grupo=g)
    check(len(f) == 20 and len(R('eva', 'tm_feed', grupo=g, antes=f[9]['criado'])) == 10, 'feed: vem em páginas')
    for i in range(4):
        R('eva', 'tm_grupo', nome=f'G{i}')
    nega('limite_grupos', lambda: R('eva', 'tm_grupo', nome='G5'), 'limite: 5 grupos por pessoa')

    # mensagens de "Problema ou sugestão": qualquer um grava, ninguém lê pela API
    M = lambda ref, **a: B.rpc(None, 'tm_mensagem', papel='anon', ref=ref, **{'tipo': 'ideia', 'texto': 'Oi', **a})
    r1 = '11111111-1111-4111-8111-111111111111'
    for _ in range(2):
        M(r1, texto=' Linha 1\nLinha\t2 ', contato='a@b.c\n', aparelho='App: x')
    check(B.sql("select count(*)||max(texto)||max(contato) from turma.mensagens") == '1Linha 1\nLinha 2a@b.c', 'mensagem: grava sem conta, e repetir a tentativa não duplica')
    nega('permission denied', lambda: B.sql('set role anon; select * from turma.mensagens;'), 'mensagem: ninguém lê pela API')
    nega('vazia', lambda: M('22222222-2222-4222-8222-222222222222', texto=' \n '), 'mensagem: vazia não passa')
    nega('tipo', lambda: M('22222222-2222-4222-8222-222222222222', tipo='outro'), 'mensagem: tipo desconhecido não passa')
    M('33333333-3333-4333-8333-333333333333', texto='a' * 5000)
    check(B.sql('select max(char_length(texto)) from turma.mensagens') == '1500', 'mensagem: texto longo é cortado')
    B.sql("update turma.mensagens set criado = now() - interval '400 days'; insert into turma.mensagens(ref, tipo, texto) select gen_random_uuid(), 'ideia', 'x' from generate_series(1, 299);")
    M('44444444-4444-4444-8444-444444444444')
    check(B.sql('select count(*) from turma.mensagens') == '300', 'mensagem: as de mais de 1 ano somem')
    nega('limite_dia', lambda: M('55555555-5555-4555-8555-555555555555'), 'mensagem: no máximo 300 por dia')
    B.sql('delete from turma.mensagens')


B = Banco()
try:
    if not {'telas', 'aovivo'} & set(sys.argv):
        regras(B)
    if not {'telas', 'banco'} & set(sys.argv):
        from aovivo_telas import aovivo
        aovivo(Servidor(B), check, nega)
    if not {'banco', 'aovivo'} & set(sys.argv):
        from turma_telas import telas
        telas(Servidor(B), check)
finally:
    B.fecha()
print(f'RESUMO: {ok} verificações aprovadas')
