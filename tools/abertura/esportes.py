"""Peças da cena dos outros esportes (Ciclo 491): apoio das mãos e dos pés, bicicleta, handbike, cadeira de quadra, bola e halteres.
Como em gente.py, as pessoas usam (x, altura, frente); os objetos do Blender usam (x, -frente, altura)."""
import math
import numpy as np
from cena import *
from gente import UN


def _dois(o, alvo, l1, l2, dobra):
    """dois ossos de o até o alvo, com a junta do lado de dobra; devolve as duas direções"""
    v = alvo - o; n = min(np.linalg.norm(v), .99 * (l1 + l2)); v = UN(v); c = np.clip((l1 ** 2 + n ** 2 - l2 ** 2) / (2 * l1 * n), -1, 1)
    g = UN(dobra - v * (dobra @ v)); e = v * l1 * c + g * l1 * math.sqrt(1 - c * c)
    return e, v * n - e


def posa(p, a, quadril, giro=0., maos=None, pes=None, cotovelo=(.8, -.5, -.4)):
    """pose com o quadril num ponto fixo (x, altura, frente). maos e pes são pontos (x, altura, frente) relativos ao quadril, antes do giro: {'l': ..., 'r': ...}"""
    b = p.base; J = p.J; a = {**dict(cxl=0, jol=5, tol=5, cxr=0, jor=5, tor=0, inc=0, pel=0, cab=0, punho=.85, brl=0, anl=20, brr=0, anr=20), **a}; k0 = b.i['pelvis']; osso = lambda n, l: b.i[f'{n}_{l}']
    comp = lambda n, m, l: np.linalg.norm(J[osso(m, l)] - J[osso(n, l)])
    p.pose(a)
    for l, q in (pes or {}).items():
        e, f = _dois(p.tm[osso('thigh', l)], p.tm[k0] + q, comp('thigh', 'calf', l), comp('calf', 'foot', l), np.array([0, .3, 1.]))
        th = lambda d: math.degrees(math.atan2(d[2], -d[1])); a['cx' + l] = th(e); a['jo' + l] = th(e) - th(f); a['to' + l] = a.get('ponta', 0) - th(f)
    if maos:
        p.pose(a)
        for l, q in maos.items():
            s = 1 if l == 'l' else -1; e, f = _dois(p.tm[osso('upperarm', l)], p.tm[k0] + q, comp('upperarm', 'lowerarm', l), comp('lowerarm', 'hand', l), np.array([s * cotovelo[0], *cotovelo[1:]])); a['br' + l], a['an' + l] = tuple(e), tuple(f)
    p.pose(a); dy = quadril[1] - p.leva(p.tm[k0])[1]
    return p.pose({**a, 'voo': a.get('voo', 0) + dy}, raiz=(quadril[0], 0, quadril[2]), giro=giro)


circ = lambda r, x=0., n=48: [(x, r * math.cos(a), r * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n]


class Peca:
    """grupo de objetos que anda e gira junto; origem no chão, sob o quadril"""
    def __init__(s, cor):
        s.p = s.vazio(None); s.rodas = []; s.q = No('quadro', Base_Color=(*cor, 1), Roughness=.25, Metallic=.3, Coat_Weight=.6).m
        s.preto = liso('borracha', (.012, .012, .014), .6); s.aco = No('aco', Base_Color=(.75, .76, .8, 1), Metallic=1., Roughness=.25).m

    def vazio(s, pai):
        o = D.objects.new('peca', None); C.scene.collection.objects.link(o); o.parent = pai
        return o

    def t(s, pts, r, mat=None, pai=None, ciclo=False):
        o = tubo('t', pts if ciclo else [(x, -z, y) for x, y, z in pts], r, mat or s.q, ciclo); o.parent = pai or s.p
        return o

    def roda(s, x, z, R, inc=0., raios=14, grossa=.013, aro=None):
        e = s.vazio(s.p); e.location = (x, -z, R * math.cos(inc)); e.rotation_euler = (0, inc, 0); s.t(circ(R - grossa), grossa, s.preto, e, True); s.t(circ(R - 2.6 * grossa), grossa * .7, aro or s.aco, e, True); s.rodas.append((e, R))
        for k in range(raios // 2):
            a = 2 * math.pi * k / raios; c, d = (R - 2.6 * grossa) * math.cos(a), (R - 2.6 * grossa) * math.sin(a); s.t([(0, -c, -d), (0, c, d)], .0022, s.aco, e)

    def move(s, x, z, giro=0., andou=0.):
        s.p.location = (x, -z, 0); s.p.rotation_euler = (0, 0, giro)
        for e, r in s.rodas: e.rotation_euler.x = andou / r


class Bicicleta(Peca):
    SELIM, PEDAL, MOV = (.98, -.20), .165, .28  # quadril (altura, frente), pedivela e altura do movimento central

    def __init__(s, cor):
        super().__init__(cor); s.roda(0, -.42, .34); s.roda(0, .60, .34); m = s.MOV
        for a, b, r in (((0, m, 0), (0, .80, -.17), .017), ((0, m, 0), (0, .80, .44), .021), ((0, .78, -.16), (0, .87, .42), .017), ((0, .75, .45), (0, .93, .40), .021), ((0, .80, -.17), (0, .90, -.20), .013), ((0, .93, .40), (0, .95, .42), .014)): s.t([a, b], r)
        for x in (-.045, .045): s.t([(x, m, 0), (x, .34, -.42), (x * .4, .76, -.16)], .008); s.t([(x * .3, .76, .45), (x, .34, .60)], .011)
        for x in (-1, 1): s.t([(0, .95, .42), (x * .19, .95, .42), (x * .20, .96, .50), (x * .20, .88, .52), (x * .20, .82, .45)], .014, s.preto)
        o = obj('selim', malha('selim', *ovo(.075, .035, .14)[:2], [s.preto])); o.location = (0, .20, .91); o.parent = s.p
        s.e = s.vazio(s.p); s.e.location = (0, 0, m); s.t(circ(.09, .05), .006, s.aco, s.e, True)
        for x in (-1, 1): s.t([(x * .07, 0, 0), (x * .09, x * s.PEDAL, 0)], .010, s.aco, s.e); s.t([(x * .09, x * s.PEDAL, 0), (x * .17, x * s.PEDAL, 0)], .014, s.preto, s.e)

    def pes(s, f):
        """pontos do tornozelo relativos ao quadril, para a volta f do pedal"""
        s.e.rotation_euler.x = 2 * math.pi * f; r = {}
        for l, x in (('l', 1), ('r', -1)):
            a = 2 * math.pi * f; r[l] = np.array([x * .10, s.MOV + x * s.PEDAL * math.cos(a) + .10 - s.SELIM[0], x * s.PEDAL * math.sin(a) - .09 - s.SELIM[1]])
        return r

    def maos(s): return {l: np.array([x * .205, 1.0 - s.SELIM[0], .40 - s.SELIM[1]]) for l, x in (('l', 1), ('r', -1))}


class Handbike(Peca):
    Q, EIXO, BRACO = .38, (.80, .30), .12  # altura do quadril, centro da manivela (altura, frente) e raio

    def __init__(s, cor):
        super().__init__(cor); claro = liso('aro', cor, .35)
        for x in (-1, 1): s.roda(x * .34, -.22, .33, x * -.12, aro=claro)
        s.roda(0, 1.02, .25, aro=claro); y, z = s.EIXO
        s.t([(-.31, .33, -.22), (.31, .33, -.22)], .018); s.t([(0, .33, -.22), (0, .24, .25), (0, .28, .62), (0, .62, .74)], .026); s.t([(0, .62, .74), (0, y, z)], .022)
        for x in (-1, 1): s.t([(0, .62, .74), (x * .05, .52, .88), (x * .05, .25, 1.02)], .011); s.t([(x * .10, .24, .55), (x * .16, .22, .92)], .012)
        carb = No('carbono', Base_Color=(.02, .02, .026, 1), Roughness=.35, Coat_Weight=.5).m
        for a, b in (((.27, .30), (.24, -.16)), ((.24, -.16), (.86, -.34))):
            V = [(x, -z_, y_) for (y_, z_) in (a, b) for x in (-.19, .19)]; o = obj('assento', malha('assento', V, [[0, 1, 3, 2]], [carb])); o.modifiers.new('s', 'SOLIDIFY').thickness = .03; o.parent = s.p
        s.e = s.vazio(s.p); s.e.location = (0, -z, y); s.t([(-.05, 0, 0), (.05, 0, 0)], .02, s.aco, s.e); s.t(circ(.10, 0), .006, s.aco, s.e, True)
        for x in (-1, 1): s.t([(x * .05, 0, 0), (x * .11, s.BRACO, 0)], .011, s.aco, s.e); s.t([(x * .11, s.BRACO, 0), (x * .23, s.BRACO, 0)], .017, s.preto, s.e)

    def maos(s, f):
        a = 2 * math.pi * f; s.e.rotation_euler.x = a
        return {l: np.array([x * .17, s.EIXO[0] + s.BRACO * math.cos(a) - s.Q, s.EIXO[1] + s.BRACO * math.sin(a) - .05]) for l, x in (('l', 1), ('r', -1))}


class CadeiraQuadra(Peca):
    """cadeira de quadra (tênis): rodas bem inclinadas, encosto baixo e proteção na frente"""
    Q = .62

    def __init__(s, cor):
        super().__init__(cor); claro = liso('aro', cor, .35)
        for x in (-1, 1):
            s.roda(x * .37, 0, .32, x * -.27, 18, .012, claro); s.roda(x * .17, .34, .045, 0, 0, .014); s.t([(x * .17, .09, .34), (x * .17, .22, .32)], .011)
            s.t([(x * .20, .52, -.20), (x * .20, .50, .22), (x * .16, .30, .38), (x * .13, .12, .50)], .015); s.t([(x * .20, .50, -.20), (x * .20, .80, -.25)], .013); s.t([(x * .20, .50, 0), (x * .29, .32, 0)], .015)
        s.t([(-.29, .32, 0), (.29, .32, 0)], .016); s.t([(-.30, .14, .30), (-.24, .14, .56), (.24, .14, .56), (.30, .14, .30)], .017); s.t([(-.13, .12, .50), (.13, .12, .50)], .015); s.t([(-.24, .14, .56), (-.18, .32, .37)], .010); s.t([(.24, .14, .56), (.18, .32, .37)], .010)
        for V in ([(-.2, .20, .53), (.2, .20, .53), (.2, -.22, .51), (-.2, -.22, .51)], [(-.2, .21, .56), (.2, .21, .56), (.2, .25, .80), (-.2, .25, .80)]):
            o = obj('lona', malha('lona', V, [[0, 1, 2, 3]], [s.preto])); o.modifiers.new('s', 'SOLIDIFY').thickness = .03; o.parent = s.p


def ovo(a, b, c, n=20, m=12):
    V = np.array([[a * math.sin(t) * math.cos(f), c * math.sin(t) * math.sin(f), b * math.cos(t)] for t in np.linspace(.001, math.pi - .001, m) for f in np.arange(n) * 2 * math.pi / n])
    return V, np.array([[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(m - 1) for j in range(n)])


def bola(r, tipo):
    """futebol: branca com gomos pretos; volei: amarela e azul; tenis: verde-limão com uma linha"""
    V, F = ovo(r, r, r, 64, 40); u = V / r; k = (1 + 5 ** .5) / 2
    if tipo == 'futebol':
        g = np.array([UN(np.array(v, float)) for a in (-1, 1) for b in (-k, k) for v in ((0, a, b), (a, b, 0), (b, 0, a))]); cor = np.where(((u @ g.T).max(1) > .925)[:, None], (.01, .01, .01), (.9, .9, .9))
    elif tipo == 'volei': cor = np.where((np.sin(np.arctan2(u[:, 1], u[:, 0]) * 3 + u[:, 2] * 2.5) > 0)[:, None], (1, .62, .02), (.02, .12, .62))
    else: cor = np.where((abs(np.hypot(u[:, 0] - .95, u[:, 2]) - .62) < .06)[:, None], (.9, .9, .9), (.55, .85, .02))
    m = No('bola', Roughness=.45); a = m.n('VertexColor', layer_name='cor'); m.cor(a.outputs[0])
    return obj('bola', malha('bola', V, F, [m.m], cor=cor))


class Raquete(Peca):
    """raquete de tênis: origem na mão, cabo na direção d e cordas de frente para n"""
    def __init__(s, cor):
        super().__init__(cor); fio = liso('corda', (.9, .9, .9), .5); aro = [(.125 * math.sin(a), 0, .53 + .165 * math.cos(a)) for a in np.arange(40) * math.pi / 20]
        L = [tubo('aro', aro, .011, s.q, True), tubo('cabo', [(0, 0, -.07), (0, 0, .14)], .017, s.preto), *[tubo('haste', [(0, 0, .14), (x, 0, .385)], .009, s.q) for x in (-.05, .05)]]
        for k in np.linspace(-.85, .85, 9):
            c = math.sqrt(1 - k * k); L += [tubo('corda', [(.125 * k, 0, .53 - .165 * c), (.125 * k, 0, .53 + .165 * c)], .002, fio), tubo('corda', [(-.125 * c, 0, .53 + .165 * k), (.125 * c, 0, .53 + .165 * k)], .002, fio)]
        for o in L: o.parent = s.p

    def poe(s, h, d, n):
        from mathutils import Matrix
        z = np.array([d[0], -d[2], d[1]]); y = np.array([n[0], -n[2], n[1]]); y = UN(y - z * (y @ z)); s.p.rotation_euler = Matrix(np.c_[np.cross(y, z), y, z].tolist()).to_euler(); poe(s.p, h)


def peso(larg, r, n, cor):
    """barra com n anilhas de cada lado, ao longo de x; origem no meio"""
    g = Peca(cor); g.t([(-larg / 2, 0, 0), (larg / 2, 0, 0)], .014, g.aco)
    for s in (-1, 1):
        for i in range(n):
            x = s * (larg / 2 - .04 - .055 * i); R = r * (1 - .14 * (i == 0 and n > 1)); o = torno('anilha', [(.012, -.022), (R - .012, -.022), (R, -.012), (R, .012), (R - .012, .022), (.012, .022)], g.q if i % 2 else g.preto); o.rotation_euler = (0, math.pi / 2, 0); o.location = (x, 0, 0); o.parent = g.p
    return g


def poe(o, p):
    """leva um objeto ao ponto (x, altura, frente)"""
    o.location = (p[0], -p[2], p[1])
