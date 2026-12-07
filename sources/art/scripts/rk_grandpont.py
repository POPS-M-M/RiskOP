"""RISK OP — kit GRAND PONT (Tequila Wolf, île 46).
[C] pont immense en construction depuis plus de 700 ans, enneigé (TVmaze, résumé de l'épisode « The Crew's Whereabouts! The Bridge
That Connects Islands… » ; ComicBook.com, SBS 111), consultés le 06/12/2026.
[C?] pont de pierre massif sur arches ; [I] piles à avant-becs, parapets crénelés, maisons de chantier sur le tablier, bout inachevé
(blocs, échafaudages, grue), tour d'escalier, carrière.
Aucun personnage, emblème ni inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (pont le long de x).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, pont_arche, grue

H = C.hexc
G = C.g2b
PIERRE = [H('#a8a49a'), H('#948f84'), H('#bcb8ae'), H('#7e7a70')]
NEIGE = H('#f2f5f8')
BOIS = H('#7a5634')


def pont(B, x0, x1, y, demi, deck, zg, pas=6.0, rnd=None):
    """tablier + arches de pierre de x0 à x1 ; piles massives tous les `pas` ; neige sur le tablier et les corniches"""
    n = max(1, int((x1 - x0) / pas)); piles = [x0 + k * (x1 - x0) / n for k in range(n + 1)]
    for a, b in zip(piles, piles[1:]):
        xm = (a + b) / 2; zb = max(-.6, min(zg(xm, y - demi), zg(xm, y + demi), zg(xm, y)))
        pont_arche(B, xm, y, 0, b - a - 1.8, 2 * demi, deck, zb + .3, PIERRE[0], parapet=False)
    for k, xp in enumerate(piles):
        Fp = Frame(xp, y, 0, 0)
        zb = min(zg(xp, y - demi), zg(xp, y + demi), zg(xp, y)) - .8
        box(B, Fp, -demi, demi, -.95, .95, zb, deck - .18, PIERRE[1 + k % 2], .04)
        for s in (-1, 1):                                                   # avant-becs (contreforts)
            u0, u1 = (s * demi - .9, s * demi) if s < 0 else (s * demi, s * demi + .9)
            box(B, Fp, u0, u1, -.6, .6, zb, deck - 2.2, PIERRE[3], .04); box(B, Fp, u0, u1, -.6, .6, deck - 2.2, deck - 2.0, NEIGE, .02)
    Fd = Frame((x0 + x1) / 2, y, 0, 0); L2 = (x1 - x0) / 2                   # u = y, v = x
    box(B, Fd, -demi, demi, -L2, L2, deck - .02, deck + .06, C.mix(NEIGE, PIERRE[2], .3), .03)
    for s in (-1, 1):                                                       # parapets crénelés
        box(B, Fd, s * demi - .14, s * demi + .14, -L2, L2, deck, deck + .45, PIERRE[2], .03)
        m = int(2 * L2 / 1.1)
        for k in range(m):
            v = -L2 + .3 + k * 1.1; box(B, Fd, s * demi - .14, s * demi + .14, v, v + .5, deck + .45, deck + .75, PIERRE[2], .03)
            box(B, Fd, s * demi - .15, s * demi + .15, v, v + .5, deck + .75, deck + .8, NEIGE, .02)
    return piles


def bout_inacheve(B, x1, y, demi, deck, piles_ext, zg, rnd):
    """[C : en construction] bout du tablier en gradins de blocs, piles nues plus loin, échafaudages, grue [I]"""
    for k in range(5):                                                      # blocs en gradins
        for s in range(-2, 3):
            if rnd.random() < .25 * k: continue
            Fb = Frame(x1 + .4 + k * .7, y + s * 1.2, 0, 0)
            box(B, Fb, -.55, .55, -.32, .32, deck - 1.4 - k * .6, deck - k * .6 - .1, PIERRE[k % 3], .05)
    for k, xp in enumerate(piles_ext):
        zb = min(zg(xp, y - demi), zg(xp, y + demi)) - .8; zt = deck - 1.6 - k * 1.8
        Fp = Frame(xp, y, 0, 0); box(B, Fp, -demi, demi, -.95, .95, zb, zt, PIERRE[1 + k % 2], .04)
        box(B, Fp, -demi, demi, -.95, .95, zt, zt + .1, NEIGE, .02)
        for su in (-1.3, 1.3):                                              # échafaudage de bois autour de la pile
            for sv in (-demi - .4, demi + .4):
                vs = C.bm_cyl(B.bm, G(xp + su, y + sv, zb + .5), G(xp + su, y + sv, zt + 1.6), .05, .05, 4); B.paint(vs, BOIS, .04)
        for zz in (zt - 2.0, zt - .5, zt + 1.0):
            for sv in (-demi - .4, demi + .4):
                vs = C.bm_cyl(B.bm, G(xp - 1.3, y + sv, zz), G(xp + 1.3, y + sv, zz), .04, .04, 4); B.paint(vs, BOIS, .04)
            for su in (-1.3, 1.3):
                vs = C.bm_cyl(B.bm, G(xp + su, y - demi - .4, zz), G(xp + su, y + demi + .4, zz), .04, .04, 4); B.paint(vs, BOIS, .04)
    grue(B, x1 - 1.0, y - demi + 1.0, deck, 0, 4.5, 3.2, H('#8a5a36'))


def tour_escalier(B, x, y, z0, deck):
    """[I] tour d'escalier de pierre de l'îlot au tablier, rampe extérieure en colimaçon carré"""
    F = Frame(x, y, z0, 0)
    box(B, F, -1.1, 1.1, -1.1, 1.1, -.6, deck - z0 + .3, PIERRE[1], .04)
    box(B, F, -1.15, 1.15, -1.15, 1.15, deck - z0 + .3, deck - z0 + .4, NEIGE, .02)
    n = int((deck - z0) / .35)
    for k in range(n):
        t = k / n * 4; side = int(t) % 4; f = t - int(t); zz = k * .35
        pos = [(-1.1 + 2.2 * f, -1.45), (1.45, -1.1 + 2.2 * f), (1.1 - 2.2 * f, 1.45), (-1.45, 1.1 - 2.2 * f)][side]
        box(B, F, pos[0] - .35, pos[0] + .35, pos[1] - .35, pos[1] + .35, zz - .15, zz + .05, PIERRE[2] if k % 2 else NEIGE, .03)


def blocs(B, x, y, z, n, rnd):
    """[I] pile de blocs de taille prêts à monter"""
    for k in range(n):
        Fb = Frame(x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), z + (k // 4) * .45, rnd.choice((0, math.pi / 2)))
        box(B, Fb, -.5, .5, -.3, .3, 0, .45, PIERRE[k % 4], .05); box(B, Fb, -.5, .5, -.3, .3, .45, .48, NEIGE, .02)


def baraque(B, x, y, z0, ang, w, d, rnd):
    """[I] baraquement de chantier : long bâtiment de planches, toit bas enneigé, poêle"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.5, .8, H('#6a5442'), .05)
    from rk_port import prism_x
    vs = prism_x(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .12, d / 2 + .12, .8, d * .35, NEIGE)
    for k in range(int(w / .7)):
        u = -w / 2 + .4 + k * .7; box(B, F, u - .1, u + .1, d / 2, d / 2 + .02, .35, .6, H('#e8c070') if k % 2 else H('#3a3430'), .02)
    vs = C.bm_cyl(B.bm, F.p(w / 2 - .3, 0, .8), F.p(w / 2 - .3, 0, 1.6), .08, .08, 6); B.paint(vs, H('#3a3a3a'), .02)
