"""RISK OP — kit JUNGLE GÉANTE ET PONT DE FER (Green Bit, île 50).
[C] immense jungle aux plantes gigantesques, bateau échoué dans la végétation (Scifi-Universe, résumé de l'épisode « L'île des fées,
Green Bit ! ») ; maisons ovales des nains, royaume sous l'île (One Piece Wiki, « Tontatta Kingdom »), consultés le 06/12/2026.
[C?] long pont de fer vers Dressrosa. [I] toutes les formes : pont à poutres en treillis sur piles, arbres géants à contreforts,
feuilles géantes, fougères, petites portes ovales au pied des arbres, épave générique.
Aucun personnage, animal, emblème ni inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port.
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, coque

H = C.hexc
G = C.g2b
FER = [H('#5a6470'), H('#4a525c'), H('#6a7480')]
ROUILLE = H('#8a5a40')


def pont_fer(B, a, b, z, zg, larg=2.6):
    """[C?] long pont de fer ; [I] tablier, deux poutres latérales en treillis (montants et diagonales), piles de pierre et fer"""
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    F = Frame(a[0], a[1], 0, ang)                                            # v = le long du pont
    box(B, F, -larg / 2, larg / 2, 0, L_, z - .25, z, FER[1], .03)
    box(B, F, -larg / 2 + .2, larg / 2 - .2, 0, L_, z, z + .04, H('#7a6a58'), .04)   # platelage
    pas = 1.6; n = int(L_ / pas); ht = 1.5
    for s in (-1, 1):
        u = s * larg / 2
        box(B, F, u - .07, u + .07, 0, L_, z + ht - .08, z + ht + .04, FER[0], .02)
        box(B, F, u - .07, u + .07, 0, L_, z - .05, z + .1, FER[0], .02)
        for k in range(n + 1):
            v = k * L_ / n; box(B, F, u - .06, u + .06, v - .05, v + .05, z, z + ht, FER[2], .02)
            if k < n:
                v2 = (k + 1) * L_ / n; p0, p1 = (F.p(u, v, z), F.p(u, v2, z + ht)) if k % 2 == 0 else (F.p(u, v, z + ht), F.p(u, v2, z))
                vs = C.bm_cyl(B.bm, p0, p1, .045, .045, 4); B.paint(vs, FER[0], .02)
    for k in range(0, n + 1, 2):                                             # entretoises hautes
        v = k * L_ / n; box(B, F, -larg / 2, larg / 2, v - .04, v + .04, z + ht - .06, z + ht, FER[0], .02)
    for k in range(1, int(L_ / 6) + 1):                                      # piles
        v = k * 6.0
        if v > L_ - 1: break
        p = (a[0] + math.cos(ang) * v, a[1] + math.sin(ang) * v); zb = min(-1.2, zg(*p) - .5)
        Fp = Frame(p[0], p[1], 0, ang); box(B, Fp, -larg / 2 - .2, larg / 2 + .2, -.45, .45, zb, z - .8, H('#8a867c'), .04)
        for s in (-1, 1):
            vs = C.bm_cyl(B.bm, Fp.p(s * larg * .35, 0, z - .8), Fp.p(s * larg * .35, 0, z - .25), .14, .14, 6); B.paint(vs, ROUILLE, .03)
    Fc = Frame(a[0], a[1], 0, ang); box(B, Fc, -larg / 2 - .3, larg / 2 + .3, -1.5, .3, zg(*a) - .5, z, H('#8a867c'), .04)   # culée


def geant(B, x, y, z, s, rnd):
    """[C : plantes gigantesques] [I] arbre géant : fût élancé, contreforts, couronne étagée de grandes masses"""
    h = 5.2 * s
    vs = C.bm_tube(B.bm, [G(x, y, z - .3), G(x + .2 * s, y, z + h * .5), G(x, y + .2 * s, z + h)], lambda t: (.38 - .2 * t) * s, 7); B.paint(vs, H('#6a5442'), .05)
    for k in range(4):
        a = k * 1.57 + rnd.random() * .5
        vs = C.bm_tube(B.bm, [G(x + math.cos(a) * .2 * s, y + math.sin(a) * .2 * s, z + 1.2 * s), G(x + math.cos(a) * .9 * s, y + math.sin(a) * .9 * s, z - .2)], lambda t: (.22 - .1 * t) * s, 4)
        B.paint(vs, H('#5e4a3a'), .05)
    for k, (dz, rr) in enumerate(((0, 1.9), (.7, 1.4), (1.3, .9))):
        vs = C.bm_ico(B.bm, G(x + rnd.uniform(-.3, .3) * s, y + rnd.uniform(-.3, .3) * s, z + h + dz * s), rr * s, 1, (1, 1, .45), .25, rnd.random() * 9)
        B.paint(vs, C.mix(H('#1f6a2a'), H('#3a8a34'), .3 * k + .2 * rnd.random()), .08)


def feuille(B, x, y, z, s, rnd):
    """[C : plantes gigantesques] [I] plante à feuilles géantes (pétioles arqués, limbes larges)"""
    for k in range(4):
        a = k * 1.57 + rnd.random() * .6; ca, sa = math.cos(a), math.sin(a); L = 1.8 * s
        top = G(x + ca * L * .6, y + sa * L * .6, z + 1.6 * s)
        vs = C.bm_tube(B.bm, [G(x, y, z), G(x + ca * L * .2, y + sa * L * .2, z + 1.2 * s), top], lambda t: .06 * s, 4); B.paint(vs, H('#4a8a2a'), .05)
        vs = C.bm_ico(B.bm, (top[0] + ca * .6 * s, top[1] + sa * .6 * s, top[2] - .2 * s), .75 * s, 1, (1, 1, .12)); B.paint(vs, C.mix(H('#3a9a3a'), H('#5aaa40'), rnd.random()), .06)


def fougere(B, x, y, z, s, rnd):
    for k in range(6):
        a = k * 1.05 + rnd.random() * .3; ca, sa = math.cos(a), math.sin(a)
        vs = C.bm_tube(B.bm, [G(x, y, z), G(x + ca * .5 * s, y + sa * .5 * s, z + .7 * s), G(x + ca * 1.0 * s, y + sa * 1.0 * s, z + .4 * s)], lambda t: .1 * s * (1 - t * .7), 4)
        B.paint(vs, H('#3e8a34'), .06)


def entree(B, x, y, z, ang, rnd):
    """[C : maisons ovales des nains ; royaume sous l'île] [I] petite porte ovale dans une butte moussue, minuscule"""
    vs = C.bm_ico(B.bm, G(x, y, z - .1), .6, 1, (1, 1, .55), .15, rnd.random() * 9); B.paint(vs, H('#4a8a3a'), .06)
    F = Frame(x, y, z, ang)
    vs = C.bm_ico(B.bm, F.p(0, .5, .2), .17, 1, (1, .3, 1.3)); B.paint(vs, [H('#c84a3a'), H('#e8b040'), H('#3a6ab0')][rnd.randrange(3)], .04)
    vs = C.bm_ico(B.bm, F.p(.28, .48, .25), .05, 0); B.paint(vs, H('#ffe08a'), .02)


def appentis(B, x, y, z0, ang, w, d, rnd):
    F = Frame(x, y, z0, ang)
    for su in (-1, 1): box(B, F, su * w / 2 - .05, su * w / 2 + .05, d / 2 - .1, d / 2, -.3, .9, H('#6a4a30'), .03)
    quad(B, F, [(-w / 2 - .1, -d / 2, .4), (w / 2 + .1, -d / 2, .4), (w / 2 + .1, d / 2 + .1, .95), (-w / 2 - .1, d / 2 + .1, .95)], H('#7a6a4a'), .06)


def epave(B, x, y, z, ang):
    """[C] bateau échoué dans la végétation ; [I] coque générique inclinée, à moitié bordée (membrures), mât brisé"""
    coque(B, x, y, z + .6, ang, 6.0, 2.0, 1.4, .62, H('#7a5a3e'), True)
    F = Frame(x, y, z + .6, ang); vs = C.bm_cyl(B.bm, F.p(0, -.5, .3), F.p(.8, .2, 3.0), .1, .07, 6); B.paint(vs, H('#6a4a30'), .03)
