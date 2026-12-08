"""RISK OP — kit NAVIRE-ÎLE GOTHIQUE (Thriller Bark, île 34).
[C] le plus grand navire pirate du monde ; grand mur extérieur avec une porte ; vieux mur intérieur en ruine à tours le long d'une
douve ; manoir gothique ; la tour centrale est le mât ; pont entre tour et manoir (jardin) ; quatre chaînes du mur au mât ;
forêt morte ; cimetière (Sportskeeda Wiki, « Thriller Bark in One Piece », consulté le 06/12/2026).
[I] toutes les formes et couleurs : pierre gris-violet, ardoise vert-de-gris, flèches pointues, vergues en croix sur la tour-mât,
double porte sans figure, stèles sans croix ni symbole.
Aucun personnage, zombie, emblème, inscription, figure de proue ni symbole religieux.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip

H = C.hexc
G = C.g2b
PIERRE = [H('#7a7480'), H('#6a6472'), H('#86808a'), H('#5c5864')]
ARDOISE = [H('#3e4a4c'), H('#4a5654'), H('#34403e')]
BOIS = [H('#4e3a2e'), H('#5a4434'), H('#3e2e24')]
FER = H('#3a3a3e')
VITRE = H('#e0b860')        # fenêtres éclairées, jaune pâle [I]
NOIR = H('#1e1c22')
TOMBE = [H('#8e8a8a'), H('#7c7878'), H('#9a9692')]
HAIE = H('#4a5a3a')


def fleche(B, x, y, z, r, h, col=None, seg=8):
    """flèche pointue (toit conique très effilé) + pointe de fer"""
    vs = C.bm_cyl(B.bm, G(x, y, z), G(x, y, z + h), r, .02, seg); B.paint(vs, col or ARDOISE[0], .04)
    vs = C.bm_cyl(B.bm, G(x, y, z + h - .05), G(x, y, z + h + .35 * r + .15), .03, .01, 4); B.paint(vs, FER, .02)


def ogive(B, F, u, v, z, w, h, col=VITRE):
    """fenêtre en arc brisé sur la face v (pentagone sombre + vitre)"""
    e = .02
    quad(B, F, [(u - w / 2 - .04, v + e, z), (u + w / 2 + .04, v + e, z), (u + w / 2 + .04, v + e, z + h), (u, v + e, z + h + w * .7), (u - w / 2 - .04, v + e, z + h)], NOIR, .02)
    quad(B, F, [(u - w / 2 + .03, v + 2 * e, z + .05), (u + w / 2 - .03, v + 2 * e, z + .05), (u + w / 2 - .03, v + 2 * e, z + h - .03), (u, v + 2 * e, z + h + w * .5), (u - w / 2 + .03, v + 2 * e, z + h - .03)], col, .08)


def tourelle(B, x, y, z0, r, h, rnd, hr=None):
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .3), G(x, y, z0 + h), r, r, 10); B.paint(vs, PIERRE[rnd.randrange(4)], .04)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + h), G(x, y, z0 + h + .12), r * 1.15, r * 1.15, 10); B.paint(vs, PIERRE[3], .03)
    fleche(B, x, y, z0 + h + .12, r * 1.15, hr or r * 3.2, ARDOISE[rnd.randrange(3)], 10)


def tour_ruine(B, x, y, z0, rnd, r=.9, h=3.6):
    """[C] tours du vieux mur intérieur en ruine ; [I] tour ronde au sommet ébréché, sans toit"""
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .5), G(x, y, z0 + h), r * 1.08, r, 12); B.paint(vs, PIERRE[rnd.randrange(4)], .06)
    for k in range(10):
        if rnd.random() < .45: continue
        a = k / 10 * 2 * math.pi; F = Frame(x + math.cos(a) * r * .85, y + math.sin(a) * r * .85, z0 + h, a)
        box(B, F, -.16, .16, -.14, .14, 0, rnd.uniform(.15, .6), PIERRE[3], .05)


def corps(B, F, u0, u1, v0, v1, z0, h, rnd, pente=1.6, nf=None):
    """corps de bâtiment gothique : murs, contreforts, fenêtres en ogive sur les deux longues faces, toit très raide"""
    col = PIERRE[rnd.randrange(4)]
    box(B, F, u0, u1, v0, v1, -.4, h, col, .05)
    nf = nf or max(1, int((u1 - u0) / .9))
    for k in range(nf + 1):
        u = u0 + (u1 - u0) * k / nf
        for v, s in ((v1, 1), (v0, -1)):
            box(B, F, u - .08, u + .08, v - (.0 if s > 0 else .18), v + (.18 if s > 0 else 0), -.4, h * .85, PIERRE[3], .03)
    for k in range(nf):
        u = u0 + (u1 - u0) * (k + .5) / nf
        for zz in [z for z in (.5, 1.9, 3.3) if z + 1.1 < h]: ogive(B, F, u, v1, zz, .32, .7, VITRE if rnd.random() < .45 else NOIR)
    prism_x(B, F, u0 - .12, u1 + .12, v0 - .15, v1 + .15, h, (v1 - v0) * .5 * pente + .3, ARDOISE[rnd.randrange(3)])
    return h + (v1 - v0) * .5 * pente + .3


def manoir(B, x, y, z0, ang, rnd):
    """[C] manoir de style gothique ; [I] corps principal à trois niveaux, deux ailes, tour-porche à flèche, tourelles d'angle"""
    F = Frame(x, y, z0, ang)
    top = corps(B, F, -3.6, 3.6, -1.6, 1.6, 0, 4.6, rnd, 1.7, 7)
    for s in (-1, 1):                                            # ailes en retour vers l'avant
        corps(B, Frame(*_pt(F, s * 4.6, .4), z0, ang), -1.0, 1.0, -2.2, 2.2, 0, 3.4, rnd, 1.6, 2)
        for v in (-2.2, 2.2):
            px, py = _pt(F, s * 4.6 + s * 1.0, v); tourelle(B, px, py, z0, .45, 4.3, rnd)
    # tour-porche centrale
    box(B, F, -1.0, 1.0, 1.0, 2.6, -.4, 7.2, PIERRE[1], .04)
    ogive(B, F, 0, 2.6, 0, .9, 1.4, NOIR)
    for zz in (2.6, 4.4): ogive(B, F, 0, 2.6, zz, .45, .9)
    box(B, F, -1.12, 1.12, .88, 2.72, 7.2, 7.4, PIERRE[3], .03)
    for su in (-1, 1):
        for sv in (1.0, 2.6):
            px, py = _pt(F, su * .95, sv); fleche(B, px, py, z0 + 7.4, .22, 1.4, ARDOISE[1], 6)
    px, py = _pt(F, 0, 1.8); fleche(B, px, py, z0 + 7.4, 1.15, 5.2, ARDOISE[0], 8)
    for su in (-2.2, 2.2):                                       # flèches du toit principal
        px, py = _pt(F, su, 0); fleche(B, px, py, z0 + top - .4, .28, 2.4, ARDOISE[2], 6)
    # escalier d'entrée
    for k in range(4): box(B, F, -1.3 + k * .05, 1.3 - k * .05, 2.6 + (3 - k) * .3, 2.9 + (3 - k) * .3, -.4, .1 + k * .12, PIERRE[2], .03)
    return 7.4 + 5.2


def _pt(F, u, v): return (F.x + u * F.t[0] + v * F.f[0], F.y + u * F.t[1] + v * F.f[1])


def mat(B, x, y, z0, rnd, h=21.0):
    """[C] la grande tour centrale est le mât du navire ; [I] fût de pierre et bois cerclé de fer, fenêtres en ogive, deux vergues
    en croix, hune à balustrade, flèche. Rend l'altitude de la hune (point d'ancrage des chaînes)."""
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .6), G(x, y, z0 + 2.0), 3.1, 2.8, 16); B.paint(vs, PIERRE[3], .04)   # socle
    vs = C.bm_cyl(B.bm, G(x, y, z0 + 2.0), G(x, y, z0 + h), 2.3, 1.25, 16); B.paint(vs, BOIS[0], .05)   # fût
    for k in range(7):
        zz = z0 + 2.0 + (h - 2.0) * (k + .5) / 7; r = 2.3 + (1.25 - 2.3) * (k + .5) / 7
        vs = C.bm_cyl(B.bm, G(x, y, zz - .12), G(x, y, zz + .12), r + .07, r + .07, 16); B.paint(vs, FER, .02)
        for j in range(4):
            a = j / 4 * 2 * math.pi + k * .7 + .4; Fw = Frame(x + math.cos(a) * r, y + math.sin(a) * r, zz + .4, a)
            if k < 6: ogive(B, Fw, 0, 0, 0, .3, .6, VITRE if rnd.random() < .5 else NOIR)
    for j, (zz, L_) in enumerate(((h * .52, 7.5), (h * .8, 5.5))):        # vergues en croix [C mât ; I]
        a = .35 + j * 1.2
        for s in (1, -1):
            vs = C.bm_cyl(B.bm, G(x, y, z0 + zz), G(x + math.cos(a) * L_ * s, y + math.sin(a) * L_ * s, z0 + zz - .3), .32, .14, 8); B.paint(vs, BOIS[1], .04)
    zh = z0 + h - .2
    vs = C.bm_cyl(B.bm, G(x, y, zh), G(x, y, zh + .35), 2.3, 2.3, 16); B.paint(vs, BOIS[2], .04)             # hune
    for k in range(16):
        a = k / 16 * 2 * math.pi
        vs = C.bm_cyl(B.bm, G(x + math.cos(a) * 2.2, y + math.sin(a) * 2.2, zh + .35), G(x + math.cos(a) * 2.2, y + math.sin(a) * 2.2, zh + .95), .05, .05, 4); B.paint(vs, FER, .02)
    vs = C.bm_cyl(B.bm, G(x, y, zh + .9), G(x, y, zh + 1.0), 2.25, 2.25, 16); B.paint(vs, FER, .02)
    vs = C.bm_cyl(B.bm, G(x, y, zh + .35), G(x, y, zh + 2.6), 1.2, 1.1, 12); B.paint(vs, PIERRE[0], .04)
    fleche(B, x, y, zh + 2.6, 1.4, 5.0, ARDOISE[0], 12)
    return zh


def chaine(B, a, b, n=26, mou=.12):
    """[C] chaîne entre le mur extérieur et le mât ; [I] maillons alternés le long d'une chaînette"""
    (ax, ay, az), (bx, by, bz) = a, b; L_ = math.dist(a, b); pts = []
    for k in range(n + 1):
        t = k / n; pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t - 4 * mou * L_ * t * (1 - t) * .25))
    for k in range(n):
        p, q = pts[k], pts[k + 1]
        rr = .22 if k % 2 == 0 else .14
        vs = C.bm_cyl(B.bm, G(*p), G(*q), rr, rr, 4 if k % 2 else 6); B.paint(vs, FER, .03)
    return pts


def rempart(B, pts_z, h=3.0, ep=.8):
    """[C] grand mur extérieur qui entoure l'île ; [I] bordage de bois noirci sur soubassement de pierre (flanc du navire), contreforts"""
    for k, ((ax, ay, az), (bx, by, bz)) in enumerate(zip(pts_z, pts_z[1:])):
        L_ = math.hypot(bx - ax, by - ay)
        if L_ > 3.2: continue
        F = Frame((ax + bx) / 2, (ay + by) / 2, min(az, bz), math.atan2(by - ay, bx - ax) - math.pi / 2)
        box(B, F, -L_ / 2 - .03, L_ / 2 + .03, -ep / 2, ep / 2, -2.2, .4, PIERRE[3], .04)
        box(B, F, -L_ / 2 - .03, L_ / 2 + .03, -ep / 2 + .05, ep / 2 - .05, .4, h, BOIS[k % 3], .05)
        box(B, F, -L_ / 2 - .03, L_ / 2 + .03, -ep / 2 - .02, ep / 2 + .02, h, h + .2, BOIS[2], .03)
        if k % 2 == 0: box(B, F, -.18, .18, -ep / 2 - .45, -ep / 2, -1.5, h - .3, PIERRE[1], .03)       # contrefort côté terre [I]


def porte(B, x, y, z0, ang, rnd):
    """[C] porte du mur extérieur qui s'ouvre et se ferme ; [I] deux tours carrées à flèche et grande double porte de bois ferrée"""
    F = Frame(x, y, z0, ang)
    for s in (-1, 1):
        box(B, F, s * 2.6 - .9, s * 2.6 + .9, -1.0, 1.0, -2.2, 5.6, PIERRE[1], .04)
        box(B, F, s * 2.6 - 1.0, s * 2.6 + 1.0, -1.1, 1.1, 5.6, 5.85, PIERRE[3], .03)
        px, py = _pt(F, s * 2.6, 0); fleche(B, px, py, z0 + 5.85, 1.15, 3.6, ARDOISE[0], 4)
        ogive(B, F, s * 2.6, 1.0, 3.0, .35, .8)
    box(B, F, -1.7, 1.7, -.55, .55, 4.3, 5.2, PIERRE[2], .04)                   # linteau
    for s in (-1, 1):                                                         # vantaux
        box(B, F, s * .85 - .85, s * .85 + .85, .3, .5, -.2, 4.3, BOIS[2], .04)
        for zz in (.8, 2.2, 3.6): box(B, F, s * .85 - .8, s * .85 + .8, .5, .56, zz, zz + .14, FER, .02)
    return 5.85 + 3.6


def pont_mat(B, a, b, z0, z1, rnd):
    """[C] pont reliant la tour-mât au manoir (jardin sur le pont) ; [I] tablier sur arches, garde-corps, petites haies taillées"""
    ax, ay = a; bx, by = b; L_ = math.hypot(bx - ax, by - ay); ang = math.atan2(by - ay, bx - ax)
    F = Frame((ax + bx) / 2, (ay + by) / 2, 0, ang - math.pi / 2)
    n = max(3, int(L_ / 2.6))
    for k in range(n + 1):
        u = -L_ / 2 + L_ * k / n
        if 0 < k < n: box(B, F, u - .35, u + .35, -.9, .9, z0 - .5, z1 - .6, PIERRE[k % 4], .04)
    box(B, F, -L_ / 2, L_ / 2, -1.1, 1.1, z1 - .6, z1, PIERRE[2], .04)
    box(B, F, -L_ / 2, L_ / 2, -1.0, 1.0, z1, z1 + .06, H('#5a6a48'), .05)
    for s in (-1, 1): box(B, F, -L_ / 2, L_ / 2, s * 1.05 - .06, s * 1.05 + .06, z1, z1 + .45, FER, .02)
    for k in range(int(L_ / 1.1)):
        u = -L_ / 2 + .6 + k * 1.1
        for s in (-1, 1):
            vs = C.bm_ico(B.bm, F.p(u, s * .65, z1 + .3), .26, 1, (1, 1, 1.1)); B.paint(vs, HAIE, .06)


def dependance(B, x, y, z0, ang, w, d, rnd, etages=1):
    """[C?] dépendances du manoir (salle de bal, laboratoire) ; [I] petit corps gothique à toit raide et flèche"""
    F = Frame(x, y, z0, ang); h = 1.5 + .9 * etages
    top = corps(B, F, -w / 2, w / 2, -d / 2, d / 2, 0, h, rnd, 1.5, max(1, int(w / .8)))
    if rnd.random() < .5: fleche(B, x, y, z0 + top - .2, .18, 1.2, ARDOISE[1], 6)


def masure(B, x, y, z0, ang, w, d, rnd):
    """[I] maison abandonnée de la forêt morte : bois sombre, toit affaissé, fenêtres noires"""
    F = Frame(x, y, z0, ang, roll=rnd.uniform(-.06, .06))
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 1.2, BOIS[rnd.randrange(3)], .07)
    for u in (-w / 4, w / 4): box(B, F, u - .12, u + .12, d / 2, d / 2 + .02, .45, .8, NOIR, .02)
    prism_x(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .1, d / 2 + .1, 1.2, d * .9, ARDOISE[rnd.randrange(3)])
    box(B, F, w / 2 - .35, w / 2 - .12, -.1, .12, 1.0, 1.2 + d * .8, PIERRE[3], .03)


def loge(B, x, y, z0, ang, rnd):
    """[I] loge de garde près de la porte : tour carrée trapue à flèche"""
    F = Frame(x, y, z0, ang)
    box(B, F, -.6, .6, -.6, .6, -.4, 2.4, PIERRE[rnd.randrange(4)], .04)
    ogive(B, F, 0, .6, .6, .3, .6)
    fleche(B, x, y, z0 + 2.4, .85, 2.0, ARDOISE[rnd.randrange(3)], 4)


def tombe(B, x, y, z, ang, kind, rnd):
    """[C] cimetière ; [I] stèle arrondie, dalle ou petit obélisque, sans croix ni symbole ni inscription"""
    F = Frame(x, y, z, ang, roll=rnd.uniform(-.08, .08)); col = TOMBE[rnd.randrange(3)]
    if kind == 'stele':
        box(B, F, -.2, .2, -.06, .06, -.2, .5, col, .04)
        vs = C.bm_cyl(B.bm, F.p(0, -.06, .5), F.p(0, .06, .5), .2, .2, 8); B.paint(vs, col, .04)
    elif kind == 'dalle':
        box(B, F, -.22, .22, -.4, .4, -.2, .12, col, .04); box(B, F, -.2, .2, -.42, -.32, .12, .4, col, .04)
    else:
        box(B, F, -.16, .16, -.16, .16, -.2, .2, col, .04)
        vs = C.bm_cyl(B.bm, F.p(0, 0, .2), F.p(0, 0, 1.0), .11, .03, 4); B.paint(vs, col, .04)


def grille(B, pts_z, h=.7):
    """[I] grille de fer du cimetière"""
    for (ax, ay, az), (bx, by, bz) in zip(pts_z, pts_z[1:]):
        L_ = math.hypot(bx - ax, by - ay); F = Frame((ax + bx) / 2, (ay + by) / 2, min(az, bz), math.atan2(by - ay, bx - ax) - math.pi / 2)
        box(B, F, -L_ / 2, L_ / 2, -.03, .03, h - .08, h, FER, .02)
        for k in range(int(L_ / .35)):
            u = -L_ / 2 + k * .35; box(B, F, u - .025, u + .025, -.025, .025, -.2, h + .12, FER, .02)
