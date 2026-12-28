// Telas das funcionalidades que aparecem na abertura curta (Ciclo 493), em web/abertura/NOME-1.webp, NOME-2.webp...
// São telas do próprio app, com os mesmos dados fictícios das imagens da loja (tools/play_imagens.js). Refazer quando uma delas mudar bastante.
// Uso: python3 tools/build_web.py --repo DONO/REPO && node tools/abertura/telas.js [NOME...]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const { dados, pontos, correr, aba, provas } = require('../play_imagens.js');
const RAIZ = path.join(__dirname, '../..'), SITE = path.join(RAIZ, 'site'), SAIDA = path.join(RAIZ, 'web/abertura');
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp' };
const LARG = 392, ALT = 784;

const espera = (p, ms) => p.waitForTimeout(ms);
const rola = (p, alvo, y) => p.evaluate(([s, y]) => { const e = document.querySelector(s); (e || document.scrollingElement).scrollTop += y; if (!e) scrollBy(0, y); }, [alvo, y]);

// voltas em quarteirões, inventadas, para o mapa de calor, a retrospectiva e o percurso com curvas: cantos em quadras de 200 m
const quadras = (cantos, fim, ritmo = 345) => {
  const P = [[0, 0]]; let d = 0;
  for (let i = 1; i < cantos.length; i++) { const [a, b] = [cantos[i - 1], cantos[i]].map(c => c.map(v => v * 200)), n = Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 14); for (let j = 1; j <= n; j++) P.push([a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n]); }
  return P.map(([x, y], i) => { d += i ? Math.hypot(x - P[i - 1][0], y - P[i - 1][1]) : 0; return [10 + y / 111195, -30 + x / 109500, d, 100 + 6 * Math.sin(d / 700), 5]; }).map(([a, b, d, h, e]) => [a, b, Math.round(fim - (P.length * 14 - d) * ritmo), h, e]);
};
const VOLTAS = [[[0, 0], [3, 0], [3, 2], [6, 2], [6, 5], [2, 5], [2, 3], [0, 3], [0, 0]], [[0, 0], [3, 0], [3, 2], [5, 4], [5, 7], [1, 7], [1, 5], [0, 5], [0, 0]], [[0, 0], [-3, 0], [-3, 3], [-5, 5], [-1, 7], [0, 5], [0, 0]],
  [[0, 0], [3, 0], [3, -3], [5, -5], [1, -6], [-2, -4], [-2, -1], [0, 0]], [[0, 0], [0, 5], [2, 5], [2, 8], [6, 8], [6, 2], [3, 2], [3, 0], [0, 0]], [[0, 0], [-2, -1], [-5, -1], [-6, -4], [-2, -4], [1, -6], [3, -3], [3, 0], [0, 0]]];
const ano = async p => { await p.evaluate(L => { mutate(s => { s.act64.acts = []; }); for (const P of L) { const a = A64.buildAct(P, { sport: 'run', src: 'gps' }); a.rpe = 5; A64.saveAct(a); } render(); },
  Array.from({ length: 64 }, (_, i) => { const d = new Date(); d.setMonth(0, 5 + Math.round(i * 5.3)); d.setHours(10, 0, 0, 0); return quadras(VOLTAS[[0, 0, 1, 0, 2, 3, 1, 4, 5, 2][i % 10]], +d); })); await espera(p, 9000); }; // espera a festa das medalhas passar
const c84 = (p, k) => p.evaluate(k => { const b = document.createElement('button'); b.dataset.c84 = k; document.body.append(b); b.click(); b.remove(); }, k);

// cada função chama foto() para cada momento da tela
const TELAS = {
  async planos(p, foto) { await p.evaluate(() => { A64.resetNav(); WO69.hub(); }); await foto(); await rola(p, '#a64body', 330); await rola(p, '#a64dlg', 330); await foto(); },
  async tiros(p, foto) { await p.evaluate(() => WO69.startWo(state.wo69.custom[0], '', {})); await correr(p, 2.2, 330); await foto(); },
  async curva(p, foto) { // um percurso com esquinas, até pouco antes de uma delas
    const P = quadras(VOLTAS[0], Date.now()), i = P.findIndex(q => (q[2] - P[0][2]) / 345 > 2168), ate = P.slice(0, i), dt = Date.now() - ate.at(-1)[2];
    await p.evaluate(([P, L]) => { RT136.comeca(P, 'run', 'Volta do parque', 0); [...document.querySelectorAll('button')].find(b => b.textContent === 'Começar já')?.click(); A64.state().t0 = L[0][2]; for (const x of L) A64.feed(x); }, [P, ate.map(q => [q[0], q[1], q[2] + dt, q[3], q[4]])]);
    await foto();
  },
  async forca(p, foto) {
    await p.evaluate(() => { const b = document.createElement('button'); b.dataset.f97 = 'ex'; b.dataset.id = 'agacha'; document.body.append(b); b.click(); b.remove(); });
    await p.waitForSelector('#a64body .cv390'); await p.click('[data-c390=play]');
    for (const t of [0, .5, 1]) { await p.evaluate(t => { const s = F97.C3.st(); s.t = t; F97.F3D.paint(s.X, s.cv, { e: s.e, t, az: s.az, el: s.el, cor: s.cor }); }, t); await foto(50); }
  },
  async fichas(p, foto) {
    await p.evaluate(() => { mutate(s => { s.prof84.mods.push({ sp: 'workout', obj: 'hiper', lvl: 'ama' }); }); for (const [n, L] of [['A · Peito e tríceps', [['Supino reto', 4, 10], ['Supino inclinado', 3, 10], ['Crucifixo', 3, 12], ['Tríceps corda', 3, 12]]], ['B · Costas e bíceps', [['Puxada alta', 4, 10], ['Remada baixa', 3, 10], ['Rosca direta', 3, 12]]], ['C · Pernas', [['Agachamento', 4, 8], ['Leg press', 3, 12], ['Panturrilha', 4, 15]]], ['D · Ombros', [['Desenvolvimento', 4, 10], ['Elevação lateral', 3, 12]]]]) { const k = createSheet33(n); for (const x of L) addItem33(k, ...x); } render(); });
    await aba(p, 'treinos', 'ferr'); await p.getByText('Fichas de treino', { exact: true }).locator('visible=true').first().click(); await espera(p, 600);
    await p.evaluate(() => { const s = document.getElementById('sheetSel33'); s.selectedIndex = 1; s.dispatchEvent(new Event('change', { bubbles: true })); }); await foto(); await rola(p, 'x', 420); await foto();
  },
  async previsao(p, foto) { await p.evaluate(() => { const b = document.createElement('button'); b.dataset.a73 = 'pred'; document.body.append(b); b.click(); b.remove(); }); await foto(); },
  async calor(p, foto) { await ano(p); await c84(p, 'heat'); await foto(); },
  async ano(p, foto) { await ano(p); await c84(p, 'year'); await foto(); },
  async provas(p, foto) { await provas(p); const ab = p.getByRole('button', { name: /^Ver as \d+ abertas/ }); if (await ab.count()) await ab.first().click(); await foto(); await rola(p, 'x', 420); await foto(); },
  async cadeira(p, foto) { await p.evaluate(() => A64.startRec('wheel', '')); await correr(p, 3.2, 300); await foto(); await p.evaluate(() => { A64.resetNav(); document.querySelectorAll('dialog[open]').forEach(d => d.close()); mutate(s => { s.av360 = AV360.limpa({ apoio: 'cadeira', ac: ['oculos', 'medalha'] }); }); AV360.abre(); }); await foto(); },
};
module.exports = { TELAS };

if (require.main === module) (async () => {
  fs.mkdirSync(SAIDA, { recursive: true });
  const srv = http.createServer((q, r) => fs.readFile(path.join(SITE, decodeURIComponent(q.url.split('?')[0])), (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': TIPOS[path.extname(q.url.split('?')[0])] || 'application/octet-stream' }); r.end(b); }));
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), url = `http://127.0.0.1:${srv.address().port}/web/saude.html`, quais = process.argv.slice(2);
  const conv = await b.newPage();
  await Promise.all(Object.entries(TELAS).filter(([n]) => !quais.length || quais.includes(n)).map(async ([nome, abrir]) => {
    const c = await b.newContext({ viewport: { width: LARG, height: ALT }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'pt-BR', timezoneId: 'America/Sao_Paulo', colorScheme: 'light' });
    await c.addInitScript(() => { try { sessionStorage.setItem('ab95', '1'); sessionStorage.setItem('tour170', '1'); navigator.geolocation.watchPosition = () => 1; navigator.geolocation.getCurrentPosition = () => {}; } catch {} });
    const p = await c.newPage(); p.setDefaultTimeout(20000); p.on('pageerror', e => { console.error(nome, e.message); process.exitCode = 1; });
    try {
      await p.goto(url); await p.waitForSelector('#atlas-overlay h1');
      for (const x of await p.locator('#atlas-overlay input[type=checkbox]').all()) await x.check();
      await p.getByRole('button', { name: 'Concordo e quero continuar' }).click(); await espera(p, 1500);
      const ini = p.locator('#atlas-overlay button', { hasText: 'Começar' }); if (await ini.count() && await ini.isVisible()) await ini.click();
      await dados(p); await espera(p, 7000); // espera sumirem os avisos rápidos
      let i = 0;
      await abrir(p, async (ms = 1600) => {
        await espera(p, ms); const png = (await p.screenshot()).toString('base64');
        const webp = await conv.evaluate(async b64 => { const i = new Image(); i.src = 'data:image/png;base64,' + b64; await i.decode(); const c = document.createElement('canvas'); c.width = 480; c.height = 960; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, 480, 960); return c.toDataURL('image/webp', .72).split(',')[1]; }, png);
        fs.writeFileSync(path.join(SAIDA, `${nome}-${++i}.webp`), Buffer.from(webp, 'base64'));
      });
      console.log(nome, i);
    } catch (e) { console.error(nome, e.message.split('\n')[0]); process.exitCode = 1; }
    await c.close();
  }));
  await b.close(); srv.close();
})();
