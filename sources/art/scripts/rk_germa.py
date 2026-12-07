"""RISK OP — kit NATION SANS SOL (Royaume de Germa, île 37).
[C] plateformes à garde-corps sur des coquilles d'escargots géants ; navires assemblés, mâts et voiles abaissés ; château royal
central ; bâtiments d'allure de châteaux (tours, tourelles, donjons, murs arrondis, flèches coniques) en brique ; salles de métal
et laboratoires futuristes (Sportskeeda Wiki, « Germa Kingdom in One Piece », consulté le 06/12/2026).
[I] formes et couleurs : brique rouge-brun, toits rouges (comme l'aperçu 2.5D existant), métal gris-bleu, coquilles brunes à spirale
vues seulement au ras de l'eau (aucune tête ni œil).
Aucun personnage, aucun emblème (pas de « 66 »), aucune inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, window
from rk_retrofutur import coupole

H = C.hexc
G = C.g2b
BRIQUE = [H('#a8583e'), H('#9a4e36'), H('#b6684a'), H('#8a4632')]
TOIT = [H('#b0302a'), H('#9c2a26'), H('#c23c30')]
PIERRE = H('#c8bca8')
METAL = [H('#8a9aaa'), H('#7a8a9c'), H('#a2b0bc')]
FER = H('#3c3e46')
COQ = [H('#8a6a4a'), H('#c8a878'), H('#6e5238')]
PONT = H('#9a8670')
VOILE = H('#ece4d0')


def plateforme(B, x, y, r, zp, rnd):
    """[C] plateforme à garde-corps posée sur une coquille ; [I] spirale brune au ras de l'eau, pont pavé, bordure de fer"""
    g = C.bm_ico(B.bm, G(x, y, zp - 1.1), 1, 2, (r * 1.04, r * 1.04, 1.5))
    vs = g; B.paint(vs, COQ[0], .03)
    for v in vs:                                                         # bandes en spirale [I]
        dx, dy = v.co.x - G(x, y, 0)[0], v.co.y - G(x, y, 0)[1]
        k = (math.atan2(dy, dx) / (2 * math.pi) * 3 + math.hypot(dx, dy) / r * 2.2) % 1
        if k < .22: B.paint([v], COQ[1], .02)
        elif k < .3: B.paint([v], COQ[2], .02)
    vs = C.bm_cyl(B.bm, G(x, y, zp - .35), G(x, y, zp), r, r, 24); B.paint(vs, PONT, .05)
    vs = C.bm_cyl(B.bm, G(x, y, zp - .45), G(x, y, zp - .3), r + .08, r + .08, 24); B.paint(vs, FER, .02)
    n = int(r * 5)
    for k in range(n):
        a = k / n * 2 * math.pi
        vs = C.bm_cyl(B.bm, G(x + math.cos(a) * (r - .08), y + math.sin(a) * (r - .08), zp), G(x + math.cos(a) * (r - .08), y + math.sin(a) * (r - .08), zp + .5), .03, .03, 4); B.paint(vs, FER, .02)
    ring = [G(x + math.cos(k / 24 * 2 * math.pi) * (r - .08), y + math.sin(k / 24 * 2 * math.pi) * (r - .08), zp + .5) for k in range(25)]
    vs = C.bm_tube(B.bm, ring, lambda t: .04, 4); B.paint(vs, FER, .02)


def fleche(B, x, y, z, r, h, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z), G(x, y, z + h), r, .02, 10); B.paint(vs, TOIT[rnd.randrange(3)], .04)


def tour(B, x, y, z0, r, h, rnd, hr=2.2):
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .3), G(x, y, z0 + h), r, r, 12); B.paint(vs, BRIQUE[rnd.randrange(4)], .05)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + h), G(x, y, z0 + h + .14), r * 1.12, r * 1.12, 12); B.paint(vs, PIERRE, .02)
    fleche(B, x, y, z0 + h + .14, r * 1.15, hr * r, rnd)
    for k in range(3):
        a = k / 3 * 2 * math.pi + .5; F = Frame(x + math.cos(a) * r, y + math.sin(a) * r, z0, a); window(B, F, 0, 0, h * .7, .2, .34)
    return z0 + h + .14 + hr * r


def _pt(F, u, v): return (F.x + u * F.t[0] + v * F.f[0], F.y + u * F.t[1] + v * F.f[1])


def chateau(B, x, y, z0, R_, rnd):
    """[C] château royal central (tours, tourelles, donjon, murs arrondis, flèches coniques, brique) ; [I] plan circulaire concentrique"""
    n = 28                                                               # mur arrondi
    for k in range(n):
        a0, a1 = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi
        if k in (6, 7): continue                                         # porte au sud
        ax, ay = x + math.cos(a0) * R_ * .82, y + math.sin(a0) * R_ * .82; bx, by = x + math.cos(a1) * R_ * .82, y + math.sin(a1) * R_ * .82
        F = Frame((ax + bx) / 2, (ay + by) / 2, z0, (a0 + a1) / 2); L_ = math.hypot(bx - ax, by - ay) / 2 + .03
        box(B, F, -L_, L_, -.3, .3, -.3, 1.8, BRIQUE[k % 4], .04)
        if k % 2 == 0: box(B, F, -L_ * .5, L_ * .5, -.32, .32, 1.8, 2.05, PIERRE, .02)
    for k in range(7):
        a = k / 7 * 2 * math.pi + .2
        tour(B, x + math.cos(a) * R_ * .82, y + math.sin(a) * R_ * .82, z0, .75, 3.2, rnd, 2.3)
    # logis en anneau intérieur, trois corps
    for k in range(3):
        a = k / 3 * 2 * math.pi + 1.1; F = Frame(x + math.cos(a) * R_ * .45, y + math.sin(a) * R_ * .45, z0, a)
        box(B, F, -2.2, 2.2, -1.0, 1.0, -.3, 3.4, BRIQUE[k], .04)
        prism_x(B, F, -2.3, 2.3, -1.1, 1.1, 3.4, 1.3, TOIT[k % 3])
        for u in (-1.4, -.45, .45, 1.4):
            for zz in (1.2, 2.4): window(B, F, u, 1.0, zz, .24, .4)
        tour(B, *_pt(F, 2.3, 0), z0, .55, 4.4, rnd, 2.6); tour(B, *_pt(F, -2.3, 0), z0, .55, 4.4, rnd, 2.6)
    # donjon
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .3), G(x, y, z0 + 1.2), 2.6, 2.4, 16); B.paint(vs, PIERRE, .03)
    top = tour(B, x, y, z0 + 1.2, 1.8, 7.5, rnd, 2.0)
    for k in range(4):
        a = k / 4 * 2 * math.pi + .78
        tour(B, x + math.cos(a) * 1.9, y + math.sin(a) * 1.9, z0 + 6.0, .45, 3.6, rnd, 2.8)
    return top


def maison(B, x, y, z0, ang, w, d, rnd, etages=1):
    """[C] bâtiment d'allure de château en brique ; [I] corps à toit rouge et tourelle d'angle à flèche"""
    F = Frame(x, y, z0, ang); h = .9 + .8 * etages; col = BRIQUE[rnd.randrange(4)]
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.3, h, col, .05)
    prism_x(B, F, -w / 2 - .06, w / 2 + .06, -d / 2 - .06, d / 2 + .06, h, d * .55, TOIT[rnd.randrange(3)])
    for u in (-w / 4, w / 4):
        for e in range(etages): window(B, F, u, d / 2, .55 + e * .8, .18, .3)
    s = rnd.choice((-1, 1)); px, py = _pt(F, s * w / 2, d / 2)
    vs = C.bm_cyl(B.bm, G(px, py, z0 - .2), G(px, py, z0 + h + .5), .22, .22, 8); B.paint(vs, col, .04)
    fleche(B, px, py, z0 + h + .5, .27, .9, rnd)


def labo(B, x, y, z0, ang, w, d, rnd):
    """[C] salles de métal et laboratoires d'aspect futuriste ; [I] bloc de métal, coupole, antenne, conduites"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.3, 1.2, METAL[rnd.randrange(3)], .03)
    for u in (-w / 3, 0, w / 3): box(B, F, u - .14, u + .14, d / 2, d / 2 + .02, .45, .85, H('#9ad8f0'), .03)
    coupole(B, x, y, z0 + 1.2, min(w, d) * .42, METAL[2], 12, 4)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + 1.2 + min(w, d) * .4), G(x, y, z0 + 2.6), .04, .02, 4); B.paint(vs, FER, .02)
    px, py = _pt(F, w / 2 + .1, 0); vs = C.bm_cyl(B.bm, G(px, py, z0 - .2), G(px, py, z0 + 1.6), .12, .12, 6); B.paint(vs, METAL[0], .02)


def caserne(B, x, y, z0, ang, w, d, rnd):
    """[I] caserne de brique à toit plat crénelé (armée du royaume)"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.3, 1.4, BRIQUE[3], .04)
    box(B, F, -w / 2 - .05, w / 2 + .05, -d / 2 - .05, d / 2 + .05, 1.4, 1.5, PIERRE, .02)
    for k in range(int(w / .35)):
        u = -w / 2 + .15 + k * .35; box(B, F, u - .08, u + .08, d / 2 - .1, d / 2 + .05, 1.5, 1.7, PIERRE, .02)
    for u in (-w / 3, 0, w / 3): window(B, F, u, d / 2, .8, .2, .35)


def mat_abaisse(B, x, y, z0, ang, rnd):
    """[C] mâts et voiles abaissés pour le raccordement ; [I] mât couché sur chevalet, voile ferlée"""
    F = Frame(x, y, z0, ang)
    box(B, F, -.25, .25, -.3, .3, 0, .6, H('#6a4a34'), .03); box(B, F, -.25, .25, 3.6, 4.2, 0, .9, H('#6a4a34'), .03)
    vs = C.bm_cyl(B.bm, F.p(0, -.8, .45), F.p(0, 5.2, 1.0), .2, .12, 8); B.paint(vs, H('#7a5434'), .04)
    for v in (1.6, 3.6):
        vs = C.bm_cyl(B.bm, F.p(-1.6, v, .9), F.p(1.6, v, .9), .1, .1, 6); B.paint(vs, H('#7a5434'), .04)
        vs = C.bm_cyl(B.bm, F.p(-1.5, v, 1.05), F.p(1.5, v, 1.05), .17, .17, 8); B.paint(vs, VOILE, .03)


def passerelle(B, a, b, zp):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    F = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zp, ang - math.pi / 2)
    box(B, F, -L_ / 2, L_ / 2, -.6, .6, -.25, 0, H('#7a6a58'), .04)
    for s in (-1, 1):
        box(B, F, -L_ / 2, L_ / 2, s * .6 - .03, s * .6 + .03, .4, .46, FER, .02)
        for k in range(int(L_ / .5) + 1): box(B, F, -L_ / 2 + k * .5 - .025, -L_ / 2 + k * .5 + .025, s * .6 - .025, s * .6 + .025, 0, .45, FER, .02)
