"""RISK OP — kit ROYAUME DE NEIGE (Île de Drum, île 36).
[C] château de Drum au sommet de Drum Rock ; téléphérique (Drum Ropeway) entre le château et le reste du royaume (Sportskeeda Wiki,
« Drum Rockies in One Piece », consulté le 06/12/2026).
[I] toutes les formes et couleurs : pierre blanche, toits coniques bleus (comme l'aperçu 2.5D existant), neige sur les toits ;
gares et cabine du téléphérique en bois et fer.
Aucun personnage, aucun insigne royal, aucune inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip, window

H = C.hexc
G = C.g2b
PIERRE = [H('#f2f4f8'), H('#dde2ea'), H('#c8ced8'), H('#b0b8c4')]
BLEU = [H('#3d64b8'), H('#345aa8'), H('#4a72c4')]
NEIGE = H('#fbfdff')
BOIS = H('#6a4a34')
FER = H('#3a3c44')


def tour(B, x, y, z0, r, h, rnd, toit=2.6):
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .4), G(x, y, z0 + h), r, r * .95, 12); B.paint(vs, PIERRE[rnd.randrange(3)], .03)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + h), G(x, y, z0 + h + .15), r * 1.12, r * 1.12, 12); B.paint(vs, PIERRE[3], .02)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + h + .15), G(x, y, z0 + h + .15 + toit * r), r * 1.15, .03, 12); B.paint(vs, BLEU[rnd.randrange(3)], .04)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + h + .1), G(x, y, z0 + h + .55), r * 1.17, r * .95, 12); B.paint(vs, NEIGE, .01)     # neige au bas du cône
    for k in range(4):
        a = k / 4 * 2 * math.pi + .4; F = Frame(x + math.cos(a) * r, y + math.sin(a) * r, z0, a)
        window(B, F, 0, 0, h * .65, .22, .36)
    return z0 + h + .15 + toit * r


def chateau(B, x, y, z0, rnd, face):
    """[C] château de Drum au sommet de Drum Rock ; [I] courtine basse, corps de logis, grand donjon à toit conique, six tours"""
    F = Frame(x, y, z0, face)
    box(B, F, -3.3, 3.3, -2.4, 2.4, -.5, .5, PIERRE[3], .03)                             # terrasse
    box(B, F, -2.6, 2.6, -1.5, 1.5, .5, 3.4, PIERRE[1], .03)                             # logis
    prism_x(B, F, -2.7, 2.7, -1.6, 1.6, 3.4, 1.6, BLEU[0])
    for k in range(5):
        u = -2.0 + k
        for zz in (1.3, 2.5): window(B, F, u, 1.5, zz, .26, .42)
    box(B, F, -.55, .55, 1.5, 1.6, .5, 1.6, H('#4a3a30'), .03)                           # porte
    top = tour(B, *_pt(F, 0, -.2), z0 + .5, 1.25, 6.5, rnd, 2.4)                       # donjon
    for su, sv, r, h in ((-2.9, 1.9, .65, 3.6), (2.9, 1.9, .65, 3.6), (-2.9, -1.9, .6, 4.2), (2.9, -1.9, .6, 4.2), (-1.6, 1.8, .45, 4.6), (1.6, 1.8, .45, 4.6)):
        tour(B, *_pt(F, su, sv), z0 + .2, r, h, rnd, 2.7)
    return top


def _pt(F, u, v): return (F.x + u * F.t[0] + v * F.f[0], F.y + u * F.t[1] + v * F.f[1])


def gare(B, x, y, z0, ang, rnd):
    """[C] téléphérique ; [I] gare de bois sur socle de pierre, poutre de câble"""
    F = Frame(x, y, z0, ang)
    box(B, F, -1.0, 1.0, -.8, .8, -.4, .3, PIERRE[3], .03)
    box(B, F, -.9, .9, -.7, .7, .3, 1.6, BOIS, .05)
    prism_x(B, F, -1.0, 1.0, -.8, .8, 1.6, .7, BLEU[1])
    box(B, F, -.15, .15, -.8, .8, 1.6, 1.7, NEIGE, .01)
    box(B, F, -.6, .6, .8, .9, .3, 1.2, H('#2a2a30'), .02)
    return z0 + 1.4


def cables(B, a, b, n=40):
    """[C] câbles du téléphérique (deux, légèrement pendants) et une cabine à mi-parcours [I]"""
    (ax, ay, az), (bx, by, bz) = a, b; ang = math.atan2(by - ay, bx - ax); ox, oy = -math.sin(ang) * .35, math.cos(ang) * .35
    L_ = math.hypot(bx - ax, by - ay)
    for s in (-1, 1):
        pts = [(ax + (bx - ax) * k / n + s * ox, ay + (by - ay) * k / n + s * oy, az + (bz - az) * k / n - .06 * L_ * (k / n) * (1 - k / n)) for k in range(n + 1)]
        vs = C.bm_tube(B.bm, [G(*p) for p in pts], lambda t: .05, 4); B.paint(vs, FER, .02)
    t = .45; cx, cy, cz = ax + (bx - ax) * t + ox, ay + (by - ay) * t + oy, az + (bz - az) * t - .06 * L_ * t * (1 - t)
    vs = C.bm_cyl(B.bm, G(cx, cy, cz - .5), G(cx, cy, cz), .03, .03, 4); B.paint(vs, FER, .02)
    F = Frame(cx, cy, cz - .5, ang)
    box(B, F, -.35, .35, -.5, .5, -.75, 0, H('#c84a3a'), .04)
    box(B, F, -.36, .36, -.42, .42, -.45, -.2, H('#2a2a30'), .02)
