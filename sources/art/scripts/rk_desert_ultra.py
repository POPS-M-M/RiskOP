"""Kit désert « Ultra » : mêmes pièces que rk_desert.py (mêmes emprises, hauteurs, couleurs, portes), avec le détail poussé.
Règle de fidélité : chaque fonction consomme le générateur aléatoire de la scène (rnd) EXACTEMENT comme l'original, dans le
même ordre ; le détail ajouté tire ses hasards d'un générateur propre (graine = position). Ainsi la scène Ultra garde les
mêmes couleurs, portes, fenêtres et la même suite de tirages que la scène validée : rien ne bouge, tout s'enrichit.
Ajouts [I] : linteaux et appuis de fenêtres, grilles de bois, portes en planches encastrées avec seuil, soubassement,
fenêtres latérales et arrière, poutres rondes, jarres et cheminées sur les toits, rapiéçages d'enduit, auvents festonnés,
palmiers à folioles (palmes découpées), stipe annelé, noix de coco, buissons touffus.
"""
import math, random
from mathutils import Vector, noise
import rk_common as C, rk_lib as L, rk_desert as D
from rk_port import Frame, box, quad
import rk_port as K

H = C.hexc
TERRE, BLANC, PORTES, SOMBRE, BOIS_D, OR, DOMES = D.TERRE, D.BLANC, D.PORTES, D.SOMBRE, D.BOIS_D, D.OR, D.DOMES
ORIG = {n: getattr(D, n) for n in ('maison_terre', 'maison_blanche', 'maison_ouest', 'hutte_ronde', 'ruine', 'palmier', 'buisson', 'etal', 'tombeau')}
BOIS_C, ARGILE, LIN = H('#9a744c'), H('#b0603a'), H('#efe6d2')


def _r(x, y, k=0):
    return random.Random(int((x * 7919 + y * 104729) * 1000) + k)


class _Null:
    """lot factice : consomme les tirages d'une pièce d'origine sans rien ajouter à la scène"""
    def __init__(self):
        import bmesh
        self.bm = bmesh.new(); self.col = self.bm.verts.layers.float_color.new('Col')
    def paint(self, verts, c, var=.07): return verts
    def free(self): self.bm.free()


# ------------------------------------------------------------------ éléments de façade
def side_quad(B, F, u, v0, v1, z0, z1, col, var=.03, out=.02):
    """quad posé sur un pignon (face u = constante), légèrement en saillie"""
    s = 1 if u > 0 else -1
    return quad(B, F, [(u + s * out, v1, z0), (u + s * out, v0, z0), (u + s * out, v0, z1), (u + s * out, v1, z1)] if s > 0 else
                [(u + s * out, v0, z0), (u + s * out, v1, z0), (u + s * out, v1, z1), (u + s * out, v0, z1)], col, var)


def fenetre(B, F, u, v, z, w, h, mur, bois=BOIS_D, grille=True, r=None):
    """fenêtre de façade : retrait sombre, linteau de bois débordant, appui, grille de barreaux"""
    quad(B, F, [(u - w / 2, v + .012, z), (u + w / 2, v + .012, z), (u + w / 2, v + .012, z + h), (u - w / 2, v + .012, z + h)], SOMBRE, .02)
    box(B, F, u - w / 2 - .07, u + w / 2 + .07, v - .01, v + .05, z + h, z + h + .045, bois, .04)                 # linteau
    box(B, F, u - w / 2 - .03, u + w / 2 + .03, v - .01, v + .045, z - .03, z, C.mix(mur, H('#fff6e4'), .35), .02)   # appui
    if grille:
        n = 3 if w < .25 else 4
        for k in range(n):
            uu = u - w / 2 + (k + .5) * w / n; box(B, F, uu - .008, uu + .008, v + .012, v + .03, z, z + h, bois, .03)
        box(B, F, u - w / 2, u + w / 2, v + .012, v + .03, z + h * .5 - .008, z + h * .5 + .008, bois, .03)


def fenetre_cote(B, F, u, v, z, w, h, mur, bois=BOIS_D):
    s = 1 if u > 0 else -1
    side_quad(B, F, u, v - w / 2, v + w / 2, z, z + h, SOMBRE, .02, .012)
    box(B, F, u - .01 * s if s > 0 else u - .05, u + .05 if s > 0 else u + .01, v - w / 2 - .07, v + w / 2 + .07, z + h, z + h + .045, bois, .04)


def porte_bois(B, F, u, v, z, w, h, cadre):
    """porte cintrée encastrée : encadrement clair, vantaux en planches, ferrures, seuil de pierre"""
    box(B, F, u - w / 2 - .06, u + w / 2 + .06, v - .01, v + .035, z, z + h + w / 2 + .05, C.mix(cadre, H('#ffffff'), .15), .03)
    D.arc_porte(B, F, u, v + .02, z, w, h, BOIS_D)
    for k in range(4):
        uu = u - w / 2 + (k + .5) * w / 4; box(B, F, uu - .006, uu + .006, v + .04, v + .05, z + .02, z + h, H('#4e3624'), .03)
    for zz in (z + h * .25, z + h * .75): box(B, F, u - w / 2 + .02, u + w / 2 - .02, v + .045, v + .055, zz - .01, zz + .01, H('#2e2a28'), .02)
    box(B, F, u - w / 2 - .1, u + w / 2 + .1, v - .02, v + .16, -.05, .035, H('#d8c8a6'), .03)


def jarre(B, x, y, z, r, col=ARGILE):
    pts = [C.g2b(x, y, z), C.g2b(x, y, z + r * .9), C.g2b(x, y, z + r * 1.7), C.g2b(x, y, z + r * 2.0)]
    vs = C.bm_tube(B.bm, pts, lambda t: r * (.55 + .5 * math.sin(math.pi * min(1, t * 1.15))) if t < .9 else r * .42, 10); B.paint(vs, col, .06)


def rapiecage(B, F, u, v, z, w, h, mur, rr):
    box(B, F, u - w / 2, u + w / 2, v - .005, v + .012, z, z + h, C.mix(mur, H('#fff2dc') if rr.random() < .5 else H('#a88660'), .22), .05)


# ------------------------------------------------------------------ maisons (consommation de rnd identique à rk_desert)
def maison_terre(B, x, y, z0, ang, w, d, etages, rnd, col=None):
    F = Frame(x, y, z0, ang); col = col or TERRE[rnd.randrange(len(TERRE))]; h = .9 + .75 * (etages - 1); rr = _r(x, y, 1)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.6, h, col, .06)
    box(B, F, -w / 2 - .035, w / 2 + .035, -d / 2 - .035, d / 2 + .035, -.6, .12, C.mix(col, H('#7a5a3a'), .28), .05)        # soubassement
    box(B, F, -w / 2 - .02, w / 2 + .02, -d / 2 - .02, d / 2 + .02, h, h + .14, C.mix(col, H('#fff2d8'), .25), .04)
    for su, sv in ((-1, -1), (-1, 1), (1, -1), (1, 1)):                                                                # merlons d'angle
        box(B, F, su * w / 2 - .09 * su - .045, su * w / 2 - .09 * su + .045, sv * d / 2 - .09 * sv - .045, sv * d / 2 - .09 * sv + .045, h + .14, h + .26, C.mix(col, H('#fff2d8'), .25), .04)
    nb = max(2, int(w / .4))
    for k in range(nb):
        u = -w / 2 + (k + .5) * w / nb
        vs = C.bm_cyl(B.bm, F.p(u, d / 2 - .05, h - .17), F.p(u, d / 2 + .18, h - .17), .034, .03, 7); B.paint(vs, BOIS_D, .06)   # poutres rondes
    du = rnd.uniform(-w / 4, w / 4)
    porte_bois(B, F, du, d / 2, 0, .3, .45, col)
    for k in range(etages):
        for q in (-1, 1):
            if rnd.random() < .7:
                fenetre(B, F, q * w / 3, d / 2, .55 + k * .75, .16, .2, col, BOIS_D, rr.random() < .7)
    for q in (-1, 1):                                                                                                   # fenêtres des pignons et de l'arrière
        if d > .7 and rr.random() < .6: fenetre_cote(B, F, q * w / 2, rr.uniform(-d / 5, d / 5), .5, .14, .18, col)
    if w > .8 and rr.random() < .5:
        quad(B, F, [(.08, -d / 2 - .012, .5), (-.08, -d / 2 - .012, .5), (-.08, -d / 2 - .012, .68), (.08, -d / 2 - .012, .68)], SOMBRE, .02)
    for k in range(rr.randrange(1, 4)): rapiecage(B, F, rr.uniform(-w / 2.6, w / 2.6), d / 2, rr.uniform(.15, h - .4), rr.uniform(.1, .25), rr.uniform(.08, .2), col, rr)
    if rnd.random() < .35:
        box(B, F, -w / 2 + .1, -w / 2 + .1 + w * .4, -d / 2 + .1, -d / 2 + .1 + d * .45, h, h + .55, col, .06)
        box(B, F, -w / 2 + .08, -w / 2 + .12 + w * .4, -d / 2 + .08, -d / 2 + .12 + d * .45, h + .55, h + .62, C.mix(col, H('#fff2d8'), .25), .04)
    if rnd.random() < .25:
        tissu = [H('#c84a3a'), H('#e2b33c'), H('#3d64b8'), H('#f3ede0')][rnd.randrange(4)]
        n = 6
        for k in range(n):                                                                                              # auvent festonné en pente
            u0 = -w * .35 + k * w * .7 / n; u1 = u0 + w * .7 / n
            quad(B, F, [(u0, d / 2, .8), (u1, d / 2, .8), (u1, d / 2 + .38, .66), (u0, d / 2 + .38, .66)], C.mix(tissu, LIN, .35 * (k % 2)), .03)
            quad(B, F, [(u0, d / 2 + .38, .66), (u1, d / 2 + .38, .66), ((u0 + u1) / 2, d / 2 + .38, .6)], tissu, .03)
        for q in (-1, 1): box(B, F, q * w * .35 - .012, q * w * .35 + .012, d / 2 + .36, d / 2 + .39, 0, .67, BOIS_C, .03)
    for k in range(rr.randrange(0, 3)):                                                                                 # jarres sur le toit
        p = F.p(rr.uniform(-w / 3, w / 3), rr.uniform(-d / 3, d / 3), h)
        jarre(B, p.x, -p.y, p.z, rr.uniform(.05, .08))
    if rr.random() < .3:                                                                                                # conduit de four
        box(B, F, w / 2 - .22, w / 2 - .1, -d / 2 + .1, -d / 2 + .22, h, h + .35, C.mix(col, H('#6a5040'), .25), .04)


def maison_blanche(B, x, y, z0, ang, w, d, etages, rnd, avec_dome=False):
    F = Frame(x, y, z0, ang); col = BLANC[rnd.randrange(len(BLANC))]; h = 1.0 + .85 * (etages - 1); tr = PORTES[rnd.randrange(len(PORTES))]; rr = _r(x, y, 2)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.6, h, col, .03)
    box(B, F, -w / 2 - .03, w / 2 + .03, -d / 2 - .03, d / 2 + .03, -.6, .1, C.mix(col, H('#c8b896'), .35), .03)            # soubassement
    box(B, F, -w / 2 - .02, w / 2 + .02, -d / 2 - .02, d / 2 + .02, h - .12, h - .05, tr, .02)
    box(B, F, -w / 2 - .035, w / 2 + .035, -d / 2 - .035, d / 2 + .035, h - .05, h - .004, C.mix(col, H('#ffffff'), .3), .02)     # corniche (sous le toit : jamais de faces confondues, sinon taches noires dans Cycles)
    nb = max(2, int(w / .32))
    for k in range(nb):                                                                                                 # créneaux arrondis
        u = -w / 2 + (k + .5) * w / nb; box(B, F, u - .07, u + .07, d / 2 - .06, d / 2, h, h + .14, col, .02)
        vs = C.bm_cyl(B.bm, F.p(u, d / 2 - .06, h + .14), F.p(u, d / 2, h + .14), .07, .07, 8); B.paint(vs, col, .02)
    for su in (-1, 1):                                                                                                  # créneaux des pignons
        for k in range(max(1, int(d / .32))):
            v = -d / 2 + (k + .5) * d / max(1, int(d / .32)); box(B, F, su * w / 2 - .06 * (su > 0), su * w / 2 + .06 * (su < 0), v - .07, v + .07, h, h + .12, col, .02)
    porte_bois(B, F, 0, d / 2, 0, .32, .5, tr)
    for k in range(etages):
        for q in (-1, 1):
            zz = .55 + k * .85
            box(B, F, q * w / 3.2 - .12, q * w / 3.2 + .12, d / 2 - .01, d / 2 + .03, zz - .04, zz + .38, C.mix(col, H('#ffffff'), .25), .02)   # encadrement
            D.arc_porte(B, F, q * w / 3.2, d / 2 + .015, zz, .16, .22, SOMBRE)
            if k > 0 and rr.random() < .45:                                                                              # moucharabieh
                for j in range(4):
                    uu = q * w / 3.2 - .08 + j * .053; box(B, F, uu - .006, uu + .006, d / 2 + .03, d / 2 + .05, zz, zz + .26, BOIS_D, .03)
            if k > 0 and rr.random() < .3:                                                                               # balcon
                box(B, F, q * w / 3.2 - .17, q * w / 3.2 + .17, d / 2, d / 2 + .16, zz - .06, zz - .02, col, .02)
                for j in range(5):
                    uu = q * w / 3.2 - .15 + j * .075; box(B, F, uu - .008, uu + .008, d / 2 + .13, d / 2 + .15, zz - .02, zz + .13, tr, .02)
                box(B, F, q * w / 3.2 - .17, q * w / 3.2 + .17, d / 2 + .12, d / 2 + .16, zz + .13, zz + .15, tr, .02)
    for q in (-1, 1):
        if rr.random() < .6: fenetre_cote(B, F, q * w / 2, rr.uniform(-d / 5, d / 5), .6, .14, .2, col, tr)
    if rr.random() < .5:                                                                                                # plantes en pot sur la terrasse
        for k in range(rr.randrange(1, 3)):
            p = F.p(rr.uniform(-w / 3, w / 3), rr.uniform(-d / 3, d / 4), h)
            jarre(B, p.x, -p.y, p.z, .05, ARGILE)
            vs = C.bm_ico(B.bm, Vector((p.x, p.y, p.z + .14)), .08, 1); B.paint(vs, H('#5f8f34'), .1)
    if avec_dome: D.dome(B, x, y, z0 + h, min(w, d) * .3, DOMES[rnd.randrange(len(DOMES))], rnd.random() < .5)


def maison_ouest(B, x, y, z0, ang, w, d, rnd):
    ORIG['maison_ouest'](B, x, y, z0, ang, w, d, rnd)
    F = Frame(x, y, z0, ang); rr = _r(x, y, 3)
    for k in range(5):                                                                                                  # planches de la véranda
        box(B, F, -w / 2 + .02, w / 2 - .02, d / 2 + .05 + k * .1, d / 2 + .13 + k * .1, .67, .685, H('#8a6a48') if k % 2 else H('#7a5638'), .03)
    for q in (-1, 1):                                                                                                   # rambarde
        box(B, F, q * (w / 2 - .06) - .015, q * (w / 2 - .06) + .015, d / 2 + .52, d / 2 + .54, 0, .3, H('#7a5638'), .02)
    box(B, F, -w / 2 + .06, w / 2 - .06, d / 2 + .51, d / 2 + .55, .28, .31, H('#7a5638'), .02)
    for k in range(rr.randrange(1, 3)):                                                                                 # tonneaux
        u = rr.uniform(-w / 2 + .15, w / 2 - .15); p = F.p(u, d / 2 + .3, 0)
        vs = C.bm_cyl(B.bm, p, p + Vector((0, 0, .2)), .08, .08, 10); B.paint(vs, H('#7a5638'), .05)


def hutte_ronde(B, x, y, z0, r, rnd, enfouie=.0):
    ORIG['hutte_ronde'](B, x, y, z0, r, rnd, enfouie)
    rr = _r(x, y, 4)
    for k in range(3):                                                                                                  # dunes de sable accumulé contre le mur
        a = rr.uniform(0, 6.28); vs = C.bm_ico(B.bm, C.g2b(x + math.cos(a) * r, y + math.sin(a) * r, z0 - .05), r * .45, 2, (1.4, 1, .35)); B.paint(vs, H('#d8bc84'), .06)
    for k in range(10):                                                                                                 # anneaux d'enduit
        pass


def palmier(B, x, y, z, s, rnd):
    """palmier Ultra : consomme rnd comme rk_desert.palmier + rk_lib.palm (même hauteur, même courbure, mêmes 7 palmes)"""
    green = C.mix(H('#4f8a3a'), H('#6a9a3a'), rnd.random())
    s = .32 * s; h = (4.5 + rnd.random() * 2.5) * s; bend = Vector(((rnd.random() - .5) * 2 * s, (rnd.random() - .5) * 2 * s, 0))
    angs = [k / 7 * 6.283 + rnd.random() * .3 for k in range(7)]
    rr = _r(x, y, 5); p = C.g2b(x, y, z)
    pts = C.catmull([p + Vector((0, 0, -.2)), p + Vector((0, 0, h * .5)) + bend * .3, p + Vector((0, 0, h)) + bend], 8)
    vs = C.bm_tube(B.bm, pts, lambda t: (.32 - .12 * t) * s * (1 + .09 * abs(math.sin(t * 60))), 10)                  # stipe annelé
    B.paint(vs, lambda co: C.mix(H('#8a6a44'), H('#6e5236'), .5 + .5 * math.sin(co.z * 60 / max(.3, h))), .05)
    top = pts[-1]
    for k in range(6):                                                                                                  # gaines et noix de coco
        a = rr.uniform(0, 6.28); c = top + Vector((math.cos(a) * .2 * s, math.sin(a) * .2 * s, -.25 * s))
        vs = C.bm_uvsphere(B.bm, c, .13 * s, 8, 6); B.paint(vs, H('#6b5a2a') if k % 3 else H('#8a7a3a'), .08)
    fr = [(a, 1.0, 0) for a in angs] + [(rr.uniform(0, 6.28), rr.uniform(.6, .8), 1) for _ in range(5)]
    for a, ln, inner in fr:
        d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0))
        lift = .55 if inner else .35; droop = 1.0 if inner else 1.3
        ctrl = [top, top + d * 1.4 * s * ln + Vector((0, 0, lift * s)), top + d * 2.6 * s * ln + Vector((0, 0, .1 * s)), top + d * 3.3 * s * ln + Vector((0, 0, -droop * s * ln))]
        rach = C.catmull(ctrl, 6)
        vs = C.bm_tube(B.bm, rach, lambda t: .035 * s * (1 - .8 * t), 4); B.paint(vs, C.mix(green, H('#8a8a3a'), .4), .05)
        n = len(rach)
        for i in range(2, n - 1):
            t = i / (n - 1); c0 = rach[i]; tan = (rach[min(n - 1, i + 1)] - rach[i - 1]).normalized()
            L_ = (.62 - .45 * t) * s * ln * (.85 + .3 * rr.random())
            for sg in (-1, 1):
                sd = side * sg
                tip = c0 + (sd * .82 + tan * .45) * L_ + Vector((0, 0, -.38 * L_))
                mid = c0 + (sd * .5 + tan * .2) * L_ + Vector((0, 0, -.06 * L_))
                wv = tan * .045 * s
                q = [B.bm.verts.new(c0 - wv * .5), B.bm.verts.new(mid - wv), B.bm.verts.new(tip), B.bm.verts.new(mid + wv)]
                B.bm.faces.new(q); B.paint(q, C.mix(green, H('#c8c070'), .25 * t + .1 * rr.random()), .06)
    return top.z


def buisson(B, x, y, z, s, rnd):
    c0 = C.mix(H('#8a9a5a'), H('#a8a26a'), rnd.random()); rr = _r(x, y, 6)
    for k in range(7):
        a = rr.uniform(0, 6.28); d = rr.uniform(0, .18) * s
        c = C.g2b(x + math.cos(a) * d, y + math.sin(a) * d, z + .12 * s + rr.uniform(0, .12) * s)
        vs = C.bm_ico(B.bm, c, rr.uniform(.13, .22) * s, 2, (1, 1, .75), jit=.25, seed=rr.randrange(999)); B.paint(vs, C.mix(c0, H('#5a7a34'), rr.random() * .5), .12)


def etal(B, x, y, z, ang, rnd):
    ORIG['etal'](B, x, y, z, ang, rnd)
    rr = _r(x, y, 7); F = Frame(x, y, z, ang)
    for k in range(rr.randrange(3, 6)):                                                                                 # marchandises : jarres, paniers, tissus
        u, v = rr.uniform(-.3, .3), rr.uniform(-.2, .25); p = F.p(u, v, 0)
        if k % 2: jarre(B, p.x, -p.y, p.z, rr.uniform(.04, .06), [ARGILE, H('#c8962a'), H('#3d64b8')][k % 3])
        else:
            vs = C.bm_cyl(B.bm, p, p + Vector((0, 0, .07)), .07, .09, 10); B.paint(vs, [H('#e2b33c'), H('#c84a3a'), H('#6a9a3a')][k % 3], .08)


def install(module):
    """remplace les pièces du module rk_desert (module = rk_desert importé par le script de construction)"""
    for n in ('maison_terre', 'maison_blanche', 'maison_ouest', 'hutte_ronde', 'palmier', 'buisson', 'etal'):
        setattr(module, n, globals()[n])
