"""RISK OP — kit CACTUS (Whisky Peak, île 49).
[C] montagnes énormes en forme de cactus couvertes de tombes qui leur donnent l'air d'épines ; ville pueblo (Sportskeeda Wiki,
« Cactus Island in One Piece » et « Whisky Peak in One Piece », consultés le 06/12/2026).
[C?] grande taverne, lanternes de la fête d'accueil. [I] toutes les formes et couleurs : colonnes côtelées à sommet arrondi et bras,
corniches où sont alignées des stèles simples (aucune croix), taverne à étages, guirlandes de lanternes, quais, petits cactus.
Aucun personnage, emblème, inscription ni symbole religieux.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port.
"""
import math
import rk_common as C
from rk_port import Frame, box, quad

H = C.hexc
G = C.g2b
ROCHE = [H('#a8a47a'), H('#bab68a'), H('#949068'), H('#c4be94')]
STELE = [H('#e8e4d8'), H('#d4d0c4'), H('#bcb8ac')]


def stele(B, x, y, z, ang, s=1.0, col=None):
    F = Frame(x, y, z, ang); col = col or STELE[0]
    box(B, F, -.13 * s, .13 * s, -.05 * s, .05 * s, -.1, .38 * s, col, .04)
    vs = C.bm_cyl(B.bm, F.p(-.13 * s, 0, .38 * s), F.p(.13 * s, 0, .38 * s), .05 * s, .05 * s, 5); B.paint(vs, col, .04)


def _colonne(B, base, top, r, n=12, rnd=None, col0=0):
    """colonne côtelée : n côtes alternées (deux teintes) de base à top (points Blender)"""
    vs = C.bm_cyl(B.bm, base, top, r, r * .96, n * 2)
    for v in vs:
        a = math.atan2(v.co.y - base[1], v.co.x - base[0]); k = int(((a + math.pi) / (2 * math.pi)) * n * 2) % 2
    B.paint(vs, ROCHE[col0], .05)
    for k in range(n):                                                      # côtes en relief
        a = k / n * 2 * math.pi; ca, sa = math.cos(a), math.sin(a)
        vs = C.bm_cyl(B.bm, (base[0] + ca * r, base[1] + sa * r, base[2]), (top[0] + ca * r * .96, top[1] + sa * r * .96, top[2]), r * .16, r * .14, 4); B.paint(vs, ROCHE[(col0 + 1 + k % 2) % 4], .05)


def montagne(B, Bt, x, y, z0, r, h, rnd):
    """[C] montagne en forme de cactus ; [I] tronc côtelé, sommet arrondi, un ou deux bras, corniches à stèles (épines)"""
    _colonne(B, G(x, y, z0 - 1.0), G(x, y, z0 + h), r, 12, rnd, 0)
    vs = C.bm_ico(B.bm, G(x, y, z0 + h), r * .96, 2, (1, 1, .55)); B.paint(vs, ROCHE[1], .05)
    for v in vs: v.co.z = max(v.co.z, z0 + h)
    bras = []
    for k in range(1 + (rnd.random() < .7)):
        a = rnd.uniform(0, 6.28) if k == 0 else bras[0][0] + math.pi + rnd.uniform(-.5, .5)
        za = z0 + h * rnd.uniform(.35, .55); L = r * 1.8; ra = r * .55; ca, sa = math.cos(a), math.sin(a)
        coude = (x + ca * (r + L * .7), y + sa * (r + L * .7))
        vs = C.bm_tube(B.bm, [G(x + ca * r * .5, y + sa * r * .5, za), G(x + ca * (r + L * .4), y + sa * (r + L * .4), za + .2), G(coude[0], coude[1], za + ra)], lambda t: ra, 12); B.paint(vs, ROCHE[2], .05)
        hb = h * rnd.uniform(.25, .4)
        _colonne(B, G(coude[0], coude[1], za + ra * .6), G(coude[0], coude[1], za + ra + hb), ra, 8, rnd, 2)
        vs = C.bm_ico(B.bm, G(coude[0], coude[1], za + ra + hb), ra * .96, 1, (1, 1, .6)); B.paint(vs, ROCHE[1], .05)
        bras.append((a, coude, ra, za + ra + hb))
    # corniches et stèles en épines [C : tombes posées sur les montagnes]
    for j, zz in enumerate([z0 + h * f for f in (.2, .45, .7, .92)]):
        vs = C.bm_cyl(B.bm, G(x, y, zz - .12), G(x, y, zz), r + .55, r + .55, 24); B.paint(vs, ROCHE[3], .05)
        n = int(2 * math.pi * (r + .3) / .55)
        for k in range(n):
            if rnd.random() < .2: continue
            a = k / n * 2 * math.pi + j * .2; stele(Bt, x + math.cos(a) * (r + .3), y + math.sin(a) * (r + .3), zz, a, .9, STELE[rnd.randrange(3)])
    for k in range(10):                                                     # tombes du sommet [C]
        a = rnd.uniform(0, 6.28); d = r * rnd.uniform(0, .6)
        stele(Bt, x + math.cos(a) * d, y + math.sin(a) * d, z0 + h + r * .55 * (1 - (d / r) ** 2) ** .5 - .1, rnd.uniform(0, 6.28), 1.0, STELE[rnd.randrange(3)])
    for a, (cx, cy), ra, zt in bras:
        for k in range(5):
            b = rnd.uniform(0, 6.28); d = ra * rnd.uniform(0, .5)
            stele(Bt, cx + math.cos(b) * d, cy + math.sin(b) * d, zt + ra * .5 - .1, b, .8)
    # sentier d'escalade en spirale [C : on peut les escalader] [I]
    for k in range(int(h / .45)):
        a = k * .32; zz = z0 + k * .45
        F = Frame(x + math.cos(a) * (r + .25), y + math.sin(a) * (r + .25), zz, a + math.pi / 2)
        box(B, F, -.3, .3, -.25, .25, -.08, .02, ROCHE[3], .04)


def taverne(B, x, y, z0, ang, rnd):
    """[C?] grande taverne ; [I] bâtiment pueblo à trois gradins, terrasses, poutres, porte double, guirlandes de lanternes"""
    F = Frame(x, y, z0, ang); TER = [H('#d9b27a'), H('#cfa46a'), H('#e2bf88')]
    for k, (w, d, h) in enumerate(((5.6, 4.2, 1.5), (4.2, 3.0, 1.3), (2.6, 2.0, 1.2))):
        z = sum((1.5, 1.3, 1.2)[:k]); vo = -k * .5
        box(B, F, -w / 2, w / 2, vo - d / 2, vo + d / 2, z - (.6 if k == 0 else 0), z + h, TER[k], .05)
        box(B, F, -w / 2 - .03, w / 2 + .03, vo - d / 2 - .03, vo + d / 2 + .03, z + h, z + h + .14, C.mix(TER[k], H('#fff2d8'), .3), .03)
        for q in range(int(w / .45)):
            u = -w / 2 + (q + .5) * w / int(w / .45); box(B, F, u - .04, u + .04, vo + d / 2, vo + d / 2 + .2, z + h - .25, z + h - .17, H('#7a5638'), .02)
            if q % 2 == 0: quad(B, F, [(u - .1, vo + d / 2 + .02, z + .5), (u + .1, vo + d / 2 + .02, z + .5), (u + .1, vo + d / 2 + .02, z + .85), (u - .1, vo + d / 2 + .02, z + .85)], H('#f0c060'), .03)
    quad(B, F, [(-.5, 2.12, 0), (.5, 2.12, 0), (.5, 2.12, 1.1), (-.5, 2.12, 1.1)], H('#5a3a24'), .02)
    box(B, F, -1.6, 1.6, 2.1, 3.1, 1.15, 1.2, H('#a8443a'), .03)                                   # auvent
    for q in (-1.5, 1.5): box(B, F, q - .05, q + .05, 3.0, 3.1, 0, 1.15, H('#7a5638'), .02)
    lanternes(B, [F.p(-2.8, 2.1, 1.5), F.p(0, 4.5, 1.2), F.p(2.8, 2.1, 1.5)], rnd)


def lanternes(B, pts, rnd, n=7):
    """[C?] guirlande de lanternes de la fête ; pts : points Blender (fil tendu)"""
    for a, b in zip(pts, pts[1:]):
        vs = C.bm_tube(B.bm, [(a[0] + (b[0] - a[0]) * t / 6, a[1] + (b[1] - a[1]) * t / 6, a[2] + (b[2] - a[2]) * t / 6 - .25 * math.sin(t / 6 * math.pi)) for t in range(7)], lambda t: .015, 3); B.paint(vs, H('#3a3030'))
        for k in range(1, n):
            t = k / n; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - .25 * math.sin(t * math.pi) - .1)
            vs = C.bm_ico(B.bm, p, .09, 1, (1, 1, 1.3)); B.paint(vs, [H('#f04a3a'), H('#f4c030'), H('#f8f0e0')][k % 3], .03)


def quai(B, a, b, z=.45):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    F = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z, ang - math.pi / 2)
    box(B, F, -L_ / 2, L_ / 2, -.5, .5, -.9, 0, H('#b89a6a'), .05)


def cactus(B, x, y, z, s, rnd):
    """[I] petit cactus du désert (cierge à bras)"""
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + 1.6 * s), .16 * s, .15 * s, 8); B.paint(vs, H('#4a8a4a'), .05)
    vs = C.bm_ico(B.bm, G(x, y, z + 1.6 * s), .15 * s, 1); B.paint(vs, H('#4a8a4a'), .05)
    for k in range(rnd.randrange(1, 3)):
        a = rnd.uniform(0, 6.28); za = z + rnd.uniform(.6, 1.0) * s; ca, sa = math.cos(a), math.sin(a)
        vs = C.bm_tube(B.bm, [G(x, y, za), G(x + ca * .4 * s, y + sa * .4 * s, za + .05 * s), G(x + ca * .45 * s, y + sa * .45 * s, za + .55 * s)], lambda t: .1 * s, 6); B.paint(vs, H('#5a9a4a'), .05)
