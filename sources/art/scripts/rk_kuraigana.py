"""RISK OP — kit ROYAUME DÉCHU (Île de Kuraigana, île 38).
[C] île sombre et lugubre ; ruines partout (royaume de Shikkearu) ; château devenu la demeure de Mihawk ; terre remise en état ;
collines qui s'enroulent en volute (Sportskeeda Wiki, « Kuraigana Island in One Piece », consulté le 06/12/2026).
[I] formes et couleurs : pierre gris-violet, toits d'ardoise prune (comme l'aperçu 2.5D existant), tours rondes crénelées, donjon
à flèche ; volutes en herbe sombre ; potager en planches.
Aucun personnage, animal, emblème, inscription ni croix.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
import rk_ruines as RU
from rk_port import Frame, box, prism_x, window

H = C.hexc
G = C.g2b
PIERRE = [H('#6a6476'), H('#4e485a'), H('#5c5668'), H('#7a7484')]
ARDOISE = [H('#2b2333'), H('#3a2e44'), H('#241c2c')]
HERBE = [H('#4a5a3e'), H('#3e4e36'), H('#56664a')]


def _pt(F, u, v): return (F.x + u * F.t[0] + v * F.f[0], F.y + u * F.t[1] + v * F.f[1])


def tour(B, x, y, z0, r, h, rnd, toit=True):
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .4), G(x, y, z0 + h), r * 1.05, r, 12); B.paint(vs, PIERRE[rnd.randrange(4)], .05)
    if toit:
        vs = C.bm_cyl(B.bm, G(x, y, z0 + h), G(x, y, z0 + h + .2), r * 1.15, r * 1.15, 12); B.paint(vs, PIERRE[1], .03)
        vs = C.bm_cyl(B.bm, G(x, y, z0 + h + .2), G(x, y, z0 + h + .2 + r * 2.6), r * 1.15, .02, 12); B.paint(vs, ARDOISE[rnd.randrange(3)], .04)
    else:
        for k in range(8):
            if k % 2: continue
            a = k / 8 * 2 * math.pi; F = Frame(x + math.cos(a) * r * .88, y + math.sin(a) * r * .88, z0 + h, a)
            box(B, F, -.14, .14, -.12, .12, 0, .28, PIERRE[3], .03)
    for k in range(3):
        a = k / 3 * 2 * math.pi + .3; F = Frame(x + math.cos(a) * r, y + math.sin(a) * r, z0, a); window(B, F, 0, 0, h * .7, .16, .34)
    return z0 + h + (.2 + r * 2.6 if toit else .28)


def chateau(B, x, y, z0, rnd, face):
    """[C] château ; [I] enceinte carrée à quatre tours crénelées, logis à pignons, donjon carré à flèche, tourelles"""
    F = Frame(x, y, z0, face)
    for s in (-1, 1):
        box(B, F, -3.0, 3.0, s * 2.8 - .25, s * 2.8 + .25, -.4, 1.6, PIERRE[1], .04)
        box(B, F, s * 3.0 - .25, s * 3.0 + .25, -2.8, 2.8, -.4, 1.6, PIERRE[1], .04)
    box(B, F, -.7, .7, 2.6, 2.9, -.4, 1.2, H('#241c20'), .02)                          # porte
    for su in (-1, 1):
        for sv in (-1, 1): tour(B, *_pt(F, su * 3.0, sv * 2.8), z0, .7, 2.4, rnd, toit=False)
    box(B, F, -2.3, .8, -2.0, .4, -.3, 3.2, PIERRE[0], .04)                            # logis
    prism_x(B, F, -2.4, .9, -2.1, .5, 3.2, 1.6, ARDOISE[0])
    for u in (-1.6, -.7, .2):
        for zz in (1.1, 2.3): window(B, F, u, .4, zz, .22, .42)
    box(B, F, .9, 2.4, -2.1, -.4, -.3, 6.2, PIERRE[2], .04)                             # donjon
    for zz in (2.0, 3.6, 5.0): window(B, F, 1.65, -.4, zz, .24, .45)
    for su in (.9, 2.4):
        for sv in (-2.1, -.4): tour(B, *_pt(F, su, sv), z0 + 5.2, .3, 1.4, rnd)
    px, py = _pt(F, 1.65, -1.25)
    vs = C.bm_cyl(B.bm, G(px, py, z0 + 6.2), G(px, py, z0 + 10.0), 1.05, .02, 4); B.paint(vs, ARDOISE[1], .04)
    return 10.0


def volute(B, cx, cy, z0, r, h, sens, rnd):
    """[C] colline qui s'enroule en volute ; [I] tige d'herbe sombre qui s'élève du sommet et s'enroule sur elle-même"""
    dx, dy = math.cos(sens), math.sin(sens); n = 30; rho0 = r * .5; zt = z0 + h - .6
    ox, oy = cx + dx * rho0, cy + dy * rho0
    pts = [G(cx, cy, zt - 1.6)]
    for k in range(n + 1):
        t = k / n; phi = t * 1.8 * math.pi; rho = rho0 * (1 - .78 * t)
        hor = -rho * math.cos(phi); ver = rho * math.sin(phi) * 1.15
        pts.append(G(ox + dx * hor, oy + dy * hor, zt + ver))
    vs = C.bm_tube(B.bm, pts, lambda t: r * .3 * (1 - .8 * t) + .05, 10); B.paint(vs, HERBE[rnd.randrange(3)], .06)


def ruine(B, x, y, z, ang, w, d, rnd):
    """[C] ruines partout ; [I] maison sans toit aux murs brisés, gravats"""
    F = Frame(x, y, z, ang); col = PIERRE[rnd.randrange(4)]
    RU.mur_brise(B, F, -w / 2, w / 2, d / 2 - .12, d / 2, 0, 1.4, rnd, col)
    RU.mur_brise(B, F, -w / 2, w / 2, -d / 2, -d / 2 + .12, 0, 1.0, rnd, col)
    for s in (-1, 1):
        G_ = Frame(x + s * (w / 2 - .06) * F.t[0], y + s * (w / 2 - .06) * F.t[1], z, ang + math.pi / 2)
        RU.mur_brise(B, G_, -d / 2, d / 2, -.06, .06, 0, 1.2, rnd, col)
    RU.gravats(B, F, 4, -w / 2, w / 2, -d / 2, d / 2, 0, rnd)


def potager(B, cx, cy, r, zg, rnd):
    """[C] terre remise en état ; [I] planches de culture en rangs, clôture basse"""
    for i in range(-3, 4):
        for j in range(-2, 3):
            x, y = cx + i * .9, cy + j * 1.1
            if math.hypot(x - cx, y - cy) > r - .5: continue
            F = Frame(x, y, zg(x, y), 0); box(B, F, -.32, .32, -.42, .42, -.2, .12, H('#5a4030'), .05)
            for k in range(3): box(B, F, -.25, .25, -.32 + k * .3, -.22 + k * .3, .12, .28, H('#6a9a48'), .1)
