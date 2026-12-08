"""RISK OP — kit LONG RING LONG LAND (île 51).
[C] dix îles en anneau, grandes plaines (One Piece Wiki, « Long Ring Long Land », consulté le 06/12/2026).
[C?] maison perchée en haut d'un très long poteau ; campement pirate et terrain de jeux ; arbres très hauts et minces.
[I] formes : poteau à échelons, cabane perchée, yourtes, piste ovale à barrière, peupliers élancés, touffes d'herbes hautes.
Aucun personnage, animal, emblème, pavillon ni inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port.
"""
import math
import rk_common as C
from rk_port import Frame, box, prism_x, quad

H = C.hexc
G = C.g2b


def maison_poteau(B, x, y, z, rnd, h=13.0):
    """[C?] maison au sommet d'un très long poteau ; [I] deux perches liées, échelons, cabane de bois à toit de chaume, panier-poulie"""
    for s in (-.18, .18):
        vs = C.bm_cyl(B.bm, G(x + s, y, z - .5), G(x + s * .6, y, z + h), .12, .08, 6); B.paint(vs, H('#9a7a4a'), .04)
    for k in range(int(h / .5)):
        zz = z + .4 + k * .5; vs = C.bm_cyl(B.bm, G(x - .2, y, zz), G(x + .2, y, zz), .03, .03, 4); B.paint(vs, H('#7a5a34'), .03)
    for k in range(4):                                                    # liens de corde
        zz = z + 2 + k * 3; vs = C.bm_cyl(B.bm, G(x - .2, y, zz), G(x + .2, y, zz + .15), .06, .06, 5); B.paint(vs, H('#c8b080'), .03)
    F = Frame(x, y, z + h, 0)
    box(B, F, -1.0, 1.0, -1.0, 1.0, -.1, .05, H('#8a6a44'), .04)
    box(B, F, -.75, .75, -.65, .65, .05, 1.1, H('#a8845a'), .05)
    prism_x(B, F, -.95, .95, -.85, .85, 1.1, .75, H('#c8b070'))
    quad(B, F, [(-.2, .66, .05), (.2, .66, .05), (.2, .66, .8), (-.2, .66, .8)], H('#4a3424'), .02)
    for s in (-1, 1): box(B, F, s * 1.0 - .04, s * 1.0 + .04, -1.0, 1.0, .05, .4, H('#7a5a34'), .03)
    vs = C.bm_cyl(B.bm, F.p(1.3, 0, -.4), F.p(1.3, 0, -.05), .25, .3, 8); B.paint(vs, H('#b89a60'), .04)   # panier
    vs = C.bm_cyl(B.bm, F.p(1.3, 0, -.05), F.p(1.3, 0, -h + .3), .01, .01, 3); B.paint(vs, H('#c8b080'))
    return z + h + 2


def yourte(B, x, y, z, ang, w, d, rnd):
    """[I] yourte de nomades : paroi de feutre, toit conique, porte"""
    r = w / 2
    vs = C.bm_cyl(B.bm, G(x, y, z - .3), G(x, y, z + .7), r, r, 12); B.paint(vs, C.mix(H('#e8dcc4'), H('#d4c4a4'), rnd.random()), .04)
    vs = C.bm_cyl(B.bm, G(x, y, z + .7), G(x, y, z + 1.25), r * 1.05, .12, 12); B.paint(vs, H('#b89a6a'), .04)
    F = Frame(x, y, z, ang); quad(B, F, [(-.15, r + .01, 0), (.15, r + .01, 0), (.15, r + .01, .55), (-.15, r + .01, .55)], H('#c84a3a'), .02)


def abri(B, x, y, z0, ang, w, d, rnd):
    """[I] abri de pâtre : quatre poteaux, toit de chaume"""
    F = Frame(x, y, z0, ang)
    for su in (-1, 1):
        for sv in (-1, 1): box(B, F, su * w / 2 - .05, su * w / 2 + .05, sv * d / 2 - .05, sv * d / 2 + .05, -.3, .8, H('#7a5a34'), .03)
    prism_x(B, F, -w / 2 - .12, w / 2 + .12, -d / 2 - .12, d / 2 + .12, .8, .4, H('#c8b070'))


def piste(B, cx, cy, z_of, rx=3.0, ry=2.0):
    """[C?] terrain de jeux de l'équipage pirate ; [I] piste ovale damée et barrière de piquets"""
    n = 40
    for k in range(n):
        a0, a1 = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi
        for (ra, rb, col) in ((1.0, 1.18, H('#c8a878')),):
            p = [(cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr) for a, rr in ((a0, ra), (a1, ra), (a1, rb), (a0, rb))]
            vs = [B.bm.verts.new(G(px, py, z_of(px, py) + .05)) for px, py in p]; B.bm.faces.new(vs); B.paint(vs, col, .04)
        if k % 2 == 0:
            for rr in (.96, 1.24):
                px, py = cx + math.cos(a0) * rx * rr, cy + math.sin(a0) * ry * rr
                vs = C.bm_cyl(B.bm, G(px, py, z_of(px, py) - .1), G(px, py, z_of(px, py) + .45), .04, .04, 4); B.paint(vs, H('#f4f0e6'), .03)


def peuplier(B, x, y, z, s, rnd):
    """[C?] arbre très haut et mince ; [I] peuplier élancé"""
    h = 4.2 * s
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + h * .3), .08 * s, .06 * s, 5); B.paint(vs, H('#6a5442'), .04)
    vs = C.bm_ico(B.bm, G(x, y, z + h * .62), .45 * s, 1, (1, 1, 4.2), .1, rnd.random() * 9); B.paint(vs, C.mix(H('#4a8a3a'), H('#6a9a40'), rnd.random()), .07)


def herbe(B, x, y, z, s, rnd):
    """[I] touffe d'herbes hautes de la plaine"""
    for k in range(5):
        a = k * 1.25 + rnd.random(); vs = C.bm_cyl(B.bm, G(x, y, z - .05), G(x + math.cos(a) * .3 * s, y + math.sin(a) * .3 * s, z + 1.1 * s), .05 * s, .005, 3)
        B.paint(vs, C.mix(H('#a8b860'), H('#c8c878'), rnd.random()), .05)
