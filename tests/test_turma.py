# Turma (Ciclo 470): regras do banco e telas do app, com pessoas fictícias e um PostgreSQL temporário.
# Executar após: python3 tools/build_web.py --repo dono/repositorio. Só uma parte: acrescente banco ou telas.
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
    check(B.sql("select count(*) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and proname like 'tm\\_%' and ((has_function_privilege('anon',p.oid,'execute') and proname<>'tm_mensagem') or not prosecdef or not 'search_path=\"\"'=any(proconfig))") == '0', 'acesso: toda função tem dono, caminho fixo e nega visitante, menos a de mensagens')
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
    check(X('eva') is None, 'apagar conta: a dupla vai junto')
    R('bia', 'tm_apagar')
    R('davi', 'tm_apagar')
    check(B.sql('select (select count(*) from turma.grupos)+(select count(*) from turma.publicacoes)+(select count(*) from turma.membros)') == '0', 'apagar conta: sem ninguém, o grupo some inteiro')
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
    if 'telas' not in sys.argv:
        regras(B)
    if 'banco' not in sys.argv:
        from turma_telas import telas
        telas(Servidor(B), check)
finally:
    B.fecha()
print(f'RESUMO: {ok} verificações aprovadas')
