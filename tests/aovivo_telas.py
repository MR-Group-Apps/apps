# Ao vivo na prova (Ciclo 670): banco, app e página de quem acompanha, com pessoa e prova fictícias. Chamado por test_turma.py.
import functools, http.server, json, math, os, re, sys, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
import sem_abertura  # noqa: F401

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_web  # noqa: E402

AUDIT = (ROOT / 'tests/a11y_audit.js').read_text(encoding='utf-8')
CONF = json.loads((ROOT / 'mr.config.json').read_text(encoding='utf-8'))
LIGA = {**CONF, 'turma': {**CONF['turma'], 'aovivo': True}}
# uma prova de hoje, com um dos percursos do calendário, e uma sem percurso
PROVA = """([perc,com])=>{const z=x=>String(x).padStart(2,'0'),d=new Date(),i=`${d.getFullYear()}-${z(d.getMonth()+1)}-${z(d.getDate())}`,r={id:'fic',nome:'Prova <b>Fictícia</b>',data:i,cidade:'Cidade',uf:'RS',pais:'BR',dist:[perc.km],...(com?{percurso:[perc]}:{})};
 mutate(s=>{s.prof84={mods:[{sp:'run',obj:'prova',lvl:'ama'}]};delete s.dia94;delete s.viva670});RUN81.races=()=>[r];RUN81.setMy('fic',()=>({id:'fic',nome:r.nome,data:i,cidade:'Cidade',uf:'RS',dist:[perc.km],meta:{km:perc.km,t:5400}}));
 document.querySelectorAll('dialog[open]').forEach(d=>d.close());document.getElementById('pt89')?.remove();NAV90.go('inicio');DIA94.paint()}"""
FALA = "window.__f=[];window.SpeechSynthesisUtterance=function(t){this.t=t};Object.defineProperty(window,'speechSynthesis',{configurable:true,value:{speak:u=>window.__f.push(u.t),cancel(){},getVoices:()=>[]}})"
# manda a torcida como a página faz, com a chave do link
CIFRA = r"""async o=>{const m=/v=([\w-]{22})([\w-]{22})/.exec(location.hash),d=t=>Uint8Array.from(atob(t.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)),k=await crypto.subtle.importKey('raw',d(m[2]),'AES-GCM',false,['encrypt']),iv=crypto.getRandomValues(new Uint8Array(12)),c=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},k,new TextEncoder().encode(JSON.stringify(o))));return btoa(String.fromCharCode(...iv,...c)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}"""
CORRE = "([m,s])=>{const g=A64.state();g.t0=Date.now()-s*1000;g.sum={dist:m,moving:s,gain:0,splits:[]};VIVA670.parcial(g);return VIVA670.passo()}"


class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        b = self.server.paginas.get(self.path.split('?')[0])
        if b is None:
            return super().do_GET()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)


def no_percurso(ll, parte):
    """Ponto do desenho a uma parte da distância (o mesmo formato compacto de data/percursos.json)."""
    v, n, h, P, a = [], 0, 0, [], [0, 0]
    for c in ll:
        n |= (ord(c) - 63 & 31) << h
        h += 5
        if ord(c) - 63 < 32:
            v.append(~(n >> 1) if n & 1 else n >> 1)
            n = h = 0
    for i in range(0, len(v), 2):
        a = [a[0] + v[i], a[1] + v[i + 1]]
        P.append((a[0] / 1e5, a[1] / 1e5))
    D = [math.hypot(q[0] - p[0], (q[1] - p[1]) * math.cos(math.radians(p[0]))) for p, q in zip(P, P[1:])]
    falta = sum(D) * parte
    for i, d in enumerate(D):
        if falta <= d:
            return tuple(round(P[i][k] + (P[i + 1][k] - P[i][k]) * falta / d, 5) for k in (0, 1))
        falta -= d


def aovivo(S, check, nega):
    B = S.banco
    F = lambda f, **a: B.rpc(None, 'tm_aovivo_' + f, papel='anon', **a)
    ref, seg, t = 'A' * 22, 'B' * 22, 'x' * 60
    # ---------- banco ----------
    for ruim in ({'ref': 'curto'}, {'segredo': 'a' * 21 + "'"}, {'base': 'x' * 20001}, {'base': '<b>' + t}):
        nega('formato', lambda: F('abre', **{'ref': ref, 'segredo': seg, 'base': t, **ruim}), f'ao vivo: {next(iter(ruim))} fora do formato é recusado')
    F('abre', ref=ref, segredo=seg, base=t)
    check(F('ve', ref=ref, tudo=True) == {'base': t, 'dados': None, 'idade': None, 'fim': False, 'torcida': [], 'np': 0, 'palpites': []}, 'ao vivo: antes da largada, só o que foi mandado ao criar')
    check(F('manda', ref=ref, segredo='C' * 22, dados='z' * 60) == {'ok': False} and F('manda', ref=ref, segredo='C' * 22, dados=None) == {'ok': False}, 'ao vivo: quem só tem o link não manda nem apaga')
    F('abre', ref=ref, segredo='C' * 22, base='w' * 60)
    check(F('ve', ref=ref, tudo=True)['base'] == t, 'ao vivo: ninguém toma um endereço já usado')
    F('manda', ref=ref, segredo=seg, dados='y' * 60)
    F('manda', ref=ref, segredo=seg, dados='z' * 60)
    v = F('ve', ref=ref)
    check(v['dados'] == 'z' * 60 and 'base' not in v and v['idade'] < 5 and B.sql('select count(*) from turma.aovivo') == '1', 'ao vivo: fica só o último envio')
    check(B.sql(f"select count(*) from turma.aovivo where ref = '{ref}' or segredo = '{seg}'") == '0', 'ao vivo: o endereço e o segredo não ficam legíveis no banco')
    nega('permission denied', lambda: B.sql('set role anon; select * from turma.aovivo;'), 'ao vivo: a tabela não abre direto')
    for i in range(3):
        F('torce', ref=ref, palpite=False, dados=str(i) * 60)
    F('torce', ref=ref, palpite=True, dados='p' * 60)
    check(F('manda', ref=ref, segredo=seg, dados='z' * 60)['torcida'] == ['0' * 60, '1' * 60, '2' * 60] and F('manda', ref=ref, segredo=seg, dados='z' * 60)['torcida'] == [], 'torcida: quem corre recebe cada mensagem uma vez, sem os palpites')
    v = F('ve', ref=ref)
    check([x['dados'][0] for x in v['torcida']] == ['2', '1', '0'] and v['np'] == 1 and 'palpites' not in v and F('ve', ref=ref, tudo=True)['palpites'] == ['p' * 60], 'torcida: quem acompanha vê as últimas, e os palpites só quando pede')
    nega('formato', lambda: F('torce', ref=ref, palpite=False, dados='<b>' + t), 'torcida: fora do formato é recusada')
    nega('terminou', lambda: F('torce', ref='Z' * 22, palpite=False, dados=t), 'torcida: sem o link não dá para mandar')
    for i in range(6):
        F('torce', ref=ref, palpite=False, dados=t)
    nega('espera', lambda: F('torce', ref=ref, palpite=False, dados=t), 'torcida: no máximo 10 em 10 segundos por link')
    B.sql("update turma.aovivo_torcida set criado = now() - interval '1 minute'")
    B.sql("insert into turma.aovivo_torcida(link, palpite, dados, criado) select link, true, dados, criado from turma.aovivo_torcida, generate_series(1, 49) where palpite")
    nega('cheio', lambda: F('torce', ref=ref, palpite=True, dados=t), 'palpites: até 50 por link')
    check(F('manda', ref=ref, segredo=seg, dados='f' * 60, fim=True)['ok'] and not F('manda', ref=ref, segredo=seg, dados='z' * 60)['ok'] and F('ve', ref=ref)['fim'], 'ao vivo: depois da chegada, nada volta a ser enviado')
    nega('terminou', lambda: F('torce', ref=ref, palpite=False, dados=t), 'torcida: depois da chegada, não entra mais nada')
    B.sql("update turma.aovivo set vence = now() - interval '1 second'")
    check(F('ve', ref=ref) is None and B.sql('select count(*) from turma.aovivo') == '1', 'ao vivo: vencido não aparece')
    F('manda', ref=ref, segredo=seg, dados='z' * 60)
    check(B.sql('select count(*) from turma.aovivo') == '0', 'ao vivo: o vencido é apagado no uso seguinte')
    check(B.sql('select count(*) from turma.aovivo_torcida') == '0', 'torcida: some junto com o link')
    # ---------- política e página conforme a opção ----------
    on, off = build_web.policy(LIGA), build_web.policy({**CONF, 'turma': {**CONF['turma'], 'aovivo': False}})
    check('id="aovivo"' in on and 'com uma exceção' in on and 'aovivo' not in off and 'e nunca são enviados a servidores. O app' in off and '<!--' not in on + off, 'ao vivo: a política só muda com a função ligada')
    check(build_web.aovivo_page(CONF) is None or CONF['turma'].get('aovivo') is True, 'ao vivo: desligado, a página não é gerada')
    if not CONF['turma'].get('aovivo'):
        check(not list(ROOT.glob('site/aovivo.html')) and not list(ROOT.glob('build-web/public-site/aovivo.html')), 'ao vivo: desligado, a página não vai para o site')

    # ---------- app e página ----------
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quieto, directory=str(ROOT / 'site')))
    raiz = f'http://127.0.0.1:{srv.server_address[1]}/'
    html = (ROOT / 'site/web/saude.html').read_text(encoding='utf-8').replace(CONF['turma']['url'], S.url).replace(CONF['turma']['key'], 'publica-teste')
    html = re.sub(r'"siteUrl": "[^"]*"', f'"siteUrl": "{raiz}"', html)
    liga = html if CONF['turma'].get('aovivo') else html.replace('"key": "publica-teste"', '"key": "publica-teste", "aovivo": true')
    assert '"aovivo": true' in liga
    pag = build_web.aovivo_page(LIGA).replace(CONF['turma']['url'], S.url).replace(CONF['turma']['key'], 'publica-teste')
    srv.paginas = {'/web/liga.html': liga.encode(), '/web/desl.html': html.replace(', "aovivo": true', '').encode(), '/aovivo.html': pag.encode()}
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    perc = next(p for p in json.loads((ROOT / 'data/percursos.json').read_text(encoding='utf-8'))['percursos'] if p.get('alt') and p['km'] == 15)
    perc = {k: perc[k] for k in ('km', 'edicao', 'll', 'alt', 'sobe', 'desce', 'fonte')}
    lat, lon = no_percurso(perc['ll'], 6.2 / 15)
    fotos, erros = os.environ.get('FOTOS'), []

    def ate(p, expr, seg=8):
        fim = time.time() + seg
        while time.time() < fim:
            if p.evaluate('()=>{try{return !!(' + expr + ')}catch{return false}}'):
                return
            p.wait_for_timeout(60)
        raise AssertionError('não aconteceu: ' + expr + ' | ' + p.evaluate("document.body.innerText.slice(0,500)"))

    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get('ATLAS_CHROMIUM') or None, args=['--no-sandbox'])

        def contexto(**k):
            c = b.new_context(viewport={'width': 360, 'height': 780}, service_workers='block', locale='pt-BR', timezone_id='America/Sao_Paulo', device_scale_factor=2 if fotos else 1, **k)
            p = c.new_page()
            p.on('pageerror', lambda e: erros.append(str(e)))
            p.set_default_timeout(8000)
            return p

        def app(arq, com=True):
            p = contexto(permissions=['geolocation'], geolocation={'latitude': lat, 'longitude': lon})
            p.goto(raiz + 'web/' + arq)
            p.wait_for_selector('#atlas-overlay h1')
            for x in p.locator('#atlas-overlay input[type=checkbox]').all():
                x.check()
            p.get_by_role('button', name='Concordo e quero continuar').click()
            ate(p, "typeof mutate==='function'&&window.NAV90&&window.DIA94")
            p.evaluate(FALA)
            p.evaluate("()=>{window.__zap=[];window.open=u=>{__zap.push(decodeURIComponent(u))}}")
            p.evaluate(PROVA, [perc, com])
            return p

        def larga(p):  # espera o primeiro envio, que sai sozinho
            p.click('#dia94 [data-d94=go]')
            ate(p, "A64.state()?.fix&&document.querySelector('#vv670')?.textContent.includes('vê onde você está')")

        def cria(p):
            p.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
            p.click('#dia94 [data-v670=abre]')
            p.click('[data-v670=cria]')
            p.wait_for_selector('[data-v670=manda]')
            p.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
            return p.evaluate('VIVA670.link(state.viva670)')

        cham = lambda f: [x for u, x in S.chamadas if u.endswith('tm_aovivo_' + f)]
        foto = lambda p, n: fotos and p.screenshot(path=f'{fotos}/{n}.png')
        cabe = 'document.documentElement.scrollWidth<=innerWidth'

        d = app('desl.html')
        check(d.locator('#dia94').is_visible() and d.locator('[data-v670]').count() == 0 and d.evaluate('!window.VIVA670'), 'ao vivo: desligado, nada aparece no app')
        d.context.close()

        p = app('liga.html')
        p.locator('#dia94').scroll_into_view_if_needed()
        foto(p, '1-inicio')
        n = len(S.chamadas)
        p.click('#dia94 [data-v670=abre]')
        check('localização exata' in p.inner_text('.av670') and len(S.chamadas) == n and not p.evaluate('state.viva670'), 'ao vivo: explica antes, e abrir a tela não envia nada')
        check(not p.evaluate(AUDIT) and p.evaluate(cabe), 'ao vivo: tela de autorização acessível')
        p.fill('#n670', 'Marina')
        foto(p, '2-autoriza')
        S.fora = True
        p.click('[data-v670=cria]')
        ate(p, "document.getElementById('e670').textContent.includes('Confira a internet')")
        S.fora = False
        check(not p.evaluate('state.viva670') and p.input_value('#n670') == 'Marina', 'ao vivo: sem internet, avisa e mantém o nome')
        p.click('[data-v670=cria]')
        p.wait_for_selector('[data-v670=manda]')
        check(not p.evaluate(AUDIT) and p.evaluate(cabe), 'ao vivo: tela do link acessível')
        foto(p, '3-link')
        p.click('[data-v670=manda]')
        zap = p.evaluate('__zap.at(-1)')
        link = re.search(re.escape(raiz) + r'aovivo\.html#v=[\w-]{44}$', zap)
        check(link and 'Marina' in zap, 'ao vivo: a mensagem leva o link')
        chave = p.evaluate('state.viva670.ch')
        check(p.evaluate("(()=>{validate(JSON.parse(JSON.stringify(state)));for(const x of [{},'x',{...state.viva670,ch:'<'}]){const s=JSON.parse(JSON.stringify(state));s.viva670=x;try{validate(s);return false}catch{}}return true})()"), 'ao vivo: dado malformado é recusado')

        q = contexto()
        vai = lambda u: (q.goto('about:blank'), q.goto(u))
        q.goto(link.group(0))
        ate(q, "document.getElementById('et').textContent.includes('Esperando a largada')")
        check('Marina ao vivo' in q.inner_text('h1') and 'Prova <b>Fictícia</b>' in q.inner_text('#p') and q.locator('main b').count() == 0 and q.locator('#m').is_visible() and q.locator('#m circle[fill="#d7ff3f"]').count() == 0, 'página: antes da largada, mostra a prova e o percurso, sem nenhum ponto')
        q.fill('#nm', 'Ana <b>1')
        q.fill('#pt', '99')
        q.click('#pf button')
        check('Escreva como' in q.inner_text('#ps') and not cham('torce'), 'palpite: tempo malformado não é enviado')
        q.fill('#pt', '1:28:30')
        q.click('#pf button')
        ate(q, "document.querySelector('#pl li')?.textContent==='Ana b: 1:28:30'")
        check(q.locator('#pf').is_hidden(), 'palpite: aparece na lista, um por aparelho')
        check(not cham('manda'), 'ao vivo: antes de Começar a prova, nenhuma localização sai')

        # começa a prova
        p.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
        larga(p)
        for m, s in ((1000, 380), (2000, 750), (3000, 1110), (4000, 1480), (5000, 1855)):
            p.evaluate("([m,s])=>{const g=A64.state();g.t0=Date.now()-s*1000;g.sum={dist:m,moving:s,gain:0,splits:[]};VIVA670.parcial(g)}", [m, s])
        p.evaluate(CORRE, [6200, 2300])
        foto(p, '4-gravando')
        check(not p.evaluate(AUDIT), 'ao vivo: a linha na gravação é acessível')
        q.reload()
        ate(q, "document.getElementById('et').textContent==='Ao vivo'")
        x = q.inner_text('main')
        check('6,20 km' in x and 'faltam 8,8 km' in x and 'Chegada prevista' in x and q.locator('#m circle[fill="#d7ff3f"]').count() == 2 and 'Maior subida em' in x, f'página: km, quanto falta, chegada, subida e o ponto no percurso {x!r}')
        check(not q.evaluate(AUDIT) and q.evaluate(cabe) and q.get_attribute('#gm', 'href').endswith(f'{lat:.5f},{lon:.5f}'), 'página: acessível, cabe na tela e abre o ponto no mapa')
        N = q.locator('#nl li').all_inner_texts()
        check(N[0].startswith('Passou o km 6') and any('Passou o km 3' in x and 'mais rápido até aqui: 6:00' in x for x in N) and len(N) == 6, f'narração: parciais e o km mais rápido, do mais novo ao mais antigo {N}')
        q.evaluate(FALA)
        q.click('#voz')
        q.fill('#nm', 'Ana <b>1')
        q.click('#tb button:nth-child(1)')
        ate(q, "document.querySelector('#tl li')?.textContent==='Ana b: Força!'")
        check(q.locator('#tb button').first.is_disabled(), 'torcida: espera antes de mandar outra')
        p.evaluate(CORRE, [6400, 2380])
        ate(p, "document.querySelector('.to670')?.textContent==='Ana b mandou: Força!'")
        check('Ana b mandou: Força!' in p.evaluate('__f'), 'torcida: quem corre ouve a mensagem')
        check(not p.evaluate(AUDIT) and not q.evaluate(AUDIT) and q.evaluate(cabe), 'torcida: telas acessíveis')
        q.evaluate("document.getElementById('v').scrollIntoView()")
        foto(q, '5-pagina')
        q.evaluate("document.getElementById('to').scrollIntoView()")
        foto(q, '5b-torcida')
        p.evaluate("document.getElementById('vv670').scrollIntoView({block:'center'})")
        foto(p, '4-gravando')
        p.click('[data-v670=mudo]')
        n = p.evaluate('__f.length')
        F('torce', ref=link.group(0)[-44:-22], palpite=False, dados=q.evaluate(CIFRA, {'n': 'Bia', 'm': 3}))
        p.evaluate(CORRE, [7100, 2640])
        ate(p, "document.querySelector('.to670').textContent==='Bia mandou: Que orgulho!'")
        check(not any('Bia' in x for x in p.evaluate('__f')[n:]), 'torcida: silenciada, aparece na tela sem voz')
        ate(q, "__f.some(x=>x.startsWith('Passou o km 7 em 44 minutos'))", 20)
        check(len([x for x in q.evaluate('__f') if 'km 6 ' in x]) <= 1, 'narração: a voz conta só o que acontece depois de ligada')
        tudo = json.dumps([x for u, x in S.chamadas if 'aovivo' in u])
        check(chave not in tudo and f'{lat:.3f}' not in tudo and 'Marina' not in tudo and 'Fict' not in tudo and 'Ana' not in tudo and not [u for u, _ in S.chamadas if '/auth/' in u], 'ao vivo: a chave, o nome, a prova e o lugar nunca chegam legíveis ao servidor, e não abre conta')
        check(all(set(x) <= {'ref', 'segredo', 'dados', 'fim'} for x in cham('manda')) and all(set(x) == {'ref', 'palpite', 'dados'} for x in cham('torce')), 'ao vivo: só saem os campos previstos')
        p.evaluate(CORRE, [7200, 2670])
        n = len(cham('manda'))
        p.wait_for_timeout(5500)
        check(len(cham('manda')) == n, 'ao vivo: respeita o intervalo entre os envios')
        vai(link.group(0)[:-1] + ('A' if link.group(0)[-1] not in 'ABCD' else 'x'))
        ate(q, "document.getElementById('et').textContent.includes('Link incompleto')")
        check('Marina' not in q.inner_text('main'), 'página: com a chave errada, nada aparece')

        # sem sinal por horas: o servidor já apagou, e o mesmo link volta a valer
        S.fora = True
        p.evaluate(CORRE, [7300, 2700])
        ate(p, "document.querySelector('#vv670').textContent.includes('sem sinal')")
        S.fora = False
        B.sql("update turma.aovivo set vence = now() - interval '1 second'")
        p.evaluate(CORRE, [9000, 3300])
        vai(link.group(0))
        ate(q, "document.getElementById('km').textContent==='9,00 km'")
        check(True, 'ao vivo: depois de horas sem sinal, o mesmo link volta')

        for nome, t in (('Bia', 5380), ('Caio', 5700)):
            F('torce', ref=link.group(0)[-44:-22], palpite=True, dados=q.evaluate(CIFRA, {'n': nome, 't': t}))
        # chegada: a localização sai do servidor sem depender de tocar em Concluir
        p.evaluate(CORRE, [15010, 5390])
        ate(p, '!state.viva670&&!document.getElementById("vv670")')
        check(p.evaluate('!!A64.state()') and B.sql('select fim from turma.aovivo') == 't', 'chegada: na distância da prova, o envio para sozinho')
        q.reload()
        ate(q, "document.getElementById('et').textContent==='Marina chegou!'")
        check('15,00 km' in q.inner_text('main') and '1:29:' in q.inner_text('#tp') and q.locator('#gm').is_hidden() and q.locator('#m circle[fill="#d7ff3f"]').count() == 0, 'chegada: a página mostra distância e tempo, sem o lugar')
        ate(q, "document.querySelector('#nl li')?.textContent.startsWith('Marina chegou em 1:29:')")
        check('Quem acertou mais?' in q.inner_text('#pa') and q.locator('#tf').is_hidden(), 'chegada: mostra quem acertou mais e fecha a torcida')
        check(not q.evaluate(AUDIT) and q.evaluate(cabe), 'chegada: página acessível')
        q.evaluate("document.getElementById('v').scrollIntoView()")
        foto(q, '6-chegou')
        q.evaluate("document.getElementById('pa').scrollIntoView()")
        foto(q, '6b-palpites')
        n = len(cham('manda'))
        p.evaluate(CORRE, [15300, 5500])
        check(len(cham('manda')) == n, 'chegada: depois dela, nada mais é enviado')
        p.context.close()

        # prova sem percurso; parar no meio apaga na hora
        p = app('liga.html', com=False)
        p.click('#dia94 [data-v670=abre]')
        check('ainda não tem percurso' in p.inner_text('#a64dlg'), 'sem percurso: a tela avisa antes')
        p.click('[data-v670=cria]')
        p.wait_for_selector('[data-v670=manda]')
        L = p.evaluate('VIVA670.link(state.viva670)')
        p.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
        larga(p)
        p.evaluate(CORRE, [3000, 1000])
        vai(L)
        ate(q, "document.getElementById('km').textContent==='3,00 km'")
        check(q.locator('#m').is_hidden() and q.locator('#gm').is_visible() and q.inner_text('h1') == 'Corrida ao vivo', 'sem percurso: mostra os km e o botão do mapa')
        p.click('[data-v670=para]')
        check(p.evaluate('!state.viva670.apaga'), 'parar: pede um segundo toque')
        p.click('[data-v670=para]')
        ate(p, '!state.viva670')
        check(p.evaluate('!!A64.state()') and F('ve', ref=re.search(r'v=([\w-]{22})', L).group(1)) is None, 'parar: apaga na hora, e a gravação continua')
        q.reload()
        ate(q, "document.getElementById('et').textContent.includes('já terminou')")

        # descartar a gravação apaga também
        p.evaluate("()=>{A64.state()&&document.querySelectorAll('dialog[open]').forEach(d=>d.close())}")
        p.evaluate("()=>{document.getElementById('a64rec').click();const d=()=>document.querySelector('[data-a64=discard]');d().click();d().click();DIA94.paint()}")
        cria(p)
        larga(p)
        p.evaluate(CORRE, [1000, 400])
        p.evaluate("()=>{const d=()=>document.querySelector('[data-a64=discard]');d().click();d().click();return VIVA670.passo()}")
        ate(p, '!state.viva670')
        check(B.sql('select count(*) from turma.aovivo where not fim') == '0', 'descartar: apaga do servidor')

        # parou antes da chegada e concluiu: vai o resultado, sem o lugar
        L = cria(p)
        larga(p)
        p.evaluate("()=>{const g=A64.state(),t=Date.now()-1000000;g.t0=t;g.pts=Array.from({length:201},(_,i)=>[-30-i*15/111195,-51,t+i*5000,50,5]);g.fix=g.pts.at(-1)}")
        p.evaluate(CORRE, [3000, 1000])
        p.evaluate("()=>{const r=A64.finishRec();if(r.error)throw Error(r.error)}")
        ate(p, '!state.viva670')
        vai(L)
        ate(q, "document.getElementById('et').textContent==='Quem corre terminou a gravação.'")
        check('3,00 km' in q.inner_text('main') and q.locator('#gm').is_hidden(), 'concluir antes da chegada: a página diz que terminou, sem dizer que chegou')
        check(not erros, 'ao vivo: sem erros de JavaScript' + (': ' + erros[0] if erros else ''))
        b.close()
    srv.shutdown()
