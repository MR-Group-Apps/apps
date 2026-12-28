// Telas do quadro de novidades (Ciclo 533), em web/novidades/NOME.webp, 640 × 720. NOME é o terceiro item da novidade em NOV234.L (web/saude.html).
// São telas do próprio app com dados fictícios. A do widget é montada com os desenhos que o app manda ao Android e as medidas de res/layout/widget_avatar.xml.
// As três últimas versões mostram imagens: ao preparar a próxima, inclua as funções dela e tire as da versão que saiu das três, com as imagens em web/novidades.
// Uso: python3 tools/build_web.py --repo DONO/REPO && node tools/novidades/telas.js [NOME...]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const { dados, correr } = require('../play_imagens.js');
const RAIZ = path.join(__dirname, '../..'), SITE = path.join(RAIZ, 'site'), SAIDA = path.join(RAIZ, 'web/novidades');
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.webm': 'video/webm' };
const LARG = 392, ALT = 784, RECORTE = 441; // 8:9, como o cartão
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1';
const AVATAR = { pele: 'p7', ac: ['viseira', 'oculos'] };
const espera = (p, ms) => p.waitForTimeout(ms);
const dia = n => { const d = new Date(); d.setDate(d.getDate() + n); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };

const topo = (p, s, y) => p.evaluate(([s, y]) => { const e = document.querySelector(s); scrollBy(0, e.getBoundingClientRect().top - y); return new Promise(k => setTimeout(() => k(e.getBoundingClientRect().top - 14), 300)); }, [s, y]);

// Turma aberta com respostas inventadas: nada sai para a rede
const iso = h => new Date(Date.now() + h * 36e5).toISOString();
const ANA = { id: 'p', apelido: 'Ana', avatar: { pele: 'p7', cabelo: 'rabo', ccab: 'preto', ccima: 'azul' } }, LEO = { id: 'q', apelido: 'Leo', avatar: { pele: 'p6', cabelo: 'black', ccab: 'preto' } };
const LIGA = { faixa: 'm', cidade: null, aparece: false, temporada: { n: 1, nome: 'Temporada Fundadores', inicio: iso(-200), fim: null }, semana: 1,
  cortes: { run: [420, 360, 300, 240], walk: [690, 600, 540, 480], ride: [200, 157, 129, 106], wheel: [420, 330, 240, 170], hand: [240, 180, 135, 105] },
  niveis: [{ esporte: 'run', pelotao: 2, divisao: 2, pontos: 64, abaixo: 0, pausa: false, prova: false, tentativas: 0, disputas: 5, vitorias: 2, melhoras: 3 }], feitos: [], fins: [],
  gente: [{ ...LEO, esporte: 'run', rival: true, pelotao: 2, divisao: 2, pontos: 61, moldura: null, fundador: false }] };
async function turma(p, R) {
  const eu = { id: 'e', apelido: 'Alex', avatar: AVATAR, regras: '1', grupos: [], bloqueados: [] };
  await p.route('https://*.supabase.co/**', r => { const f = r.request().url().split('/tm_')[1]; return r.fulfill({ headers: { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*' }, json: f === 'estado' ? eu : R[f] ?? (['duelos', 'marcados', 'duelo_vivo'].includes(f) ? [] : null) }); });
  await p.evaluate(() => { mutate(s => { s.tu470 = { cod: 'A'.repeat(20), s: { a: 'x', r: 'x', t: Date.now() + 36e5 } }; }); NAV90.go('inicio'); document.querySelector('[data-s101="inicio.turma"]').click(); });
  await p.waitForSelector('.li573'); await espera(p, 800);
}

// cada função deixa a tela pronta e devolve a altura em que o recorte começa
const TELAS = {
  async album(p) {
    await p.evaluate(([av, D]) => {
      const M = D.map(([data, nome, cidade, km], i) => ({ id: 'n' + i, nome, cidade, uf: 'RS', data, dist: [km] }));
      mutate(s => { s.av360 = AV360.limpa(av); s.act64.acts = []; s.my82 = M; s.fav81 = M.map(x => x.id); s.alb530 = { v: ['n1', 'n2', 'n3', 'n4'] }; });
      M.forEach((x, i) => { if (x.data < today()) A64.saveAct({ id: 'k' + i, sport: 'run', name: 'Corrida', start: x.data + 'T07:00:00', src: 'manual', gear: '', rpe: 0, notes: '', dist: x.dist[0] * 1000, moving: x.dist[0] * 360, elapsed: x.dist[0] * 360, gain: 0, splits: [], best: {} }); });
    }, [AVATAR, [[dia(-4), 'Rústica do Centro', 'Santa Maria', 5], [dia(-40), 'Corrida da Orla', 'Porto Alegre', 10], [dia(-75), 'Meia das Missões', 'São Miguel das Missões', 21], [dia(-110), 'Corrida do Farol', 'Torres', 7], [dia(-150), 'Night Run', 'Santa Cruz do Sul', 6], [dia(-190), 'Corrida da Serra', 'Gramado', 8]]]);
    await espera(p, 9000); await p.evaluate(() => { document.querySelectorAll('dialog[open]').forEach(d => d.close()); ALB530.album(); });
    await p.waitForFunction(() => document.querySelectorAll('#a64dlg canvas[data-ok]').length === 6); await espera(p, 800);
    return p.evaluate(() => document.querySelector('.al530 .gr530').getBoundingClientRect().top - 40);
  },
  async widget(p) {
    await p.evaluate(av => { localStorage.setItem('atlas.wg531', '1'); mutate(s => { s.av360 = AV360.limpa(av); }); render(); }, AVATAR);
    await p.waitForFunction(() => window.__poses); const P = JSON.parse(await p.evaluate(() => window.__poses));
    const w = (pose, tempo, linha) => `<div class="w"><img src="data:image/png;base64,${P[pose]}"><div><small>Nesta semana</small><b>${tempo}</b><span>${linha}</span><i>Gravar</i></div></div>`;
    await p.setContent(`<style>*{box-sizing:border-box}body{margin:0;height:441px;padding:0 26px;display:flex;flex-direction:column;justify-content:center;gap:16px;background:linear-gradient(160deg,#12606f,#3a2a8c 50%,#a03070);font-family:Roboto,Inter,system-ui,sans-serif}.w{display:flex;height:190px;padding:6px;border-radius:24px;background:#0C172C;color:#F4F7FC;box-shadow:0 8px 24px #0005}.w img{width:136px;height:100%;object-fit:contain;padding:6px 0 4px;border-radius:18px;background:linear-gradient(#7D4BEA,#3D0F8F)}.w div{flex:1;margin:4px 6px 4px 14px;display:flex;flex-direction:column}small{margin-top:auto;font-size:14px;color:#B3C0D8}b{font-size:28px;font-weight:500}span{font-size:15px;margin-bottom:auto}i{display:grid;place-items:center;height:46px;border-radius:24px;background:#C8321A;color:#fff;font:500 16px Roboto,Inter,sans-serif}</style>${w('feito', '1 h 52 min', '3 atividades')}${w('descanso', '1 h 52 min', 'Amanhã: Corrida leve')}`);
    await espera(p, 500); return 0;
  },
  async abertura(p) { // a abertura curta de verdade, no cartão do mapa de calor
    await p.evaluate(() => sessionStorage.setItem('novi', document.querySelector('meta[name=app-version]')?.content || '1')); // o app troca o localStorage depois de abrir: o ajuste é feito antes, no início da página
    await p.reload(); await p.waitForSelector('#ab95.car95'); await espera(p, 1100); return 70;
  },
  async camiseta(p) { // prova e camiseta inventadas
    await p.evaluate(() => NAV90.go('provas')); await p.waitForSelector('[data-r=nov] .rci81 summary'); await p.click('[data-r=nov] .rci81 summary');
    await p.waitForFunction(() => document.querySelector('.cm530 img')?.naturalWidth > 1); await espera(p, 500);
    return topo(p, '[data-r=nov]', 90);
  },
  // beta.90: pessoas inventadas e servidor de mentira
  async melhor(p) {
    await p.evaluate(av => { mutate(s => { s.av360 = AV360.limpa(av); }); A64.startRec('run', ''); }, AVATAR); await correr(p, 2.3, 325);
    await p.selectOption('#es560', '3'); await espera(p, 1500); return topo(p, '#co560', 230);
  },
  async duelo(p) {
    const d = { id: 'd', tipo: 'km', esporte: 'run', metros: null, prazo: 0, inicio: iso(-50), fim: iso(76), fechado: false, codigo: null, chamado: false, eu: 12340, par: { ...ANA, valor: 12260, msg: null, em: null, vivo: true }, treinos: [] };
    await turma(p, { duelos: [d], duelo_vivo: [{ id: 'd', valor: 12260, msg: null, em: null, vivo: true, metros: null, segundos: null, idade: 2 }], duelo_treinos: false });
    await p.click('[data-tm=uabre]'); await p.waitForSelector('.pl570'); await espera(p, 800); return topo(p, '.duo570 .pc532', 100);
  },
  async marcado(p) {
    const g = (id, apelido, avatar, metros, x) => ({ id, apelido, avatar, metros, eu: false, marcou: false, esporte: 'run', pronto: true, segundos: Math.round(metros * .34), chegou: null, saiu: false, nivel: null, ganho: null, vivo: true, idade: 3, ...x });
    const m = { id: 'm', nome: 'Longão de sábado', metros: 5000, mapa: 0, largada: iso(-.3), semanal: true, codigo: null, dono: true, agora: iso(0), grupo: null, fechado: false, vai: true, esporte: 'run', vao: 5,
      pessoas: [g('p', 'Ana', ANA.avatar, 4100), g('q', 'Leo', LEO.avatar, 3500), g('e', 'Alex', AVATAR, 3200, { eu: true, marcou: true }), g('r', 'Bia', { pele: 'p2', cabelo: 'rabo', apoio: 'cadeira' }, 2700, { esporte: 'wheel' }), g('s', 'Rui', { pele: 'p1' }, 1800)] };
    await turma(p, { marcados: [m], marcado: m }); await p.click('[data-tm=mkabre]'); await p.waitForSelector('.mar571 .mp571 [data-pn]'); await espera(p, 800); return topo(p, '.mar571 .mp571', 100);
  },
  async niveis(p) { await turma(p, { liga: LIGA }); await p.click('[data-tm=lgtab]'); await espera(p, 800); return topo(p, '.li573 .ds532', 100); },
  async temporada(p) { await turma(p, { liga: LIGA }); await espera(p, 500); return topo(p, '.li573 h2', 100); },
  // beta.89
  async dupla(p) {
    const par = { id: 'p', apelido: 'Marina', avatar: { pele: 'p3', cabelo: 'rabo', ac: ['viseira'] }, dias: 2, mandou: 1 };
    await turma(p, { dupla: { codigo: null, meta: 3, semanas: 6, semana: '2000-01-03', dias: 3, dei: null, par } });
    await p.waitForSelector('.du532:not(.li573) .pc532 svg'); return topo(p, '.du532:has(>.pc532):not(.li573)', 90);
  },
  async foto(p) { // rosto desenhado, sem foto de ninguém, no lugar exato do molde
    const rosto = await p.evaluate(() => { const c = document.createElement('canvas'); c.width = c.height = 600; const g = c.getContext('2d'), o = (f, x, y, a, b) => { g.fillStyle = f; g.beginPath(); g.ellipse(x, y, a, b, 0, 0, 7); g.fill(); }; g.scale(2, 2); g.fillStyle = '#7fa8c9'; g.fillRect(0, 0, 300, 300); o('#1d1a20', 150, 120, 84, 96); o('#6f4026', 150, 172, 66, 92);
      for (const x of [114, 186]) { o('#fff', x, 141, 13, 7); o('#2a1a12', x, 141, 6, 6); g.strokeStyle = '#111'; g.lineWidth = 4; g.strokeRect(x - 27, 120, 54, 46); } g.beginPath(); g.moveTo(140, 140); g.lineTo(160, 140); g.stroke(); return c.toDataURL('image/png').split(',')[1]; });
    await p.evaluate(() => { mutate(s => { delete s.av360; }); AV360.abre(); });
    const [f] = await Promise.all([p.waitForEvent('filechooser'), p.click('#av360d [data-ro]')]); await f.setFiles({ name: 'rosto.png', mimeType: 'image/png', buffer: Buffer.from(rosto, 'base64') });
    await p.click('#av360d [data-rc=sim]'); await p.waitForSelector('.no540'); await espera(p, 1500); return 60;
  },
  async iphone(p) { await p.click('#atlas-bk .atlas-bk-go'); await p.waitForSelector('#atlas-overlay .atlas-steps'); await espera(p, 500); return 0; },
};
const PROVA = { versao: 1, atualizado: dia(0), corridas: [{ id: 'nov', nome: 'Corrida do Parque', data: dia(24), pais: 'BR', uf: 'RS', cidade: 'Santa Maria', paisNome: 'Brasil', dist: [5, 10], hora: '07:30', local: 'Parque Itaimbé', fonte: 'Exemplo', inscricao: { status: 'abertas', prazo: dia(15), origem: { nome: 'Site da prova', url: 'https://example.com' }, visto: dia(0) }, camiseta: { img: 'exemplo.webp', origem: { nome: 'Site da prova', url: 'https://example.com' }, visto: dia(0) } }] };
const CAMISETA = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400"><rect width="400" height="400" fill="#fff"/><path d="M140 60 60 100 30 180 84 200 100 170V350H300V170L316 200 370 180 340 100 260 60Q200 110 140 60Z" fill="#5b1fd6"/><path d="M140 60Q200 110 260 60L248 54Q200 92 152 54Z" fill="#d7ff3f"/><path d="M100 262 300 212V252L100 302Z" fill="#d7ff3f"/><text x="200" y="185" text-anchor="middle" font-family="sans-serif" font-weight="800" font-size="40" fill="#fff">PARQUE</text></svg>`;

(async () => {
  fs.mkdirSync(SAIDA, { recursive: true });
  const srv = http.createServer((q, r) => fs.readFile(path.join(SITE, decodeURIComponent(q.url.split('?')[0])), (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': TIPOS[path.extname(q.url.split('?')[0])] || 'application/octet-stream' }); r.end(b); }));
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const b = await chromium.launch(), url = `http://127.0.0.1:${srv.address().port}/web/saude.html`, quais = process.argv.slice(2), conv = await b.newPage();
  const webp = (src, w, h, q) => conv.evaluate(async ([src, w, h, q]) => { const i = new Image(); i.src = src; await i.decode(); const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, w, h); return c.toDataURL('image/webp', q).split(',')[1]; }, [src, w, h, q]).then(t => Buffer.from(t, 'base64'));
  const camiseta = await webp('data:image/svg+xml,' + encodeURIComponent(CAMISETA), 400, 400, .9);
  for (const [nome, abrir] of Object.entries(TELAS).filter(([n]) => !quais.length || quais.includes(n))) {
    const c = await b.newContext({ viewport: { width: LARG, height: ALT }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'pt-BR', timezoneId: 'America/Sao_Paulo', colorScheme: 'light', serviceWorkers: 'block', ...(nome === 'iphone' && { userAgent: IPHONE }) });
    if (nome === 'camiseta') { const h = { 'Access-Control-Allow-Origin': '*' }; for (const rota of ['**/corridas.json*', 'https://raw.githubusercontent.com/**']) await c.route(rota, r => r.request().url().includes('/camisetas/') ? r.fulfill({ body: camiseta, contentType: 'image/webp', headers: h }) : r.fulfill({ json: PROVA, headers: h })); }
    await c.addInitScript(nome => { try {
      const v = sessionStorage.getItem('novi'); if (v) { sessionStorage.removeItem('ab95'); localStorage.setItem('atlas.abertura.datas', '1'); localStorage.setItem('atlas.abertura.vista', v); localStorage.setItem('atlas.abertura.vez', '8'); } else sessionStorage.setItem('ab95', '1'); sessionStorage.setItem('tour170', '1'); sessionStorage.setItem('datas380', '0');
      if (nome === 'widget') { window.AtlasWidget = { supported: () => true, active: () => true, canPin: () => true, pin: () => true, update() {}, avatarKey: () => '', avatar: (k, j) => { if (j) window.__poses = j; } }; }
    } catch {} }, nome);
    const p = await c.newPage(); p.setDefaultTimeout(30000); p.on('pageerror', e => { console.error(nome, e.message); process.exitCode = 1; });
    try {
      await p.goto(url); await p.waitForSelector('#atlas-overlay h1'); if (nome === 'iphone') await p.click('#atlas-ip-segue');
      for (const x of await p.locator('#atlas-overlay input[type=checkbox]').all()) await x.check();
      await p.getByRole('button', { name: 'Concordo e quero continuar' }).click(); await espera(p, 1500);
      const ini = p.locator('#atlas-overlay button', { hasText: 'Começar' }); if (await ini.count() && await ini.isVisible()) await ini.click();
      await dados(p); await espera(p, 7000); // espera sumirem os avisos rápidos
      const y = Math.max(0, Math.min(ALT - RECORTE, Math.round(await abrir(p))));
      const png = await p.screenshot({ clip: { x: 0, y, width: LARG, height: RECORTE } });
      fs.writeFileSync(path.join(SAIDA, nome + '.webp'), await webp('data:image/png;base64,' + png.toString('base64'), 640, 720, .82)); console.log(nome, y);
    } catch (e) { console.error(nome, e.message.split('\n')[0]); process.exitCode = 1; }
    await c.close();
  }
  await b.close(); srv.close();
})();
