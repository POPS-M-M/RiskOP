"""RISK OP — kit RESTAURANT FLOTTANT (Baratie, île 44).
[C] grand navire ovale à fond rond, mâts ordinaires ; grande salle au pont inférieur, cuisine au milieu, logements des cuisiniers en
haut ; canons sur les flancs ; deux petits bateaux annexes (Sportskeeda Wiki, « Baratie in One Piece », consulté le 06/12/2026).
[I] formes et couleurs : coque de bois, salle aux grandes baies, toits verts, cheminées de cuisine ; proue arrondie simple :
la tête de poisson n'est pas reprise.
Aucun personnage, emblème, inscription ni figure de proue.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, prism_x, window

H = C.hexc
G = C.g2b
COQUE = [H('#8a5a36'), H('#7a4e2e'), H('#9a6a42')]
MUR = [H('#f4ecdc'), H('#ece0c8')]
TOIT = [H('#3a7a5a'), H('#2e6a4e')]
VOILE = H('#f0e8d4')
FER = H('#3a3a40')


def ovale(B, F, a, b, z, col, n=28):
    vs = [B.bm.verts.new(F.p(math.cos(k / n * 2 * math.pi) * a, math.sin(k / n * 2 * math.pi) * b, z)) for k in range(n)]
    B.bm.faces.new(vs); B.paint(vs, col, .03); return vs


def etage(B, F, a, b, z0, h, col, n=24, baies=True):
    """corps ovale d'un pont (murs + fenêtres)"""
    for k in range(n):
        t0, t1 = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi
        p = [F.p(math.cos(t) * a, math.sin(t) * b, zz) for t, zz in ((t0, z0), (t1, z0), (t1, z0 + h), (t0, z0 + h))]
        vs = [B.bm.verts.new(q) for q in p]; B.bm.faces.new(vs); B.paint(vs, col, .03)
        if baies and k % 2 == 0:
            tm = (t0 + t1) / 2; ca, sa = math.cos(tm), math.sin(tm)
            q = [F.p(ca * a * 1.01 + d * -sa * .18, sa * b * 1.01 + d * ca * .18, z0 + zz) for d, zz in ((-1, h * .25), (1, h * .25), (1, h * .75), (-1, h * .75))]
            vs = [B.bm.verts.new(p_) for p_ in q]; B.bm.faces.new(vs); B.paint(vs, H('#3a4a5a'), .02)
    ovale(B, F, a, b, z0 + h, col)


def baratie(B, x, y, ang, rnd):
    """[C] le restaurant flottant ; rend l'altitude du sommet"""
    F = Frame(x, y, 0, ang)                                                    # v = axe proue-poupe
    for c, sc, zmax, col in ((F.p(0, 0, 1.5), (8.8, 4.6, 3.3), 1.56, COQUE[0]), (F.p(0, 8.0, 1.5), (2.0, 1.8, 1.6), 2.2, COQUE[2])):
        vs = C.bm_ico(B.bm, c, 1, 3 if sc[0] > 5 else 2, sc); B.paint(vs, col, .04)          # coque ronde sous le pont ; proue arrondie sans figure
        ca, sa = math.cos(-ang), math.sin(-ang)                                            # axe long de l'ovoïde le long de la coque (repère Blender)
        for v_ in vs:
            dx, dy = v_.co.x - c[0], v_.co.y - c[1]; v_.co.x, v_.co.y = c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca; v_.co.z = min(v_.co.z, zmax)
    ovale(B, F, 4.5, 8.6, 1.55, H('#b8925a'))                                   # pont
    for k in range(36):                                                        # bastingage
        t = k / 36 * 2 * math.pi; px, py = math.cos(t) * 4.45, math.sin(t) * 8.5
        box(B, F, px - .04, px + .04, py - .04, py + .04, 1.55, 2.0, COQUE[1], .03)
    etage(B, Frame(x, y, 0, ang + math.pi / 2), 6.6, 3.6, 1.55, 2.0, MUR[0])     # grande salle (pont inférieur) [C]
    ovale(B, Frame(x, y, 0, ang + math.pi / 2), 7.0, 3.95, 3.58, TOIT[0])
    etage(B, Frame(x, y, 0, ang + math.pi / 2), 4.2, 2.6, 3.6, 1.6, MUR[1])      # cuisine (pont du milieu) [C]
    ovale(B, Frame(x, y, 0, ang + math.pi / 2), 4.5, 2.85, 5.22, TOIT[1])
    for u, v in ((-1.2, -1.6), (1.2, -1.6), (0, -2.6)):                        # cheminées de cuisine [I]
        vs = C.bm_cyl(B.bm, F.p(u, v, 5.2), F.p(u, v, 6.6), .22, .2, 8); B.paint(vs, H('#8a8a90'), .03)
    G_ = Frame(x, y, 0, ang)
    box(B, G_, -1.5, 1.5, -1.0, 1.6, 5.2, 6.6, MUR[0], .03)                      # logements (pont supérieur) [C]
    for u in (-.8, 0, .8): window(B, G_, u, 1.6, 5.9, .22, .36)
    prism_x(B, G_, -1.6, 1.6, -1.1, 1.7, 6.6, .9, TOIT[0])
    tops = 0
    for v, h in ((4.2, 11.0), (-4.6, 9.5)):                                    # mâts ordinaires [C], voiles ferlées [I]
        vs = C.bm_cyl(B.bm, F.p(0, v, 1.6), F.p(0, v, h), .18, .12, 8); B.paint(vs, COQUE[1], .04)
        for zz in (h * .55, h * .82):
            vs = C.bm_cyl(B.bm, F.p(-2.4, v, zz), F.p(2.4, v, zz), .09, .09, 6); B.paint(vs, COQUE[1], .03)
            vs = C.bm_cyl(B.bm, F.p(-2.2, v, zz + .16), F.p(2.2, v, zz + .16), .2, .2, 8); B.paint(vs, VOILE, .03)
        tops = max(tops, h)
    for s in (-1, 1):                                                          # canons des flancs [C]
        for v in (-3.5, 0, 3.5):
            vs = C.bm_cyl(B.bm, F.p(s * 4.0, v, 1.3), F.p(s * 4.9, v, 1.4), .14, .12, 8); B.paint(vs, FER, .02)
    return tops


def annexe(B, x, y, ang, rnd, col):
    """[C] bateau annexe (ravitaillement, courses) ; [I] petit bateau à cabine"""
    F = Frame(x, y, 0, ang)
    vs = C.bm_ico(B.bm, F.p(0, 0, .1), 1, 2, (1.0, 2.4, .7)); B.paint(vs, COQUE[2], .04)
    box(B, F, -.6, .6, -.8, .6, .5, 1.3, MUR[1], .03); prism_x(B, F, -.7, .7, -.9, .7, 1.3, .4, col)
    vs = C.bm_cyl(B.bm, F.p(0, 1.2, .5), F.p(0, 1.2, 3.0), .06, .05, 6); B.paint(vs, COQUE[1], .03)


def ponton(B, a, b, z=.5):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    F = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z, ang - math.pi / 2)
    box(B, F, -L_ / 2, L_ / 2, -.45, .45, -.1, 0, H('#9a7a54'), .05)
    for k in range(int(L_ / 1.2) + 1):
        for s in (-1, 1): box(B, F, -L_ / 2 + k * 1.2 - .06, -L_ / 2 + k * 1.2 + .06, s * .42 - .06, s * .42 + .06, -1.2, .1, COQUE[1], .03)


def cabane(B, x, y, z0, ang, w, d, rnd):
    """[I] cabane de pêcheur sur pilotis bas, toit de palmes"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.3, .9, COQUE[rnd.randrange(3)], .06)
    prism_x(B, F, -w / 2 - .12, w / 2 + .12, -d / 2 - .12, d / 2 + .12, .9, d * .55, H('#c8a860'))
    box(B, F, -.15, .15, d / 2, d / 2 + .02, -.1, .55, H('#3a2a20'), .02)


def reserve(B, x, y, z0, ang, w, d, rnd):
    """[C] ravitaillement du restaurant ; [I] réserve de planches, tonneaux, caisses"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.3, 1.2, MUR[1], .04)
    prism_x(B, F, -w / 2 - .08, w / 2 + .08, -d / 2 - .08, d / 2 + .08, 1.2, d * .45, TOIT[1])
    for k in range(2):
        px, py = F.x + (w / 2 + .35) * F.t[0] + (k * .6 - .3) * F.f[0], F.y + (w / 2 + .35) * F.t[1] + (k * .6 - .3) * F.f[1]
        vs = C.bm_cyl(B.bm, G(px, py, z0 - .1), G(px, py, z0 + .5), .22, .22, 8); B.paint(vs, COQUE[2], .04)
