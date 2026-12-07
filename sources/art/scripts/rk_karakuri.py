"""RISK OP — kit PAYS DU FUTUR (Île de Karakuri, île 43).
[C] Baldimore, pays du futur : technologie avancée, structures mécaniques ; deux boulons géants plantés dans la plus haute montagne ;
laboratoire de Vegapunk (Sportskeeda Wiki, « Karakuri Island in One Piece », consulté le 06/12/2026).
[I] formes et couleurs : boulons à tête hexagonale d'acier, labo de métal riveté à cheminées et conduites, maisons à engrenages de
façade et tuyaux de cuivre, ateliers, neige sur les toits [C? hiver].
Aucun personnage, cyborg, animal, emblème ni inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, prism_x, window
from rk_retrofutur import coupole

H = C.hexc
G = C.g2b
ACIER = [H('#8a929c'), H('#6e7680'), H('#a4acb6')]
CUIVRE = [H('#c07a40'), H('#a8683a'), H('#d8925a')]
MURS = [H('#d8c8a8'), H('#c8b490'), H('#b8c0c8'), H('#a8988a')]
TOIT = [H('#5a6470'), H('#4a525c'), H('#6a5a50')]
NEIGE = H('#f4f6fa')


def _pt(F, u, v): return (F.x + u * F.t[0] + v * F.f[0], F.y + u * F.t[1] + v * F.f[1])


def boulon(B, x, y, z, ang, L_=6.0, r=1.1):
    """[C] boulon géant planté dans la montagne ; [I] tige filetée qui sort du flanc, tête hexagonale, rondelle"""
    dx, dy = math.cos(ang), math.sin(ang)
    vs = C.bm_cyl(B.bm, G(x - dx * 2, y - dy * 2, z), G(x + dx * L_, y + dy * L_, z), r * .55, r * .55, 10); B.paint(vs, ACIER[1], .03)
    for k in range(8):
        t = .5 + k * .5; vs = C.bm_cyl(B.bm, G(x + dx * t, y + dy * t, z), G(x + dx * (t + .18), y + dy * (t + .18), z), r * .62, r * .62, 10); B.paint(vs, ACIER[0], .03)
    vs = C.bm_cyl(B.bm, G(x + dx * L_, y + dy * L_, z), G(x + dx * (L_ + .25), y + dy * (L_ + .25), z), r * 1.3, r * 1.3, 16); B.paint(vs, ACIER[2], .02)
    vs = C.bm_cyl(B.bm, G(x + dx * (L_ + .25), y + dy * (L_ + .25), z), G(x + dx * (L_ + 1.3), y + dy * (L_ + 1.3), z), r * 1.15, r * 1.15, 6); B.paint(vs, ACIER[0], .03)


def labo(B, x, y, z0, ang, rnd):
    """[C] laboratoire de Vegapunk ; [I] halle de métal rivetée, coupole d'observation, trois cheminées, conduites et réservoir"""
    F = Frame(x, y, z0, ang)
    box(B, F, -3.0, 3.0, -2.0, 2.0, -.4, 3.0, ACIER[1], .03)
    for k in range(7):
        u = -2.7 + k * .9; box(B, F, u - .06, u + .06, 2.0, 2.05, -.3, 2.9, ACIER[2], .02)
    for u in (-2.0, -.7, .7, 2.0): window(B, F, u, 2.0, 1.9, .34, .5)
    box(B, F, -.6, .6, 2.0, 2.06, -.3, 1.3, H('#2a2c30'), .02)
    box(B, F, -3.1, 3.1, -2.1, 2.1, 3.0, 3.2, ACIER[0], .02)
    cx, cy = _pt(F, -1.2, -.3); coupole(B, cx, cy, z0 + 3.2, 1.4, ACIER[2], 14, 5)
    for k, u in enumerate((1.0, 1.8, 2.5)):
        px, py = _pt(F, u, -1.2); vs = C.bm_cyl(B.bm, G(px, py, z0 + 3.0), G(px, py, z0 + 5.6 + k * .6), .28, .24, 8); B.paint(vs, CUIVRE[k % 3], .03)
        vs = C.bm_cyl(B.bm, G(px, py, z0 + 5.6 + k * .6), G(px, py, z0 + 5.8 + k * .6), .34, .34, 8); B.paint(vs, ACIER[1], .02)
    rx, ry = _pt(F, 4.2, 0); vs = C.bm_ico(B.bm, G(rx, ry, z0 + 1.6), 1.3, 2); B.paint(vs, CUIVRE[2], .03)
    for zz in (.6, 1.2):
        vs = C.bm_cyl(B.bm, G(*_pt(F, 3.0, .5), z0 + zz), G(rx, ry, z0 + zz + .4), .14, .14, 6); B.paint(vs, CUIVRE[0], .02)
    vs = C.bm_cyl(B.bm, G(rx, ry, z0 - .3), G(rx, ry, z0 + .5), .8, .8, 8); B.paint(vs, ACIER[1], .02)
    return 6.8


def engrenage(B, F, u, v, z, r, col):
    """roue dentée plaquée sur la face v"""
    n = 10; pts = []
    for k in range(n * 2):
        a = k / (n * 2) * 2 * math.pi; rr = r if k % 2 == 0 else r * .8
        pts.append(F.p(u + math.cos(a) * rr, v + .03, z + math.sin(a) * rr))
    vs = [B.bm.verts.new(p) for p in pts]; B.bm.faces.new(vs); B.paint(vs, col, .03)


def maison(B, x, y, z0, ang, w, d, rnd, etages=1):
    """[C] structures mécaniques ; [I] maison enduite, engrenage de façade, tuyau de cuivre, toit d'ardoise enneigé"""
    F = Frame(x, y, z0, ang); h = .8 + .75 * etages
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, h, MURS[rnd.randrange(4)], .04)
    for e in range(etages): window(B, F, -w / 4, d / 2, .5 + e * .75, .2, .32)
    engrenage(B, F, w / 4, d / 2, h * .55, .26, CUIVRE[rnd.randrange(3)])
    prism_x(B, F, -w / 2 - .08, w / 2 + .08, -d / 2 - .08, d / 2 + .08, h, d * .55, TOIT[rnd.randrange(3)])
    prism_x(B, F, -w / 2 + .1, w / 2 - .1, -d / 4, d / 4, h + d * .28, d * .28, NEIGE)
    px, py = _pt(F, w / 2 - .15, -d / 4)
    vs = C.bm_cyl(B.bm, G(px, py, z0 - .2), G(px, py, z0 + h + d * .55 + .5), .07, .07, 6); B.paint(vs, CUIVRE[0], .02)


def atelier(B, x, y, z0, ang, w, d, rnd):
    """[I] atelier : hangar de tôle, grande roue dentée, cheminée"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 1.3, ACIER[rnd.randrange(3)], .04)
    prism_x(B, F, -w / 2 - .08, w / 2 + .08, -d / 2 - .08, d / 2 + .08, 1.3, d * .35, TOIT[0])
    engrenage(B, F, 0, d / 2, .8, .45, CUIVRE[1])
    px, py = _pt(F, -w / 3, 0); vs = C.bm_cyl(B.bm, G(px, py, z0 + 1.3), G(px, py, z0 + 2.6), .15, .13, 6); B.paint(vs, H('#5a5050'), .03)


def usine(B, x, y, z0, ang, w, d, rnd):
    """[I] petite usine : hall, deux cheminées de brique, roues dentées"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 1.8, H('#a8583e'), .04)
    for s in (-1, 1):
        px, py = _pt(F, s * w / 3, -d / 4); vs = C.bm_cyl(B.bm, G(px, py, z0 + 1.8), G(px, py, z0 + 3.6), .2, .17, 8); B.paint(vs, H('#8a4632'), .03)
    engrenage(B, F, -w / 4, d / 2, 1.0, .38, ACIER[2]); engrenage(B, F, w / 4, d / 2, 1.2, .3, CUIVRE[2])
    box(B, F, -w / 2 - .05, w / 2 + .05, -d / 2 - .05, d / 2 + .05, 1.8, 1.9, NEIGE, .01)
