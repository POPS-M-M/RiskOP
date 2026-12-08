"""RISK OP — kit PLANTES GÉANTES (Archipel des Boin, île 48).
[C] îles en forme de fleur, plantes énormes et étranges, plantes mangeuses d'hommes, pruniers et tiges de maïs, rivière de ramen
(Sportskeeda Wiki, « Boin Archipelago in One Piece », consulté le 06/12/2026).
[I] toutes les formes : fleurs géantes à pétales, plantes en bulbe à mâchoires, plantes en spirale, maïs géant, pruniers,
fleur monumentale du cœur, cabane, abris et plateformes de guet.
Aucun personnage, animal, insecte, emblème ni inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port.
"""
import math
import rk_common as C
from rk_port import Frame, box, prism_x, window, quad

H = C.hexc
G = C.g2b
PETALES = [H('#f05a8a'), H('#f4a020'), H('#a05ad8'), H('#f4e040'), H('#e83a3a'), H('#f8f4f0')]
TIGE = H('#3a8a3a')


def corolle(B, x, y, z, r, n, col, coeur, rnd, incl=.35):
    for k in range(n):
        a = k / n * 2 * math.pi + rnd.random() * .2; ca, sa = math.cos(a), math.sin(a)
        p = [G(x, y, z), G(x + ca * r * .5 - sa * r * .28, y + sa * r * .5 + ca * r * .28, z + r * incl * .5), G(x + ca * r, y + sa * r, z + r * incl),
             G(x + ca * r * .5 + sa * r * .28, y + sa * r * .5 - ca * r * .28, z + r * incl * .5)]
        vs = [B.bm.verts.new(q) for q in p]; B.bm.faces.new(vs); B.paint(vs, C.mix(col, H('#ffffff'), .15 * (k % 2)), .05)
    vs = C.bm_ico(B.bm, G(x, y, z + r * .08), r * .22, 1, (1, 1, .6)); B.paint(vs, coeur, .06)


def fleur(B, x, y, z, s, rnd):
    """[I] fleur géante : tige courbe, grandes feuilles, corolle de 6 pétales"""
    h = 2.2 * s; dx, dy = rnd.uniform(-.3, .3) * s, rnd.uniform(-.3, .3) * s
    vs = C.bm_tube(B.bm, [G(x, y, z - .2), G(x + dx * .4, y + dy * .4, z + h * .5), G(x + dx, y + dy, z + h)], lambda t: .12 * s * (1 - .3 * t), 5); B.paint(vs, TIGE, .05)
    for k in range(2):
        a = rnd.uniform(0, 6.28); vs = C.bm_ico(B.bm, G(x + math.cos(a) * .45 * s, y + math.sin(a) * .45 * s, z + .5 * s), .45 * s, 1, (1.4, .7, .18)); B.paint(vs, H('#4a9a3a'), .06)
    corolle(B, x + dx, y + dy, z + h, .95 * s, 6, PETALES[rnd.randrange(len(PETALES))], H('#f4d040'), rnd)


def bulbe(B, x, y, z, s, rnd):
    """[C : plantes mangeuses d'hommes] [I] plante en bulbe ventrue à mâchoires dentées ouvertes"""
    col = C.mix(H('#5aa83a'), H('#8ab83a'), rnd.random())
    vs = C.bm_ico(B.bm, G(x, y, z + .9 * s), .95 * s, 2, (1, 1, 1.05), .08, rnd.random() * 9); B.paint(vs, col, .06)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        vs = C.bm_cyl(B.bm, G(x + math.cos(a) * .55 * s, y + math.sin(a) * .55 * s, z + 1.75 * s), G(x + math.cos(a) * .62 * s, y + math.sin(a) * .62 * s, z + 2.15 * s), .09 * s, .01, 4); B.paint(vs, H('#f4f0d8'), .03)
    vs = C.bm_cyl(B.bm, G(x, y, z + 1.72 * s), G(x, y, z + 1.76 * s), .58 * s, .58 * s, 12); B.paint(vs, H('#8a2a3a'), .04)
    for k in range(3):
        a = rnd.uniform(0, 6.28); vs = C.bm_ico(B.bm, G(x + math.cos(a) * .9 * s, y + math.sin(a) * .9 * s, z + .2 * s), .5 * s, 1, (1.5, .6, .15)); B.paint(vs, H('#3e8a30'), .06)


def mais(B, x, y, z, s, rnd):
    """[C : tiges de maïs] [I] maïs géant : tige, feuilles en ruban, épis jaunes"""
    h = 3.4 * s
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + h), .12 * s, .07 * s, 6); B.paint(vs, H('#6aa83a'), .05)
    for k in range(4):
        a = k * 1.9 + rnd.random(); zz = z + h * (.3 + .15 * k)
        vs = C.bm_tube(B.bm, [G(x, y, zz), G(x + math.cos(a) * .6 * s, y + math.sin(a) * .6 * s, zz + .35 * s), G(x + math.cos(a) * 1.0 * s, y + math.sin(a) * 1.0 * s, zz - .1 * s)], lambda t: .07 * s, 4); B.paint(vs, H('#7ab83e'), .05)
    for k in range(2):
        a = k * 3.1 + .5; zz = z + h * (.5 + .12 * k)
        vs = C.bm_ico(B.bm, G(x + math.cos(a) * .2 * s, y + math.sin(a) * .2 * s, zz), .18 * s, 1, (1, 1, 2.4)); B.paint(vs, H('#f4c830'), .06)
    vs = C.bm_cyl(B.bm, G(x, y, z + h), G(x, y, z + h + .5 * s), .05 * s, .01, 4); B.paint(vs, H('#d8b060'), .04)


def prunier(B, x, y, z, s, rnd):
    """[C : pruniers] [I] arbre trapu à couronne ronde, prunes violettes"""
    vs = C.bm_tube(B.bm, [G(x, y, z - .2), G(x + .1 * s, y, z + .8 * s), G(x, y + .1 * s, z + 1.4 * s)], lambda t: .14 * s * (1 - .4 * t), 6); B.paint(vs, H('#6a4a3a'), .05)
    vs = C.bm_ico(B.bm, G(x, y, z + 1.9 * s), 1.05 * s, 1, (1, 1, .8), .2, rnd.random() * 9); B.paint(vs, C.mix(H('#3a7a3a'), H('#4a8a40'), rnd.random()), .08)
    for k in range(6):
        a = rnd.uniform(0, 6.28); vs = C.bm_ico(B.bm, G(x + math.cos(a) * .95 * s, y + math.sin(a) * .95 * s, z + rnd.uniform(1.5, 2.3) * s), .12 * s, 0); B.paint(vs, H('#6a2a7a'), .05)


def pop(B, x, y, z, s, rnd):
    """[C : plantes étranges, « Pop Greens »] [I] plante en crosse spiralée et boules colorées"""
    pts = []
    for k in range(18):
        t = k / 17; a = t * 4.5; rr = (1 - t) * .7 * s + .1 * s
        pts.append(G(x + math.cos(a) * rr * t, y + math.sin(a) * rr * t, z + 2.6 * s * t))
    vs = C.bm_tube(B.bm, pts, lambda t: .14 * s * (1 - .6 * t), 6); B.paint(vs, H('#2e9a6a'), .06)
    for k in range(4):
        a = rnd.uniform(0, 6.28); vs = C.bm_ico(B.bm, G(x + math.cos(a) * .6 * s, y + math.sin(a) * .6 * s, z + rnd.uniform(.3, 1.2) * s), .22 * s, 1)
        B.paint(vs, [H('#f04a8a'), H('#40c8e8'), H('#f4d040'), H('#a05ad8')][k], .05)


def jungle(B, x, y, z, s, rnd):
    """[I] grand arbre de jungle à feuilles larges"""
    vs = C.bm_tube(B.bm, [G(x, y, z - .2), G(x + .2 * s, y, z + 1.6 * s), G(x, y + .2 * s, z + 2.8 * s)], lambda t: .2 * s * (1 - .4 * t), 6); B.paint(vs, H('#5a4030'), .05)
    for k in range(5):
        a = k * 1.256 + rnd.random() * .3
        vs = C.bm_ico(B.bm, G(x + math.cos(a) * .9 * s, y + math.sin(a) * .9 * s, z + 2.8 * s), .9 * s, 1, (1.4, 1.4, .3)); B.paint(vs, C.mix(H('#2a7a2a'), H('#4a9a3a'), rnd.random()), .08)


def fleur_monument(B, x, y, z, rnd):
    """[I] fleur géante du cœur de l'île centrale : très haute tige, feuilles-plateformes, corolle double rose et blanche"""
    h = 9.0
    vs = C.bm_tube(B.bm, [G(x, y, z - .3), G(x + .5, y, z + h * .4), G(x - .3, y + .2, z + h * .75), G(x, y, z + h)], lambda t: .65 - .3 * t, 10); B.paint(vs, TIGE, .05)
    for k in range(5):
        a = k * 1.3 + .4; zz = z + 1.2 + k * 1.4
        vs = C.bm_ico(B.bm, G(x + math.cos(a) * 1.7, y + math.sin(a) * 1.7, zz), 1.7, 1, (1.5, 1.0, .15)); B.paint(vs, C.mix(H('#3e9a3a'), H('#5aaa40'), k * .2), .05)
    corolle(B, x, y, z + h, 4.6, 8, H('#f05a8a'), H('#f4d040'), rnd, .45)
    corolle(B, x, y, z + h + .2, 2.8, 6, H('#f8eef4'), H('#f4c030'), rnd, .6)
    for k in range(6):
        a = k / 6 * 2 * math.pi; vs = C.bm_ico(B.bm, G(x + math.cos(a) * 2.6, y + math.sin(a) * 2.6, z + .5), 1.3, 1, (1.6, .8, .2)); B.paint(vs, H('#3a8a30'), .05)


def cabane(B, x, y, z0, ang, w, d, rnd):
    """[C : l'unique habitant] [I] cabane de rondins couverte de grandes feuilles, réserve de bois"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 1.1, H('#8a6040'), .05)
    for k in range(int(1.1 / .18)): box(B, F, -w / 2 - .02, w / 2 + .02, d / 2, d / 2 + .02, k * .18, k * .18 + .04, H('#6a4830'), .02)
    prism_x(B, F, -w / 2 - .25, w / 2 + .25, -d / 2 - .25, d / 2 + .25, 1.1, d * .5, H('#4a9a3a'))
    window(B, F, -w / 4, d / 2, .5, .3, .3); box(B, F, w / 6 - .18, w / 6 + .18, d / 2, d / 2 + .03, -.1, .8, H('#4a3020'), .02)
    for k in range(3): box(B, F, w / 2 + .2, w / 2 + .5, -.5 + k * .3, -.3 + k * .3, -.1, .5, H('#7a5430'), .04)


def abri(B, x, y, z0, ang, w, d, rnd):
    """[I] abri abandonné : poteaux, toit de feuilles affaissé"""
    F = Frame(x, y, z0, ang)
    for su in (-1, 1):
        for sv in (-1, 1): box(B, F, su * w / 2 - .05, su * w / 2 + .05, sv * d / 2 - .05, sv * d / 2 + .05, -.3, .9 - .25 * (su > 0), H('#6a4a30'), .03)
    quad(B, F, [(-w / 2 - .15, -d / 2 - .15, .95), (w / 2 + .15, -d / 2 - .15, .65), (w / 2 + .15, d / 2 + .15, .65), (-w / 2 - .15, d / 2 + .15, .95)], H('#8aa040'), .08)


def guet(B, x, y, z0, ang, w, d, rnd):
    """[I] plateforme de guet sur pilotis, échelle"""
    F = Frame(x, y, z0, ang)
    for su in (-1, 1):
        for sv in (-1, 1): box(B, F, su * .45 - .05, su * .45 + .05, sv * .45 - .05, sv * .45 + .05, -.3, 2.4, H('#6a4a30'), .03)
    box(B, F, -.6, .6, -.6, .6, 2.4, 2.55, H('#8a6040'), .04)
    for sv in (-.6, .6): box(B, F, -.6, .6, sv - .03, sv + .03, 2.55, 2.9, H('#7a5430'), .03)
    quad(B, F, [(-.75, -.75, 3.4), (.75, -.75, 3.4), (.75, .75, 3.1), (-.75, .75, 3.1)], H('#7aa040'), .06)
    for k in range(6): box(B, F, -.2, .2, .62, .66, k * .4, k * .4 + .05, H('#6a4a30'), .02)
