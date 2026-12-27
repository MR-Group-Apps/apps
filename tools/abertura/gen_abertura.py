"""Vídeo da abertura do RUN by MR (Ciclo 490): largada, chegada e pódio de cinco, em 3D, com tudo gerado aqui.
Uso (Python da versão pedida pelo bpy):
  pip install bpy numpy scipy pillow shapely fonttools brotli; pip download --no-deps anny==0.6.2; descompactar
  python tools/abertura/gen_abertura.py PASTA/anny/data/mpfb2 SAIDA [--quadros 0:186] [--largura 540] [--amostras 20]
  ffmpeg -framerate 30 -i SAIDA/%03d.png -vf eq=saturation=1.2:contrast=1.04 -c:v libvpx-vp9 -b:v 0 -crf 47 -cpu-used 2 -row-mt 1 -tile-columns 1 -auto-alt-ref 1 -lag-in-frames 25 -pix_fmt yuv420p web/abertura.webm
O tempo de cada cena precisa bater com o som, em web/saude.html (abertura95): tiro em 0,75 s, chegada em TC e pódio em T2."""
import argparse, base64, io, math, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import gente as G
from cena import *

ap = argparse.ArgumentParser()
ap.add_argument('pasta'); ap.add_argument('saida'); ap.add_argument('--quadros', default='0:186'); ap.add_argument('--largura', type=int, default=540); ap.add_argument('--amostras', type=int, default=12); ap.add_argument('--categoria')
A = ap.parse_args()
SAI = Path(A.saida); SAI.mkdir(parents=True, exist_ok=True)
FPS, TIRO, T1, TC, T2, FIM = 30, .75, 1.9, 3.05, 3.7, 6.2
LIMA, ROSA, ROXO, LILAS, NOITE = (.65, 1, .05), (1, .08, .37), (.15, .02, .48), (.47, .33, 1), (.012, .002, .06)
OURO, PRATA, BRONZE = (1, .62, .13), (.78, .80, .84), (.72, .30, .11)
S = lambda c: tuple(int(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)) for v in c)
rnd = np.random.default_rng(7)

# ---- desenhos: fonte do app, logo e texturas ----
app = (Path(__file__).resolve().parents[2] / 'web/saude.html').read_text(encoding='utf-8')
from fontTools.ttLib import TTFont
f = TTFont(io.BytesIO(base64.b64decode(re.search(r'font-family:"Saira MR";font-weight:700.*?base64,([^)]+)\)', app).group(1)))); f.flavor = None
FONTE = SAI / 'saira.ttf'; f.save(FONTE)
fonte = lambda t: ImageFont.truetype(str(FONTE), t)


def logo(w, cor, cor2):
    """RUN by MR, com os mesmos traços do logo do app"""
    from shapely.geometry import LineString
    k = w / 524
    im = Image.new('RGBA', (w, int(170 * k))); d = ImageDraw.Draw(im)
    bz = lambda p, n=30: [tuple(sum(c * np.array(q) for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p))) for t in np.linspace(0, 1, n)]
    L = [[(8, 112), (8, 8), (52, 8)] + bz([(52, 8), (98, 8), (98, 68), (52, 68)])[1:] + [(8, 68)], [(52, 68), (88, 112)],
         [(128, 8), (128, 74)] + bz([(128, 74), (128, 124), (206, 124), (206, 74)])[1:] + [(206, 8)], [(246, 112), (246, 8), (322, 112), (322, 8)]]
    for l in L:
        p = LineString(l).buffer(15, cap_style='flat', join_style='mitre', mitre_limit=10)
        d.polygon([((x - .2126 * y + 40) * k, (y + 28) * k) for x, y in p.exterior.coords], fill=cor)
    d.text((374 * k, 141 * k), 'by', font=fonte(int(46 * k)), fill=cor, anchor='ls'); d.text((426 * k, 141 * k), 'MR', font=fonte(int(50 * k)), fill=cor2, anchor='ls')
    return im


def imagem(nome, im):
    im.convert('RGB').save(SAI / f'_{nome}.png')
    return D.images.load(str(SAI / f'_{nome}.png'))


def faixa(nome, w, h, fundo, partes):
    """partes: ('logo', x, y, largura, cor, cor2) ou (texto, x, y, tamanho, cor)"""
    im = Image.new('RGB', (w, h), S(fundo)); d = ImageDraw.Draw(im)
    for p in partes:
        if p[0] == 'logo':
            l = logo(p[3], S(p[4]), S(p[5])); im.paste(l, (int(p[1] - l.width / 2), int(p[2] - l.height / 2)), l)
        else:
            d.text(p[1:3], p[0], font=fonte(p[3]), fill=S(p[4]), anchor='mm')
    return imagem(nome, im)


def quadro(nome, im, w, h, loc, rot=0., brilha=0., r=.55):
    """retângulo com imagem, de frente para a câmera"""
    m = No(nome, Roughness=r); i = m.n('TexImage'); i.image = im; u = m.n('UVMap', uv_map='uv'); m.l(u.outputs[0], i.inputs[0]); m.cor(i.outputs[0])
    if brilha:
        m.l(i.outputs[0], m.p.inputs['Emission Color']); m.p.inputs['Emission Strength'].default_value = brilha
    V = np.array([[-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, 0, h], [-w / 2, 0, h]])
    return obj(nome, malha(nome, V, [[0, 1, 2, 3]], [m.m], uv=[[0, 0], [1, 0], [1, 1], [0, 1]]), loc, rot)


# ---- cidade ----
def fachada(i, parede, vidro):
    """quatro janelas por quatro andares, com moldura, sombra, cortina e sacada"""
    q = 128; im = Image.new('RGB', (4 * q, 4 * q), S(parede)); d = ImageDraw.Draw(im); r = np.random.default_rng(i)
    esc = lambda c, k: tuple(int(v * k) for v in S(c))
    for a in range(4):
        for b in range(4):
            x, y = a * q, b * q; m = 26 if i % 2 else 18
            d.rectangle((x, y, x + q, y + 5), fill=esc(parede, .82))
            d.rectangle((x + m - 5, y + 26, x + q - m + 5, y + 106), fill=esc(parede, 1.08))
            d.rectangle((x + m, y + 31, x + q - m, y + 101), fill=esc(vidro, r.uniform(.7, 1.25)))
            d.rectangle((x + m, y + 31, x + q - m, y + 37), fill=esc(vidro, .5))
            if r.random() < .45:
                k = r.integers(10, 32); c = S((.62, .58, .5)); d.rectangle((x + m, y + 34, x + m + k, y + 101), fill=c); d.rectangle((x + q - m - k, y + 34, x + q - m, y + 101), fill=c)
            d.line((x + q // 2, y + 31, x + q // 2, y + 101), fill=esc(parede, .6), width=3)
            d.rectangle((x + m - 7, y + 104, x + q - m + 7, y + 109), fill=esc(parede, 1.15))
    n = np.asarray(im).astype(int) + r.integers(-6, 7, (4 * q, 4 * q, 1))
    m = No(f'fachada{i}', Roughness=.8); t = m.n('TexImage'); t.image = imagem(f'fachada{i}', Image.fromarray(np.clip(n, 0, 255).astype('u1'))); u = m.n('UVMap', uv_map='uv'); m.l(u.outputs[0], t.inputs[0]); m.cor(t.outputs[0])
    return m.m


def predio(x, y, w, d, h, mat, laje, sacada):
    V, F, U = [], [], []
    for (a, b), (c, e), l in (((-1, 1), (-1, -1), d), ((1, -1), (1, 1), d), ((-1, -1), (1, -1), w), ((1, 1), (-1, 1), w)):
        n = len(V); V += [[a * w / 2, b * d / 2, 3.6], [c * w / 2, e * d / 2, 3.6], [c * w / 2, e * d / 2, h], [a * w / 2, b * d / 2, h]]
        F.append([n, n + 1, n + 2, n + 3]); k = round(l / 3.2) / 4; j = (h - 3.6) / 12.4; U += [[0, 0], [k, 0], [k, j], [0, j]]
    obj('predio', malha('predio', V, F, [mat], uv=U, liso_=False), (x, y, 0))
    caixa('laje', x, y, h, w + .5, d + .5, .5, laje); caixa('terreo', x, y, 0, w - .3, d - .3, 3.6, vitrine); caixa('marquise', x, y, 3.3, w + 1.6, d - .4, .35, laje)
    lado = -np.sign(x)
    if sacada:
        for k in range(1, int((h - 3.6) / 3.1)):
            for j in np.arange(-d / 2 + 2.4, d / 2 - 1.5, 6.4):
                caixa('sacada', x + lado * (w / 2 + .5), y + j, 3.6 + 3.1 * k, 1.1, 3., .14, laje); caixa('guarda', x + lado * (w / 2 + 1.02), y + j, 3.7 + 3.1 * k, .04, 3., .95, vidro_)


def arvore():
    r = np.random.default_rng(3); V, F, C = [], [], []
    for _ in range(26):
        c = r.normal(size=3) * [1.0, 1.0, .75] + [0, 0, 4.9]; R = r.uniform(.55, .95)
        for _ in range(230):
            u = r.normal(size=3); u /= np.linalg.norm(u); p = c + u * R * r.uniform(.75, 1.05)
            a = np.cross(u + r.normal(size=3) * .7, [0, 0, 1]); a /= np.linalg.norm(a); b = np.cross(u, a); t = r.uniform(.07, .13); n = len(V)
            V += [p - a * t, p - b * t * .55, p + a * t, p + b * t * .55]; F.append([n, n + 1, n + 2, n + 3])
            C += [np.array([.045, .13, .022]) * r.uniform(.6, 1.7) + [r.uniform(0, .03), 0, 0]] * 4
    m = No('folha', Roughness=.55, Transmission_Weight=.0); a = m.n('VertexColor', layer_name='cor'); m.cor(a.outputs[0])
    copa = malha('copa', V, F, [m.m], cor=np.array(C), liso_=False)
    return copa


def cidade(y0, y1, largura=5.6):
    global vitrine, vidro_
    vitrine = No('vitrine', Base_Color=(.03, .035, .045, 1), Roughness=.12).m; vidro_ = No('guarda', Base_Color=(.35, .45, .5, 1), Roughness=.1, Alpha=.45).m
    asf = No('asfalto', Roughness=.88); c = asf.n('TexCoord'); w = asf.n('TexNoise', Scale=260., Detail=2.); g = asf.n('TexNoise', Scale=.7, Detail=4.); r = asf.n('ValToRGB')
    asf.l(c.outputs['Object'], w.inputs['Vector']); asf.l(c.outputs['Object'], g.inputs['Vector']); asf.l(g.outputs[0], r.inputs[0]); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .7
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.043, .043, .048, 1), (.075, .075, .08, 1); asf.cor(r.outputs[0]); asf.relevo(w.outputs[0], .5, .006)
    cal, meio, br = liso('calcada', (.33, .31, .29), .85), liso('meio-fio', (.45, .44, .42), .8), liso('tinta', (.8, .8, .78), .6)
    L, m = y1 - y0, (y0 + y1) / 2
    caixa('rua', 0, m, -.2, 2 * largura + .8, L, .2, asf.m); caixa('mundo', 0, m, -.4, 400, 400, .18, cal)
    for s in (-1, 1):
        caixa('calcada', s * (largura + 6.4), m, -.2, 12, L, .32, cal); caixa('meio', s * (largura + .32), m, -.2, .18, L, .34, meio)
        for y in np.arange(y0, y1, 4.):
            caixa('faixa', s * largura / 3, y, .001, .11, 1.9, .003, br)
        caixa('borda', s * (largura - .1), m, .001, .1, L, .003, br)
    P = [fachada(i, p, v) for i, (p, v) in enumerate((((.62, .50, .36), (.05, .08, .11)), ((.52, .24, .15), (.05, .07, .09)), ((.66, .64, .60), (.06, .10, .14)), ((.34, .37, .42), (.05, .09, .13)), ((.70, .56, .27), (.06, .08, .09)), ((.44, .30, .40), (.06, .07, .11))))]
    laje = [liso('laje1', (.55, .52, .48), .8), liso('laje2', (.30, .29, .30), .8)]; r = np.random.default_rng(11)
    for s in (-1, 1):
        y, k = y0, r.integers(0, 6)
        while y < y1:
            d = 3.2 * r.integers(3, 6); h = 3.6 + 3.1 * r.integers(3, 9); predio(s * (largura + 5.4 + 5), y + d / 2, 10, d - .2, h, P[k % 6], laje[k % 2], r.random() < .5); y += d; k += r.integers(1, 5)
    predio(0, y1 + 8, 46, 9.6, 22, P[2], laje[0], False)
    copa, tr = arvore(), liso('tronco', (.10, .065, .04), .9)
    for s in (-1, 1):
        for y in np.arange(y0 + 3 + 2 * s, y1, 9.5):
            e = r.uniform(.85, 1.15); x = s * (largura + 3.6); tubo('tronco', [(x, y, 0), (x + .05, y, 2 * e), (x - .04, y + .1, 4.6 * e)], .11, tr); obj('copa', copa, (x, y, 0), r.uniform(0, 6), e)


def grades(y0, y1, largura=5.6):
    I = [faixa('g0', 512, 230, ROXO, [('logo', 256, 112, 400, (1, 1, 1), LIMA)]), faixa('g1', 512, 230, LIMA, [('logo', 256, 112, 400, NOITE, ROXO)]), faixa('g2', 512, 230, ROSA, [('logo', 256, 112, 400, (1, 1, 1), NOITE)])]
    fer = No('ferro', Base_Color=(.6, .6, .62, 1), Metallic=1., Roughness=.35).m
    for s in (-1, 1):
        for k, y in enumerate(np.arange(y0 + 1, y1, 2.25)):
            quadro('grade', I[(k + (s > 0)) % 3], 2.15, .93, (s * largura, y, .12), -s * math.pi / 2); tubo('barra', [(s * largura, y - 1.08, 1.08), (s * largura, y + 1.08, 1.08)], .022, fer)


def portico(y, nome, largura=5.5):
    t = faixa(nome, 1400, 230, ROXO, [(nome, 700, 108, 150, (1, 1, 1)), *[('logo', x, 118, 330, LIMA, (1, 1, 1)) for x in (190, 1210)]])
    fer, roxo, lima = No('trelica', Base_Color=(.7, .7, .73, 1), Metallic=1., Roughness=.3).m, liso('roxo', ROXO, .5), liso('lima', LIMA, .5)
    for s in (-1, 1):
        x = s * (largura - .25)
        for a, b in ((-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2)):
            tubo('t', [(x + a, y + b, 0), (x + a, y + b, 6.9)], .03, fer)
        for k in range(14):
            z = k * .48; e = 1 if k % 2 else -1
            tubo('t', [(x - .2 * e, y - .2, z), (x + .2 * e, y - .2, z + .48)], .016, fer); tubo('t', [(x - .2 * s, y - .2 * e, z), (x - .2 * s, y + .2 * e, z + .48)], .016, fer)
        caixa('pe', x, y, 0, .8, .8, .12, roxo)
    caixa('viga', 0, y, 5.05, 2 * largura - .9, .34, 1.72, roxo); quadro(nome, t, 2 * largura - .9, 1.66, (0, y - .176, 5.08), brilha=.12); caixa('fio', 0, y - .02, 4.97, 2 * largura - .9, .4, .08, lima)
    return y


def pintada(y, xadrez):
    b, p = liso('branco', (.85, .85, .85), .5), liso('preto', (.01, .01, .01), .6)
    if not xadrez:
        caixa('linha', 0, y, .002, 10.9, .3, .004, b); return
    q = 10.8 / 24
    for i in range(24):
        for j in range(3):
            caixa('q', -5.4 + q * (i + .5), y + (j - 1) * q, .002, q, q, .004, p if (i + j) % 2 else b)


# ---- gente ----
def numeros():
    im = Image.new('RGB', (320, 240), (250, 250, 250)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 320, 54), fill=S(ROSA)); d.rectangle((0, 206, 320, 240), fill=S(ROXO)); l = logo(200, (255, 255, 255), S(LIMA)); im.paste(l, (60, -6), l)
    return im, d


def mats_num(n):
    im, d = numeros(); d.text((160, 130), str(n), font=fonte(118 if len(str(n)) < 4 else 100), fill=(20, 8, 60), anchor='mm')
    return imagem(f'num{n}', im)


H = [dict(sexo='male', etnia=(.9, 0, .1), pele=3, corte='raspado', altura=1.76, magro=.8, forca=.55, tenis=(1, .35, .02)),
     dict(sexo='female', etnia=(0, 0, 1), pele=1, cabelo=1, corte='preso', altura=1.69, tenis=(.1, .8, 1), magro=.6),
     dict(sexo='male', etnia=(0, .1, .9), pele=0, cabelo=1, corte='curto', barba=.75, altura=1.80, camisa='manga', tenis=(.65, 1, .05), forca=.6),
     dict(sexo='female', etnia=(.8, 0, .2), pele=2, corte='preso', altura=1.66, bone=(.9, .9, .9), tenis=(1, .08, .37), magro=.6),
     dict(sexo='male', etnia=(0, .8, .2), pele=5, corte='volumoso', altura=1.72, tenis=(.9, .9, .9), magro=.6)]
HC = [LIMA, ROSA, (.32, .16, .95), (.02, .42, .85), (1, .28, .02)]  # cor da camisa dos cinco do pódio
CORES = [LIMA, ROSA, (.32, .16, .95), (.02, .42, .85), (1, .28, .02), (.85, .85, .85), (.03, .03, .05), (.75, .03, .05), (.95, .7, .05), (.03, .45, .2), (.10, .10, .35), (.5, .75, .95)]


CAD = dict(sexo='male', etnia=(.45, 0, .55), pele=2, corte='curto', altura=1.74, forca=.85, magro=.5, barba=.7, camisa='manga', calcao=(.02, .02, .03), comp=1., tenis=(.65, 1, .05), bone=(.9, .9, .9), capacete=True, numero=1, semente=80)
CCOR = (0, .55, .60)  # camisa do atleta da cadeira de rodas


def cadeirante(b, mats, x, sorriso):
    p = G.Pessoa(b, sorriso=sorriso, **CAD)
    return dict(p=p, x=x, o=pessoa('cadeirante', p, mats, CCOR), c=Cadeira(ROSA, LIMA))


def rola(q, z, andou, fase, forca=1.):
    X = q['p'].pose(G.tocando(q['p'], fase, forca), raiz=(q['x'], 0, z)); move(q['o'], X); q['c'].move(q['x'], z, andou)


# atleta com deficiência visual, de óculos escuros, e guia: lado a lado, com a passada espelhada e a cordinha entre as mãos de dentro
GUIADA = dict(sexo='female', etnia=(.1, 0, .9), pele=1, cabelo=2, corte='preso', altura=1.68, magro=.6, tenis=(.1, .8, 1), oculos=True, numero=1, semente=81)
GUIA = dict(sexo='male', etnia=(.7, 0, .3), pele=3, corte='curto', altura=1.77, magro=.6, forca=.5, tenis=(1, .35, .02), numero=1, semente=82)


# quem mais aparece na largada e nos pódios por categoria: 60+, corpos maiores e crianças
P_ = lambda sexo, etnia, pele, altura, cor, **k: (dict(sexo=sexo, etnia=etnia, pele=pele, altura=altura, **k), cor)
TURMA = [P_('male', (0, 0, 1), 0, 1.72, (.02, .42, .85), idade='old', cabelo=5, corte='curto', barba=.8, camisa='manga', comp=.65, tenis=(1, .35, .02), magro=.2),
         P_('female', (.1, .1, .8), 1, 1.60, ROSA, idade='old', cabelo=5, corte='curto', camisa='manga', comp=.8, tenis=(.1, .8, 1), magro=.2),
         P_('male', (.9, 0, .1), 3, 1.74, (1, .28, .02), idade='old', cabelo=5, corte='raspado', barba=.7, comp=.6, tenis=(.65, 1, .05), magro=.4),
         P_('male', (0, .1, .9), 5, 1.76, (.03, .45, .2), peso=.85, magro=0, forca=.3, cabelo=1, camisa='manga', comp=.7, tenis=(.9, .9, .9), barba=.8),
         P_('female', (.7, 0, .3), 2, 1.66, (.32, .16, .95), peso=.85, magro=0, forca=.3, corte='preso', camisa='manga', comp=.9, tenis=ROSA),
         P_('male', (0, .9, .1), 5, 1.36, (.02, .42, .85), idade='child', corte='volumoso', camisa='manga', comp=.6, tenis=(1, .35, .02), magro=.2),
         P_('female', (.8, 0, .2), 3, 1.30, (.95, .7, .05), idade='child', corte='preso', camisa='manga', comp=.6, tenis=ROSA, magro=.2),
         P_('male', (0, 0, 1), 0, 1.28, LIMA, idade='child', cabelo=3, corte='curto', camisa='manga', comp=.6, tenis=(.1, .8, 1), magro=.2, bone=(.75, .03, .05)),
         P_('female', (.9, 0, .1), 3, 1.62, (.95, .7, .05), idade='old', cabelo=5, corte='preso', comp=.7, tenis=(.9, .9, .9), magro=.3),
         P_('male', (0, 1, 0), 5, 1.68, (.03, .45, .2), idade='old', cabelo=5, corte='curto', bone=(.9, .9, .9), comp=.6, tenis=(.1, .8, 1), magro=.5),
         P_('female', (0, .1, .9), 1, 1.33, ROSA, idade='child', cabelo=2, corte='preso', camisa='manga', comp=.6, tenis=(.65, 1, .05), magro=.2),
         P_('male', (1, 0, 0), 4, 1.31, (.32, .16, .95), idade='child', corte='raspado', camisa='manga', comp=.6, tenis=(.9, .9, .9), magro=.3)]


class Dupla:
    def __init__(s, b, x, sorriso=.2):
        s.x = (x - .32, x + .32); s.p = [G.Pessoa(b, sorriso=sorriso, **k) for k in (GUIADA, GUIA)]
        s.o = [pessoa('dupla', p, de_pessoa(mats_num(n)), c) for p, n, c in zip(s.p, (264, 'GUIA'), ((.75, .03, .05), (.95, .62, .03)))]
        s.c = tubo('cordinha', np.zeros((9, 3)), .009, liso('cordinha', (.9, .9, .9), .6))

    def em(s, z, pose):
        """pose(i) dá os ângulos de cada um; devolve o ponto mais à frente"""
        fr, m = -1e9, []
        for i, l in ((0, 'l'), (1, 'r')):
            a = {**pose(i), 'fe' + l: 6, 'ba' + l: 9}; X = s.p[i].pose(a, raiz=(s.x[i], 0, z)); move(s.o[i], X); fr = max(fr, X[:, 2].max()); m.append(s.p[i].mao(l))
        q = np.linspace(0, 1, 9)[:, None]; P = m[0] * (1 - q) + m[1] * q - [0, .05, 0] * (4 * q * (1 - q)); s.c.data.splines[0].points.foreach_set('co', np.c_[bl(P), np.ones(9)].ravel()); s.c.data.update_tag()
        return fr


def elenco(b):
    """dez corredores diferentes para o pelotão"""
    r = np.random.default_rng(5); L = []
    for i in range(12):
        sx = 'female' if i % 2 else 'male'; e = r.dirichlet((.5, .3, .9)); pl = [0, 1, 2, 3, 5, 1, 4, 0, 2, 1, 3, 0][i]
        L.append(G.Pessoa(b, sexo=sx, etnia=tuple(e), pele=pl, cabelo=int(r.integers(0, 5)) if pl < 2 else 0, corte='preso' if sx == 'female' else ['curto', 'raspado', 'volumoso', 'curto', 'curto', 'raspado'][i // 2], camisa='regata' if i % 3 else 'manga',
                          calcao=[(.015, .015, .02), (.02, .02, .07), (.12, .12, .13), (.10, .01, .20)][i % 4], comp=r.uniform(.4, .65), tenis=CORES[int(r.integers(0, 6))], altura=(1.65 if i % 2 else 1.77) + r.uniform(-.06, .07), forca=r.uniform(.3, .6), magro=r.uniform(.1, .8),
                          barba=.6 if i in (4, 8) else 0, bone=CORES[int(r.integers(0, 9))] if i in (2, 3, 7, 10) else None, numero=1, semente=i))
    return L


def plateia(b, mats, vagas, giro):
    """público: poses guardadas e repetidas, com cor de roupa sorteada"""
    r = np.random.default_rng(9); g = []
    for i in range(10):
        sx = 'female' if i % 2 else 'male'; pl = [0, 2, 3, 1, 5, 0, 1, 4, 2, 1][i]
        g.append(G.Pessoa(b, sexo=sx, etnia=tuple(r.dirichlet((.5, .3, .9))), pele=pl, cabelo=int(r.integers(0, 5)) if pl < 2 else 0, corte=['curto', 'preso', 'volumoso', 'preso', 'curto'][i % 5], camisa='manga', calcao=[(.03, .05, .12), (.02, .02, .02), (.25, .2, .14)][i % 3], comp=.98 if i % 3 else .5,
                          altura=(1.63 if i % 2 else 1.75) + r.uniform(-.06, .08), magro=r.uniform(0, .5), forca=.3, sorriso=.7, bone=CORES[int(r.integers(0, 9))] if i in (4, 7) else None, roupa='rua', semente=30 + i))
    N, me = 8, {}
    for i, p in enumerate(g):
        for v in range(4):
            for k in range(N):
                me[i, v, k] = None
    O = []
    for (x, y, z) in vagas:
        i, v = int(r.integers(0, 10)), int(r.integers(0, 4)); O.append((obj('publico', D.meshes.new('v'), (x, y, z), giro(x, y) + r.uniform(-.3, .3), cor=CORES[int(r.integers(0, 12))]), i, v, int(r.integers(0, N))))

    def quadro_(t):
        for o, i, v, f in O:
            k = (int(t * 12) + f) % N
            if me[i, v, k] is None:
                q = g[i]; X = q.pose(G.torcendo(k / N * 2 * math.pi / (7 + v % 3), v)); me[i, v, k] = malha(f'p{i}{v}{k}', bl(X), q.F, mats, q.M, q.C, q.U)
            o.data = me[i, v, k]
    return quadro_


class Confete:
    def __init__(s, n, origem, vel, cores, sem=0, t0=0.):
        r = np.random.default_rng(sem); s.n, s.t0 = n, t0
        s.o = np.array([origem(r) for _ in range(n)]); s.v = np.array([vel(r) for _ in range(n)]); s.w = r.uniform(4, 13, (n, 1)); s.f = r.uniform(0, 6, (n, 3)); s.e = r.uniform(.012, .024, n)
        m = No('confete', Roughness=.4); a = m.n('VertexColor', layer_name='cor'); m.cor(a.outputs[0])
        s.ob = obj('confete', malha('confete', np.zeros((4 * n, 3)), np.arange(4 * n).reshape(-1, 4), [m.m], cor=np.repeat(np.array(cores)[r.integers(0, len(cores), n)], 4, 0), liso_=False))

    def em(s, t):
        t = t - s.t0; s.ob.hide_render = t <= 0
        if t <= 0: return
        k = 1.9  # o ar freia o papel, que depois cai devagar
        p = s.o + s.v * (1 - np.exp(-k * t)) / k - np.array([0, 0, 1.]) * 1.15 * (t - (1 - np.exp(-k * t)) / k); p[:, :2] += .12 * np.sin(t * 3 + s.f[:, :2])
        q = s.f + s.w * t; a = np.c_[np.cos(q[:, 0]), np.sin(q[:, 0]) * np.cos(q[:, 1]), np.sin(q[:, 1])]; a /= np.linalg.norm(a, axis=1, keepdims=True)
        c = np.cross(a, np.c_[np.sin(q[:, 2]), np.cos(q[:, 2]), .3 * np.ones(s.n)]); c /= np.linalg.norm(c, axis=1, keepdims=True); e = s.e[:, None]
        V = np.stack([p - a * e - c * e * .6, p + a * e - c * e * .6, p + a * e + c * e * .6, p - a * e + c * e * .6], 1); s.ob.data.vertices.foreach_set('co', V.reshape(-1, 3).astype('f4').ravel()); s.ob.data.update()


def solta(v, k, t):
    """distância percorrida t segundos depois de arrancar, até a velocidade v"""
    t = max(0, t); return v * (t - (1 - math.exp(-k * t)) / k)


# ---- cenas: cada uma monta tudo e devolve a função que prepara o instante t ----
CEU = dict(elev=33, azim=171, forca=.085)


def largada(b):
    """todos atrás da linha (y > 0) até o tiro; depois o pelotão vem na direção da câmera"""
    ceu(**CEU); cidade(-16, 75); grades(-14, 60); portico(0, 'LARGADA'); pintada(0, False)
    mt = [de_pessoa(mats_num(n)) for n in (27, 142, 305, 418, 586, 731)]; E = elenco(b); r = np.random.default_rng(21); L = []
    for f in range(12):
        for c in range(9):
            i = len(L); L.append(dict(p=E[(c * 5 + f * 7 + int(r.integers(0, 3))) % 12], x=(c - 4) * 1.06 + (f % 2 - .5) * .45 + r.uniform(-.14, .14), y=1.0 + f * .92 + r.uniform(0, .22), v=r.uniform(4.4, 5.6), d=.02 + .075 * f + r.uniform(0, .13), f=r.uniform(0, .12), k=int(r.integers(0, 6)), cor=CORES[int(r.integers(0, 12))]))
    for q, (c, h) in zip([3, 1, 5, 7, 2], zip(HC, H)):  # os cinco do pódio largam na primeira fila
        L[q].update(p=G.Pessoa(b, numero=1, semente=60 + q, **h), cor=c, v=5.6, d=.02)
    TODOS = [(TURMA[0], -2.2, 1.0, 4.3), (TURMA[1], -1.58, 1.15, 4.1), (TURMA[6], .62, 1.0, 4.2), (TURMA[3], -.93, 1.0, 4.3), (TURMA[4], .95, 2.0, 4.2), (TURMA[7], -.35, 2.75, 4.4), (TURMA[2], 2.75, 1.1, 4.2)]
    L = [q for q in L if not (q['y'] < 1.7 and abs(q['x']) < 3) and all((q['x'] - x) ** 2 + (q['y'] - y) ** 2 > .4 for _, x, y, _ in TODOS)]
    L.append(dict(p=G.Pessoa(b, numero=1, semente=60, **H[0]), x=-1.27, y=2.0, v=5.6, d=.02, f=.05, k=1, cor=HC[0]))
    L += [dict(p=G.Pessoa(b, numero=1, semente=90 + i, sorriso=.5, **h), x=x, y=y, v=v, d=.05, f=.03 * i, k=i, cor=c) for i, ((h, c), x, y, v) in enumerate(TODOS)]
    cr = cadeirante(b, mt[4], -.15, .3); L = [q for q in L if (abs(q['x'] - cr['x']) > .74 or q['y'] > 2.3) and (abs(q['x'] - 1.6) > .7 or q['y'] > 2.6)]  # vagas na primeira fila
    dp = Dupla(b, 1.6)
    for i, q in enumerate(L):
        q['o'] = pessoa(f'c{i}', q['p'], mt[i % 6], q['cor'])
    pub = plateia(b, mt[0], [(s * (6.15 + .62 * j + r.uniform(-.1, .1)), y + r.uniform(-.2, .2) + .3 * j, .12) for s in (-1, 1) for j in range(2) for y in np.arange(-9, 24, .8)], lambda x, y: (-math.pi / 2 if x > 0 else math.pi / 2) + (.35 if x > 0 else -.35))
    luz = [[obj('luz', torno_, (x, -.42, 4.72)) for x in (-.55, 0, .55)] for torno_ in [disco(m) for m in (brilho('apagada', (.05, .01, .01), .3), brilho('vermelha', (1, .04, .02), 9), brilho('verde', (.05, 1, .2), 9))]]
    caixa('painel', 0, -.3, 4.47, 1.8, .16, .5, liso('painel', (.01, .01, .012), .4))
    cam = camera((0, -10, 3), (0, 3, 1.6), 25)

    def em(t):
        fr = 1e9
        for i, q in enumerate(L):
            u = t - TIRO - q['d']; s = solta(q['v'], 2.3, u); esq = q['k'] % 2
            a = G.mistura(G.largada(t, q['k']), G.correndo((.62 if esq else .12) + q['f'] + s / 2.7, min(1, .55 + max(0, u) * .6), q['k'] % 3), G.sm(0, .34, u))
            X = q['p'].pose(a, raiz=(q['x'], 0, -q['y'] + s)); move(q['o'], X)
            if t < TIRO: fr = min(fr, -X[:, 2].max())
        s = solta(5.2, 2.3, t - TIRO - .04); f = dp.em(-1.1 + s, lambda i: G.mistura(G.largada(t, 1 - i), G.correndo((.62 if i == 0 else .12) + s / 2.7, min(1, .55 + max(0, t - TIRO) * .6)), G.sm(0, .34, t - TIRO - .04)))
        if t < TIRO: fr = min(fr, -f)
        s = solta(5.9, 1.9, t - TIRO - .02); rola(cr, -1.75 + s, s, 0 if t < TIRO else (t - TIRO) / .62, float(G.sm(TIRO, TIRO + .3, t)))
        if t < TIRO: fr = min(fr, 1.75 - Cadeira.FRENTE - Cadeira.RF)
        assert fr > .15, f'corredor na linha ou depois dela: {fr:.2f} m'
        for e in range(3):
            for j, o in enumerate(luz[e]):
                o.hide_render = e != (2 if t >= TIRO else 1 if t >= .12 + .2 * j else 0)
        pub(t); k = G.sm(0, T1, t); z = solta(2.6, 1.5, t - TIRO)
        mira(cam, (.6 - .6 * k, -8.8 - z * .55 + .6 * (1 - k), 3.7 - .9 * k), (0, 4, 2.95 - .1 * k))
    return em


def disco(m):
    a = np.arange(28) * 2 * np.pi / 28
    return malha('disco', np.r_[[[0, 0, 0]], np.c_[.17 * np.cos(a), 0 * a, .17 * np.sin(a)]], [[0, 1 + i, 1 + (i + 1) % 28] for i in range(28)], [m])


def chegada(b):
    ceu(**CEU); cidade(-28, 75); grades(-26, 60); portico(0, 'CHEGADA'); pintada(0, True)
    mt = [de_pessoa(mats_num(n)) for n in (27, 142, 305, 418, 586, 731)]; E = elenco(b); r = np.random.default_rng(33); L = []
    V = 5.7; TV = TC - T1  # o vencedor cruza em TC
    for (x, y, f), h, c in zip([(.12, 0, .1), (.74, 1.0, .55), (-.55, 3.3, .3), (2.7, 3.7, .8), (.6, 4.7, .05)], H, HC):
        L.append(dict(p=G.Pessoa(b, numero=1, semente=60, sorriso=.8 if not L else .2, **h), x=x, y=y, f=f, cor=c, v=V))
    cr = cadeirante(b, mt[4], 1.52, .8); dp = Dupla(b, -1.32, .7)
    while len(L) < 92:
        x, y = r.uniform(-4.7, 4.7), 7 + 40 * r.random() ** 1.15
        if all((x - q['x']) ** 2 + ((y - q['y']) / 1.35) ** 2 > .72 for q in L):
            L.append(dict(p=E[int(r.integers(0, 12))], x=x, y=y, f=r.random(), cor=CORES[int(r.integers(0, 12))], v=V + r.uniform(-.5, .2)))
    for i, q in enumerate(L):
        q['o'] = pessoa(f'c{i}', q['p'], mt[i % 6], q['cor'])
    pub = plateia(b, mt[0], [(s * (6.15 + .62 * j + r.uniform(-.1, .1)), y + r.uniform(-.2, .2) + .3 * j, .12) for s in (-1, 1) for j in range(2) for y in np.arange(-17, 22, .8)], lambda x, y: (-math.pi / 2 if x > 0 else math.pi / 2) + (.4 if x > 0 else -.4))
    n = 60; xs = np.linspace(-2.6, 2.6, n); F = np.array([[i, i + 1, n + i + 1, n + i] for i in range(n - 1)])
    fita = obj('fita', malha('fita', np.zeros((2 * n, 3)), F, [liso('fita', ROSA, .5)]))
    for s in (-1, 1): tubo('poste', [(s * 2.6, 0, 0), (s * 2.6, 0, 1.25)], .025, liso('poste', (.8, .8, .8), .4))
    conf = [Confete(260, lambda r, s=s: (s * 4.6, .2, 2.2), lambda r, s=s: (-s * r.uniform(1, 8), r.uniform(-7, 2), r.uniform(3, 9)), [LIMA, ROSA, LILAS, (1, 1, 1), OURO], 4 + s, TV) for s in (-1, 1)]
    cam = camera((0, -10, 2), (0, 0, 2), 27)

    def em(t):
        t -= T1; w = t if t < TV else TV + (t - TV) * .5  # câmera lenta depois da fita
        lid = V * (TV - w) + .22
        for i, q in enumerate(L):
            y = q['y'] + lid + (V - q['v']) * w; a = G.correndo(q['f'] + w / .70 * q['v'] / V, 1., i % 3)
            if i == 0:
                k = G.sm(TV - .12, TV + .22, t); v = G.vetores(a); a = G.mistura(v, {**v, 'brl': (.52, .84, .1), 'anl': (.30, .95, .05), 'brr': (-.52, .84, .1), 'anr': (-.30, .95, .05), 'ombl': 20, 'ombr': 20, 'inc': 0, 'cab': -10, 'punho': 1.}, k) if k > 0 else a
            X = q['p'].pose(a, raiz=(q['x'], 0, -y)); move(q['o'], X)
            if i == 0: pe = -X[(X[:, 1] > 1.12) & (X[:, 1] < 1.3) & (abs(X[:, 0] - q['x']) < .12), 2].max() - .015
        rola(cr, -(2.0 + lid), V * w, w / .58 + .1); dp.em(-(2.0 + lid), lambda i: G.correndo(w / .70 + .5 * i))
        if pe < 0:  # fita no peito, com as pontas soltas voando para trás
            dx = np.abs(xs - L[0]['x']); m = np.clip(dx - .17, 0, None); so = min(1, -pe / .5)
            yy = pe + np.where(m > 0, m * (1 - .5 * so) * so + (1 - so) * np.minimum(m * .9, -pe), 0); xx = L[0]['x'] + np.sign(xs - L[0]['x']) * np.minimum(dx, .17 + m * (1 - .7 * so)); zz = 1.2 - .12 * so * m + .035 * so * np.sin(m * 4 - t * 16) * np.minimum(1, m * 3)
        else: xx, yy, zz = xs, 0 * xs, 1.2 + 0 * xs
        fita.data.vertices.foreach_set('co', np.r_[np.c_[xx, yy, zz], np.c_[xx, yy, zz + .1]].astype('f4').ravel()); fita.data.update()
        for c in conf: c.em(t if t < TV else TV + (t - TV) * .7)
        pub(t); k = G.sm(0, T2 - T1, t)
        mira(cam, (-.9 + 1.0 * k, lid - 9.2 + 4.3 * k, 2.5 - .9 * k), (.1 * k, lid + 1.5, 2.25 + .1 * k))
    return em


def trofeu(mat, base, e):
    """taça com duas alças e base; altura de 0,42 m em escala 1; (0,0,0) no meio da haste, onde a mão segura"""
    p = [(.001, .30), (.085, .30), (.092, .295), (.088, .22), (.070, .12), (.040, .055), (.018, .03), (.014, -.02), (.020, -.035), (.014, -.05), (.018, -.07), (.045, -.09), (.05, -.10)]
    L = [torno('taca', p[1:], mat, esc=e), torno('taca2', [(.001, -.10), (.062, -.10), (.066, -.105), (.066, -.16), (.001, -.16)], base, esc=e)]
    for s in (-1, 1):
        t = tubo('alca', [(s * (.082 + .055 * math.sin(a) ** .8), 0, .27 - .15 * a / math.pi) for a in np.linspace(0.001, math.pi - .001, 14)], .008, mat); t.scale = (e,) * 3; L.append(t)
    for o in L: o.modifiers.new('n', 'SUBSURF').levels = 0 if o.type == 'MESH' else 0
    return L


def podio(b):
    """cinco degraus: 1º no meio, 2º e 3º ao lado, 4º e 5º nas pontas; todos com medalha e troféu"""
    ceu(**CEU); cidade(-14, 45); caixa('palco', 0, 1.0, 0, 7, 5.6, .30, liso('palco', (.03, .012, .09), .35)); caixa('fio', 0, -1.82, .24, 7, .05, .06, brilho('fio', LIMA, 1.6))
    im = faixa('fundo', 1300, 860, ROXO, [('logo', 220 + 430 * (c % 3) - (215 if l % 2 else 0), 90 + 170 * l, 260, (.42, .28, .9), (.45, .7, .1)) for l in range(5) for c in range(4)])
    quadro('fundo', im, 5.6, 3.7, (0, 2.35, .3)); caixa('moldura', 0, 2.42, .3, 5.76, .1, 3.8, liso('moldura', LILAS, .4))
    mets = [OURO, PRATA, BRONZE, (.62, .66, .74), (.62, .66, .74)]
    alt, xs, W = [1.05, .80, .60, .42, .28], [0, -.76, .76, -1.52, 1.52], .75
    frente = [LIMA, ROSA, LILAS, (.32, .16, .95), (.32, .16, .95)]; r = np.random.default_rng(8); L = []; mt = [de_pessoa(mats_num(n)) for n in (27, 142, 305, 418, 586)]
    for i, h in enumerate(H):
        x, z = xs[i], .30 + alt[i]
        caixa('degrau', x, .1, .30, W, .95, alt[i], liso('degrau', (.88, .87, .92), .35), canto=.015)
        im = Image.new('RGB', (300, 300), S(frente[i])); ImageDraw.Draw(im).text((150, 142), str(i + 1), font=fonte(250), fill=S(NOITE if i == 0 else (1, 1, 1)), anchor='mm'); quadro('n', imagem(f'pos{i}', im), min(.62, alt[i] * .86), min(.62, alt[i] * .86), (x, -.381, .30 + alt[i] * .5 - min(.62, alt[i] * .86) / 2))
        p = G.Pessoa(b, numero=1, semente=60, sorriso=.95, medalha=mets[i], **h); e = [1.15, 1.0, .92, .8, .8][i]
        m = No('metal', Base_Color=(*mets[i], 1), Metallic=1., Roughness=.27).m
        L.append((p, pessoa(f'h{i}', p, mt[i], HC[i]), x, z, trofeu(m, liso('base', (.012, .010, .014), .25), e), i))
    pub = plateia(b, mt[0], [(x, y, 0) for y in np.arange(4.2, 12, 1.1) for x in np.arange(-5, 5.1, .75)], lambda x, y: 0)
    conf = [Confete(420, lambda r: (r.uniform(-2.6, 2.6), r.uniform(-1.6, 1.6), r.uniform(4.2, 8.2)), lambda r: (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1.5, .5)), [LIMA, ROSA, LILAS, (1, 1, 1), OURO], 12, -.6), *[Confete(150, lambda r, s=s: (s * 2.9, -.6, .4), lambda r, s=s: (-s * r.uniform(.5, 4.5), r.uniform(-1.5, 1.5), r.uniform(6, 13)), [LIMA, ROSA, OURO, (1, 1, 1)], 14 + s, .05) for s in (-1, 1)]]
    cam = camera((0, -7, 2), (0, 0, 2), 30)
    a0 = dict(cxl=2, jol=2, tol=0, cxr=-1, jor=3, tor=0, inc=0, pel=0, cab=-4, punho=.85, voo=0, abl=4, abr=4)

    def em(t):
        t -= T2
        for p, o, x, z, tr, i in L:
            s = math.sin(t * 6 + i * 1.3); sobe = float(G.sm(-.1 + .08 * i, .45 + .08 * i, t)); a = {**a0, 'tor': 3 * s, 'cxl': 2 + 2 * s, 'olha': [0, 8, -8, 12, -12][i], 'tomba': 3 * s}
            baixo = dict(brl=(.42, -.80, .35), anl=(-.55, .15, .8), brr=(-.42, -.80, .35), anr=(.55, .15, .8))
            if i == 0: alto = dict(brl=(.55, .80, .25), anl=(-.60, .78, .15), brr=(-.55, .80, .25), anr=(.60, .78, .15), ombl=22, ombr=22, cab=-9)
            else:  # troféu na mão de dentro, outra mão acena
                d, f = ('l', 'r') if i in (1, 3) else ('r', 'l'); g = 1 if d == 'l' else -1
                alto = {'br' + d: (g * .40, -.55, .60), 'an' + d: (g * -.12, .90, .38), 'br' + f: (-g * .62, .72, .2), 'an' + f: (-g * (.28 + .16 * s), .95, .15), 'omb' + f: 16, 'punho' + f: .15}
            a = G.mistura({**a, **baixo}, {**a, **alto}, sobe); X = p.pose(a, raiz=(x, z, -.05)); move(o, X)
            q = (p.mao('l') + p.mao('r')) / 2 if i == 0 else p.mao('l' if i in (1, 3) else 'r')
            for k in tr: k.location = (q[0], -q[2] - .035, q[1] + (.03 if i else -.03))
        pub(t); [c.em(t) for c in conf]; k = 1 - (1 - min(1, t / 1.7)) ** 3
        mira(cam, (.7 * (1 - k), -3.9 - 3.6 * k - .1 * t, 2.7 - .55 * k), (0, 0, 2.85 - .2 * k))
    return em


# ---- no percurso e na chegada: a torcida e o objetivo de cada um ----
ALTO = dict(brl=(.52, .84, .1), anl=(.30, .95, .05), brr=(-.52, .84, .1), anr=(-.30, .95, .05), ombl=20, ombr=20, inc=0, cab=-8, punho=1.)


def torcida(b):
    """no meio da prova: cartazes, palmas e a mão estendida na grade para quem passa"""
    ceu(**CEU); cidade(-16, 75); grades(-14, 60); r = np.random.default_rng(41); E = elenco(b); L = []
    mt = [de_pessoa(mats_num(n)) for n in (27, 142, 305, 418, 586, 731)]
    for (h, c), x, y, f in ((TURMA[1], 4.72, 0, .1), (TURMA[3], 3.95, 2.3, .45), (TURMA[4], 4.6, 4.2, .7)):
        L.append(dict(p=G.Pessoa(b, numero=1, semente=90 + len(L), sorriso=.8, **h), x=x, y=y, f=f, cor=c))
    while len(L) < 34:
        x, y = r.uniform(-3.5, 4.7), 4.6 + 26 * r.random()
        if all((x - q['x']) ** 2 + ((y - q['y']) / 1.35) ** 2 > .72 for q in L) and not (.6 < x < 3.6 and y < 7): L.append(dict(p=E[int(r.integers(0, 12))], x=x, y=y, f=r.random(), cor=CORES[int(r.integers(0, 12))]))
    for i, q in enumerate(L): q['o'] = pessoa(f'c{i}', q['p'], mt[i % 6], q['cor'])
    cr = cadeirante(b, mt[4], 3.28, .8); dp = Dupla(b, 2.75, .6); F = []
    pub = plateia(b, mt[0], [(6.75 + .62 * j + r.uniform(-.1, .1), y + r.uniform(-.2, .2), .12) for j in range(3) for y in np.arange(-3, 24, .75)], lambda x, y: -math.pi / 2 + .5)
    def frente(h, c, y, placa=None, cor=None, x=6.02, k=0, g=-1.0):
        p = G.Pessoa(b, semente=120 + len(F), sorriso=.95, **{**h, 'comp': .98, 'roupa': 'rua'}); q = dict(p=p, o=pessoa('t', p, mt[0], c), y=y, x=x, k=k, g=g)
        if placa:
            im = Image.new('RGB', (620, 400), S(cor)); d = ImageDraw.Draw(im); ln = placa.split('/'); tam = min(230 if len(ln) == 1 else 170, int(560 / max(fonte(100).getlength(l) for l in ln) * 100))
            for i, l in enumerate(ln): d.text((310, 200 + (i - (len(ln) - 1) / 2) * tam * 1.02), l, font=fonte(tam), fill=S(NOITE if cor in (LIMA, (1, 1, 1)) else (1, 1, 1)), anchor='mm')
            q['s'] = quadro('placa', imagem(f'placa{len(F)}', im), .80, .52, (0, 0, 0), -.45)
        F.append(q)
    frente(*TURMA[7], -.35, k=1); frente(*TURMA[5], .45, 'VAI,/VOVÓ!', LIMA, k=0)
    frente(dict(sexo='female', etnia=(0, 0, 1), pele=1, cabelo=1, corte='preso', altura=1.66, camisa='manga', magro=.3, calcao=(.03, .05, .12)), (.85, .85, .85), 1.75, 'VOCÊ/CONSEGUE', ROSA)
    frente(dict(sexo='male', etnia=(.9, 0, .1), pele=3, corte='curto', altura=1.80, camisa='manga', magro=.3, calcao=(.02, .02, .02)), (.32, .16, .95), 3.3, 'FALTA/POUCO!', (1, 1, 1), x=6.1)
    frente(dict(sexo='male', etnia=(0, .9, .1), pele=5, corte='volumoso', altura=1.72, camisa='manga', magro=.3, calcao=(.02, .02, .02)), LIMA, 5.0, 'BORA!', ROXO, x=6.1)
    cam = camera((0, -10, 2), (0, 0, 2), 32)

    def em(t):
        t -= T1; V = 5.2; an = 5.2 * (t - .5)  # a mão encosta em 0,5 s
        for i, q in enumerate(L):
            a = G.correndo(q['f'] + t / .72, 1., i % 3)
            if i == 0:
                k = float(G.sm(.05, .4, t) * (1 - G.sm(.62, .9, t))); v = G.vetores(a); a = G.mistura(v, {**v, 'brl': (.86, .12, .50), 'anl': (.80, .50, .30), 'punhol': 0., 'olha': 22}, k) if k > 0 else a
            move(q['o'], q['p'].pose(a, raiz=(q['x'], 0, -q['y'] + an)))
        rola(cr, -.9 + an, V * t, t / .6 + .1); dp.em(-4.6 + an, lambda i: G.correndo(t / .72 + .5 * i))
        for q in F:
            s = math.sin(t * 9 + q['y'] * 2); a = dict(cxl=3, jol=5, tol=2, cxr=-2, jor=5, inc=4, tor=3 * s, pel=0, cab=0, punho=.8, voo=.03 * abs(s), abl=5, abr=5)
            if q['k']: a.update(inc=14, brr=(-.10, .30, .95), anr=(.05, .50, .86), punhor=0., brl=(.5, .8, .2), anl=(.2, .97, .1), ombl=16, tor=12)
            else: a.update(brl=(.55, .55, .55), anl=(.12, .97, .18), brr=(-.55, .55, .55), anr=(-.12, .97, .18), ombl=14, ombr=14)
            g = -1.35 if q['k'] else q['g']; move(q['o'], q['p'].pose(a, raiz=(q['x'], .12, -q['y']), giro=g))
            if 's' in q: h = (q['p'].mao('l') + q['p'].mao('r')) / 2; q['s'].location = (h[0] - .05, -h[2] - .06, h[1] - .06)
        pub(t); k = float(G.sm(0, T2 - T1, t)); mira(cam, (.35 + .5 * k, -6.0 + .5 * k, 1.8), (4.28, 1, 1.62))
    return em


def conquistas(b):
    """chegada sem fita: cada um comemora o próprio objetivo; os nomes vêm de rotulos()"""
    ceu(**CEU); cidade(-28, 75); grades(-26, 60); portico(0, 'CHEGADA'); pintada(0, True); E = elenco(b); r = np.random.default_rng(52); L = []
    mt = [de_pessoa(mats_num(n)) for n in (27, 142, 305, 418, 586, 731)]
    PAI = P_('male', (0, 0, 1), 1, 1.79, (.02, .42, .85), cabelo=1, corte='curto', barba=.7, camisa='manga', comp=.6, magro=.4, tenis=(1, .35, .02))
    for (h, c), x, y, f, tx, dy in ((PAI, -.42, 0, .1, 'CORRI COM MEU FILHO', .92), (TURMA[5], .17, .05, .6, '', 0), (TURMA[3], 1.18, .55, .35, 'MEU PRIMEIRO 5 KM', .62), (TURMA[1], -1.38, .8, .8, 'VOLTEI A CORRER', .62)):
        L.append(dict(p=G.Pessoa(b, numero=1, semente=140 + len(L), sorriso=.95, **h), x=x, y=y, f=f, cor=c, tx=tx, dy=dy))
    while len(L) < 60:
        x, y = r.uniform(-4.7, 4.7), 6.6 + 34 * r.random() ** 1.15
        if all((x - q['x']) ** 2 + ((y - q['y']) / 1.35) ** 2 > .72 for q in L): L.append(dict(p=E[int(r.integers(0, 12))], x=x, y=y, f=r.random(), cor=CORES[int(r.integers(0, 12))]))
    for i, q in enumerate(L): q['o'] = pessoa(f'c{i}', q['p'], mt[i % 6], q['cor'])
    cr = cadeirante(b, mt[4], 2.2, .9); dp = Dupla(b, -2.35, .9)
    pub = plateia(b, mt[0], [(s * (6.15 + .62 * j + r.uniform(-.1, .1)), y + r.uniform(-.2, .2) + .3 * j, .12) for s in (-1, 1) for j in range(2) for y in np.arange(-13, 22, .8)], lambda x, y: (-math.pi / 2 if x > 0 else math.pi / 2) + (.4 if x > 0 else -.4))
    conf = [Confete(260, lambda r, s=s: (s * 4.6, .2, 2.2), lambda r, s=s: (-s * r.uniform(1, 8), r.uniform(-7, 2), r.uniform(3, 9)), [LIMA, ROSA, LILAS, (1, 1, 1), OURO], 4 + s, .45) for s in (-1, 1)]
    cam = camera((0, -10, 2), (0, 0, 2), 27)

    def em(t):
        t -= T1; w = t if t < .8 else .8 + (t - .8) * .5; lid = 3.6 * (.8 - w); V = 3.6
        for i, q in enumerate(L):
            a = G.correndo(q['f'] + w / .74, .85, i % 3)
            if i < 4:
                v = G.vetores(a); s = {**v, **ALTO}
                if i == 0: s.update(brl=(.42, -.90, .1), anl=(.36, -.92, .16), ombl=0, punhol=.6)   # de mãos dadas com o filho
                if i == 1: s.update(brr=(-.50, .55, .1), anr=(-.42, .90, .1), ombr=10)
                a = G.mistura(v, s, float(G.sm(.35, .75, t)))
            move(q['o'], q['p'].pose(a, raiz=(q['x'], 0, -(q['y'] + lid))))
        rola(cr, -(2.6 + lid), V * w, w / .62 + .1); f = float(G.sm(.4, .8, t))

        def par(i):
            v = G.vetores(G.correndo(w / .74 + .5 * i, .85)); d, g = ('l', 1) if i == 0 else ('r', -1)
            return G.mistura(v, {**v, 'br' + d: (g * .30, .85, .25), 'an' + d: (g * .20, .97, .1), 'omb' + d: 14}, f)
        dp.em(-(2.7 + lid), par); [c.em(t) for c in conf]; pub(t); k = float(G.sm(0, 1.8, t))
        mira(cam, (-.5 + .5 * k, lid - 8.8 + 2.7 * k, 2.1 - .35 * k), (0, lid + 1.5, 2.15))
    em.gente = [(q['o'], q['tx'], q['dy']) for q in L[:4] if q['tx']] + [(cr['o'], 'EU COMPLETEI!', None), (dp.o[1], 'SEMPRE JUNTOS', 1.75)]
    return em


def rotulos(im, gente, forca=1.):
    """balões com o objetivo de cada um, acima da cabeça; gente = [(objeto, texto, folga em metros)]"""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    im = im.convert('RGBA'); k = im.width / 540; T = Image.new('RGBA', im.size); d = ImageDraw.Draw(T); a = round(255 * forca); B = []
    ponto = lambda x, y, z: (lambda v: (v.x * im.width, (1 - v.y) * im.height))(world_to_camera_view(C.scene, C.scene.camera, Vector((float(x), float(y), float(z)))))
    for o, tx, dy in gente:
        co = np.zeros(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); m = [i for i, x in enumerate(o.data.materials) if x.name.startswith('cabelo')][0]
        mi = np.zeros(len(o.data.polygons), 'i4'); o.data.polygons.foreach_get('material_index', mi); vi = np.array([v for p in np.nonzero(mi == m)[0][:400] for v in o.data.polygons[int(p)].vertices]); c = co[vi].mean(0)
        f = fonte(round(19 * k)); w = f.getlength(tx) / 2 + 12 * k; px, y = ponto(c[0], c[1], c[2] + .16 + dy if dy is not None else -.42); x = min(max(px, w + 6 * k), im.width - w - 6 * k); B.append((x, y, w, tx, f))
        if dy is not None: d.line((px, y, px, ponto(c[0], c[1], c[2] + .24)[1]), fill=(*S(LIMA), a), width=round(3 * k))
    for x, y, w, tx, f in B: d.rounded_rectangle((x - w, y - 15 * k, x + w, y + 15 * k), 15 * k, fill=(*S(LIMA), a)); d.text((x, y), tx, font=f, fill=(*S(NOITE), a), anchor='mm')
    return Image.alpha_composite(im, T).convert('RGB')


# ---- mosaico: um pódio por categoria, cada um renderizado no seu quadro e montado por monta() ----
def _par(i):
    a, g = [(GUIADA, GUIA), (dict(sexo='male', etnia=(0, .2, .8), pele=5, corte='curto', altura=1.77, magro=.6, tenis=(.65, 1, .05), oculos=True), dict(sexo='female', etnia=(0, 0, 1), pele=0, cabelo=3, corte='preso', altura=1.68, magro=.6, tenis=ROSA)),
            (dict(sexo='male', etnia=(1, 0, 0), pele=4, corte='raspado', altura=1.75, magro=.7, tenis=(1, .35, .02), oculos=True), dict(sexo='male', etnia=(0, 0, 1), pele=1, cabelo=1, corte='curto', altura=1.79, magro=.5, tenis=(.9, .9, .9))),
            (dict(sexo='female', etnia=(.8, 0, .2), pele=3, corte='preso', altura=1.65, magro=.5, tenis=ROSA, oculos=True), dict(sexo='female', etnia=(0, .8, .2), pele=5, corte='preso', altura=1.66, magro=.5, tenis=(.1, .8, 1))),
            (dict(sexo='male', etnia=(0, 0, 1), pele=0, cabelo=5, idade='old', corte='curto', altura=1.73, magro=.4, tenis=(.1, .8, 1), oculos=True), dict(sexo='male', etnia=(.6, 0, .4), pele=2, corte='curto', altura=1.78, magro=.5, tenis=(.65, 1, .05)))][i]
    return [(a, [(.75, .03, .05), (.02, .42, .85), LIMA, (.32, .16, .95), ROSA][i]), (g, (.95, .62, .03))]


CADS = [(CAD, CCOR), (dict(CAD, sexo='female', etnia=(0, 0, 1), pele=1, cabelo=3, corte='preso', barba=0, altura=1.64, bone=(1, .08, .37), camisa='regata'), LIMA), (dict(CAD, etnia=(1, 0, 0), pele=4, barba=0, bone=(.03, .03, .05)), (1, .28, .02)),
        (dict(CAD, etnia=(0, 1, 0), pele=5, barba=0, bone=(.65, 1, .05), camisa='regata'), (.32, .16, .95)), (dict(CAD, sexo='female', etnia=(.9, 0, .1), pele=3, corte='preso', barba=0, altura=1.62, bone=(.95, .7, .05)), ROSA)]
QUADROS = {  # nome: (posição e tamanho no vídeo de 540 x 1170, cor do fundo, quem sobe em cada degrau, largura e altura dos degraus, altura da vista em metros)
    'GERAL': ((6, 178, 528, 252), ROXO, [[(h, c)] for h, c in zip(H, HC)], .80, [.90, .68, .52, .36, .24], 3.75),
    '60+': ((6, 436, 261, 208), (.02, .20, .55), [[TURMA[i]] for i in (1, 2, 0, 8, 9)], .74, [.58, .44, .33, .23, .15], 3.24),
    'KIDS': ((273, 436, 261, 208), (.62, .22, .01), [[TURMA[i]] for i in (6, 5, 7, 10, 11)], .68, [.52, .40, .30, .21, .14], 2.92),
    'CADEIRANTES': ((6, 650, 528, 222), (.55, .02, .17), [[c] for c in CADS], 1.16, [.55, .42, .31, .21, .13], 3.3),
    'DEFICIÊNCIA VISUAL': ((6, 878, 528, 222), (.01, .26, .22), [_par(i) for i in range(5)], 1.26, [.55, .42, .31, .21, .13], 3.28)}


def categoria(b, nome):
    (_, _, tw, th), fundo, gente, W, alt, vista = QUADROS[nome]; cad, dupla = nome == 'CADEIRANTES', nome == 'DEFICIÊNCIA VISUAL'
    ceu(**CEU); caixa('palco', 0, 1, -.1, 12, 9, .1, liso('palco', tuple(.25 * v for v in fundo), .35))
    im = faixa('f' + str(len(nome)), 1300, 860, fundo, [('logo', 220 + 430 * (c % 3) - (215 if l % 2 else 0), 90 + 170 * l, 250, tuple(min(1, v + .22) for v in fundo), tuple(min(1, v + .3) for v in fundo)) for l in range(5) for c in range(4)])
    [quadro('fundo', im, 7.4, 4.9, (x, 2.4, 0)) for x in (-7.4, 0, 7.4)]; n = len(gente); mets = [OURO, PRATA, BRONZE, (.62, .66, .74), (.62, .66, .74)]; xs = [0, -W * 1.01, W * 1.01, -W * 2.02, W * 2.02]; L = []
    for i, g in enumerate(gente):
        prof = 1.9 if cad else .95; caixa('degrau', xs[i], .1 - (.3 if cad else 0), 0, W, prof, alt[i], liso('degrau', (.88, .87, .92), .35), canto=.015)
        pl = Image.new('RGB', (300, 300), S(LIMA if i == 0 else fundo)); ImageDraw.Draw(pl).text((150, 142), str(i + 1), font=fonte(250), fill=S(NOITE if i == 0 else (1, 1, 1)), anchor='mm'); t = min(.62, alt[i] * .86)
        quadro('n', imagem(f'pos{i}', pl), t, t, (xs[i], .1 - (.3 if cad else 0) - prof / 2 - .006, alt[i] * .5 - t / 2)); m = No('metal', Base_Color=(*mets[i], 1), Metallic=1., Roughness=.27).m
        for j, (h, c) in enumerate(g):
            guia = dupla and j == 1; p = G.Pessoa(b, **{**h, 'numero': 1, 'semente': 60 + i + 5 * j, 'sorriso': .95, 'medalha': mets[i]}); q = dict(p=p, x=xs[i] + ((-.29, .29)[j] if dupla else 0), z=alt[i], i=i, j=j, guia=guia)
            q['o'] = pessoa('p', p, de_pessoa(mats_num('GUIA' if guia else [27, 142, 305, 418, 586][i] + j)), c)
            if cad: q['c'] = Cadeira((LIMA, ROSA, (.32, .16, .95), (.02, .42, .85), (.9, .9, .9))[i], (LIMA, ROSA, LILAS, (.1, .8, 1), OURO)[i])
            if not guia: q['t'] = trofeu(m, liso('base', (.012, .010, .014), .25), [1.1, .95, .88, .8, .8][i] * (.8 if nome == 'KIDS' else 1))
            L.append(q)
    conf = Confete(220, lambda r: (r.uniform(-1.6, 1.6) * vista * tw / th / 3, r.uniform(-1.4, 1.8), r.uniform(2.5, 6)), lambda r: (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1.5, .5)), [LIMA, ROSA, LILAS, (1, 1, 1), OURO], 12, -.6)
    alvo = vista / 2 - .42; dist = 8.; cam = camera((0, -dist, alvo + .75), (0, 0, alvo), 36 * dist / vista)
    a0 = dict(cxl=2, jol=2, tol=0, cxr=-1, jor=3, tor=0, inc=0, pel=0, cab=-4, punho=.85, voo=0, abl=4, abr=4)

    def em(t):
        for q in L:
            p, i = q['p'], q['i'] + 2 * q['j']; s = math.sin(t * 6 + i * 1.3); a = {**a0, 'tor': 3 * s, 'cxl': 2 + 2 * s, 'tomba': 3 * s}
            if cad: a = {**G.tocando(p, 0, 0), 'inc': 16, 'cab': -4, 'tomba': 3 * s}
            d, f = ('l', 'r') if (q['i'] in (1, 3)) != (dupla and q['j'] == 0) else ('r', 'l')
            if dupla: d, f = ('r', 'l') if q['j'] == 0 else ('l', 'r')  # troféu na mão de fora; as de dentro ficam dadas no alto
            g = 1 if d == 'l' else -1
            if not dupla and q['i'] == 0: a.update(brl=(.55, .80, .25), anl=(-.60, .78, .15), brr=(-.55, .80, .25), anr=(.60, .78, .15), ombl=22, ombr=22, cab=-9)
            elif dupla:
                a.update({'br' + f: (-g * .30, .80, .3), 'an' + f: (-g * .10, .97, .1), 'omb' + f: 14}); a.update({'br' + d: (g * .40, -.55, .60), 'an' + d: (g * -.02, .90, .38)} if not q['guia'] else {'br' + d: (g * .60, .74, .2), 'an' + d: (g * (.28 + .16 * s), .95, .15), 'omb' + d: 16, 'punho' + d: .15})
            else: a.update({'br' + d: (g * .40, -.55, .60), 'an' + d: (g * -.12, .90, .38), 'br' + f: (-g * .62, .72, .2), 'an' + f: (-g * (.28 + .16 * s), .95, .15), 'omb' + f: 16, 'punho' + f: .15})
            z = -.35 if cad else -.05; move(q['o'], p.pose(a, raiz=(q['x'], q['z'], z)))
            if cad: q['c'].move(q['x'], z, .4 * i); q['c'].p.location.z = q['z']
            if 't' in q:
                dois = not dupla and q['i'] == 0; k = (p.mao('l') + p.mao('r')) / 2 if dois else p.mao(d)
                for o in q['t']: o.location = (k[0], -k[2] - .035, k[1] + (-.03 if dois else .03))
        conf.em(t)
    return em


def monta(quadros):
    """junta as imagens das categorias em uma só, com cantos arredondados e o nome de cada uma"""
    k = A.largura / 540; T = Image.new('RGB', (A.largura, round(A.largura * 13 / 12) * 2), S(NOITE)); d = ImageDraw.Draw(T)
    for y in range(T.height): d.line((0, y, T.width, y), fill=tuple(int(a + (b - a) * y / T.height) for a, b in zip((74, 28, 150), (20, 4, 52))))
    for nome, im in quadros.items():
        x, y, w, h = (round(v * k) for v in QUADROS[nome][0]); m = Image.new('L', (w * 2, h * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 28 * k, fill=255)
        T.paste(im.convert('RGB').resize((w, h), Image.LANCZOS), (x, y), m.resize((w, h))); f = fonte(round(19 * k)); tw = d.textlength(nome, font=f)
        a = round(26 * k); cx, cy = x + 20 * k + tw / 2, y + 8 * k + a / 2
        d.rounded_rectangle((cx - tw / 2 - 12 * k, cy - a / 2, cx + tw / 2 + 12 * k, cy + a / 2), a / 2, fill=S(LIMA)); d.text((cx, cy), nome, font=f, fill=S(NOITE), anchor='mm')
    return T


CENAS = [(0, T1, largada), (T1, T2, chegada), (T2, FIM + 1, podio)]
if __name__ == '__main__':
    a, z, *p = map(int, A.quadros.split(':')); qs = range(a, z, *(p or [1])); base = G.Base(A.pasta)
    if A.categoria:  # um quadro do mosaico: SAIDA/NOME_000.png
        w, h = QUADROS[A.categoria][0][2:]; k = A.largura / 540; s = limpa(round(w * k), round(h * k), A.amostras); em = categoria(base, A.categoria)
        for q in qs: em(q / FPS); s.render.filepath = str(SAI / f'{A.categoria}_{q:03d}.png'); bpy.ops.render.render(write_still=True)
        sys.exit()
    for t0, t1, faz in CENAS:
        meus = [q for q in qs if t0 <= q / FPS + 1e-6 < t1 and not (SAI / f'{q:03d}.png').exists()]
        if not meus: continue
        s = limpa(A.largura, round(A.largura * 13 / 6 / 2) * 2, A.amostras); em = faz(base)
        for q in meus:
            i = time.time(); em(q / FPS); s.cycles.seed = 1; s.render.filepath = str(SAI / f'{q:03d}.png'); bpy.ops.render.render(write_still=True); print(f'quadro {q}: {time.time() - i:.1f} s', flush=True)
