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


# ---------------------------------------------------------------------------------------------------------------------------
# Baratie fidèle (refonte du 08/12/2026, à la demande de l'utilisateur : « pas fidèle à One Piece ») : restaurant-navire en forme
# de poisson. [C] tête de poisson en proue (détachable), ailerons repliés sur les flancs, canons, grande salle / cuisine /
# logements sur quatre niveaux, mâts ordinaires (Sportskeeda Wiki, « Baratie in One Piece ») ; [C?] de mémoire de l'anime :
# tête de poisson ronde aux grands yeux et à la bouche ouverte, grande bâtisse claire à baies, deux mâts à voiles blanches.
# [I] proportions, couleurs exactes, lanternes. Aucune inscription (pas d'enseigne), aucun emblème, aucun personnage.
TETE = [H('#e0a04a'), H('#c8823a'), H('#f2c27a')]        # [C?] tête de poisson ocre-orangé
AILE = [H('#d0603a'), H('#b84a2e')]                      # [I] ailerons rouge-orangé
OEIL = [H('#fbfbf4'), H('#1c1c22')]
TOIT2 = [H('#3f8a6a'), H('#2f7058'), H('#c94a3a')]


def ell(B, F, u, v, z, su, sv, sz, col, sub=2, var=.04, zmin=None):
    """ellipsoïde orienté dans le repère F (u travers, v long, z haut)"""
    vs = C.bm_ico(B.bm, (0, 0, 0), 1, sub)
    for p in vs:
        x, y, zz = p.co.x, p.co.y, p.co.z
        q = F.p(u + x * su, v + y * sv, z + zz * sz)
        p.co.x, p.co.y, p.co.z = q[0], q[1], q[2] if zmin is None else max(q[2], F.z0 + zmin)
    B.paint(vs, col, var); return vs


def aileron(B, F, s, v0, v1, z0, larg, col, deploye=False):
    """[C] aileron du flanc : replié contre la coque (niveaux 1 à 3), déployé en plate-forme au niveau 4 [C?]"""
    n = 6
    for k in range(n):
        a0, a1 = k / n, (k + 1) / n
        va, vb = v0 + (v1 - v0) * a0, v0 + (v1 - v0) * a1
        wa, wb = larg * math.sin(math.pi * (a0 * .85 + .1)), larg * math.sin(math.pi * (a1 * .85 + .1))
        if deploye:
            pts = [(s * 4.3, va, z0), (s * (4.3 + wa), va, z0 - .05), (s * (4.3 + wb), vb, z0 - .05), (s * 4.3, vb, z0)]
        else:
            pts = [(s * 4.35, va, z0), (s * (4.35 + wa * .25), va, z0 - wa * .9), (s * (4.35 + wb * .25), vb, z0 - wb * .9), (s * 4.35, vb, z0)]
        vs = [B.bm.verts.new(F.p(*q)) for q in pts]; B.bm.faces.new(vs); B.paint(vs, col[k % 2], .03)
        for r in (.33, .66):                                                   # nervures
            q0 = (s * 4.32, va + (vb - va) * .5, z0)
            if deploye: q1 = (s * (4.3 + (wa + wb) / 2 * r * 1.4), va + (vb - va) * .5, z0 + .01)
            else: q1 = (s * (4.36 + (wa + wb) / 2 * .25 * r), va + (vb - va) * .5, z0 - (wa + wb) / 2 * .9 * r)
    return


def baratie_poisson(B, x, y, ang, rnd, niveau_fin=None):
    """[C] le restaurant flottant en forme de poisson ; B : lots par niveau {1..4} ; rend l'altitude du sommet"""
    F = Frame(x, y, 0, ang)                                                    # v = axe poupe → proue (proue en +v)
    b1 = B[1]
    # coque : ventre de poisson, fond rond [C], bordé de bois ; ligne de flottaison sombre
    ell(b1, F, 0, -.6, 1.1, 4.4, 9.4, 2.2, COQUE[0], 3, zmin=-.4)
    ell(b1, F, 0, -.6, .2, 4.0, 8.8, 1.0, H('#4a3426'), 2, zmin=-.4)
    for zz in (.75, 1.25):                                                     # préceintes
        n = 40
        for k in range(n):
            t0, t1 = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi
            sq = lambda t: (math.cos(t) * 4.5 * (1 - (zz - 1.1) ** 2 / 4.8) ** .5, -.6 + math.sin(t) * 9.5 * (1 - (zz - 1.1) ** 2 / 4.8) ** .5)
            (u0, v0), (u1, v1) = sq(t0), sq(t1)
            vs = [b1.bm.verts.new(F.p(u0, v0, zz)), b1.bm.verts.new(F.p(u1, v1, zz)), b1.bm.verts.new(F.p(u1, v1, zz + .12)), b1.bm.verts.new(F.p(u0, v0, zz + .12))]
            b1.bm.faces.new(vs); b1.paint(vs, COQUE[1], .02)
    ovale(b1, F, 4.0, 8.4, 1.95, H('#c49a62'))                                  # pont, bord à bord
    for k in range(44):                                                        # bastingage
        t = k / 44 * 2 * math.pi; px, py = math.cos(t) * 3.95, -.6 + math.sin(t) * 8.3
        if py > 6.4: continue                                                  # la tête de poisson ferme la proue
        box(b1, F, px - .05, px + .05, py - .05, py + .05, 1.95, 2.45, COQUE[1], .03)
    # tête de poisson en proue [C] : ronde, grands yeux, bouche ouverte [C?]
    ell(b1, F, 0, 8.0, 2.0, 3.3, 3.6, 2.6, TETE[0], 3)
    ell(b1, F, 0, 9.6, 1.45, 2.2, 1.9, 1.35, TETE[2], 2)                       # museau
    ell(b1, F, 0, 10.9, 1.35, 1.55, .9, .75, H('#5a1e1e'), 2)                  # bouche ouverte
    ell(b1, F, 0, 10.75, 2.05, 1.75, .8, .32, TETE[1], 2)                      # lèvre haute
    ell(b1, F, 0, 10.75, .68, 1.65, .8, .3, TETE[1], 2)                        # lèvre basse
    for s in (-1, 1):
        ell(b1, F, s * 2.55, 8.9, 3.0, .55, 1.05, 1.05, OEIL[0], 2, .01)        # grands yeux
        ell(b1, F, s * 3.0, 9.25, 3.05, .22, .5, .55, OEIL[1], 2, .01)
        ell(b1, F, s * 3.12, 9.45, 3.35, .08, .16, .16, OEIL[0], 1, .0)        # reflet
        for kk in range(3):                                                    # ouïes
            ell(b1, F, s * (3.1 - kk * .05), 6.6 - kk * .45, 1.9, .12, .18, 1.25 - kk * .2, TETE[1], 1, .02)
    vs = [b1.bm.verts.new(F.p(*q)) for q in ((0, 6.0, 4.4), (0, 8.8, 4.3), (0, 7.0, 5.6))]; b1.bm.faces.new(vs); b1.paint(vs, AILE[0], .02)   # nageoire de crâne [I]
    # ailerons des flancs [C] : repliés ; déployés en plate-forme au niveau 4 [C?]
    for s in (-1, 1):
        aileron(b1, F, s, -5.5, 2.5, 1.2, 2.6, AILE)
        if niveau_fin: aileron(B[niveau_fin], F, s, -5.0, 2.0, 1.9, 4.2, [H('#c49a62'), H('#b48a52')], True)
    # poupe : château arrière arrondi [I]
    ell(b1, F, 0, -8.6, 2.3, 3.2, 1.8, 1.5, COQUE[2], 2)
    box(b1, F, -2.4, 2.4, -9.6, -7.6, 2.0, 3.9, COQUE[2], .03)
    for u in (-1.4, 0, 1.4): window(b1, F, u, -9.6, 3.0, .35, .5)
    # grande salle (pont inférieur) [C] : large, grandes baies cintrées
    R = Frame(x, y, 0, ang + math.pi / 2)
    etage(b1, R, 6.2, 3.45, 1.95, 2.5, MUR[0], 28)
    ovale(b1, R, 6.65, 3.85, 4.45, TOIT2[2]); ovale(b1, R, 6.4, 3.65, 4.55, MUR[1])   # corniche rouge, terrasse
    for k in range(32):                                                        # garde-corps de la terrasse
        t = k / 32 * 2 * math.pi; box(b1, R, math.cos(t) * 6.3 - .04, math.cos(t) * 6.3 + .04, math.sin(t) * 3.55 - .04, math.sin(t) * 3.55 + .04, 4.55, 5.0, MUR[0], .02)
    # cuisine (pont du milieu) [C] : volume plus étroit, cheminées
    etage(b1, R, 4.1, 2.55, 4.55, 2.0, MUR[1], 22)
    ovale(b1, R, 4.45, 2.85, 6.55, TOIT2[0])
    vs = C.bm_ico(b1.bm, F.p(0, -.2, 6.5), 1, 2, (2.6, 3.9, 1.1)); b1.paint(vs, TOIT2[0], .03)   # toit bombé
    for u, v in ((-1.4, -2.0), (1.4, -2.0)):
        vs = C.bm_cyl(b1.bm, F.p(u, v, 6.4), F.p(u, v, 8.2), .28, .24, 10); b1.paint(vs, H('#e8e0d0'), .02)
        vs = C.bm_cyl(b1.bm, F.p(u, v, 8.2), F.p(u, v, 8.5), .36, .36, 10); b1.paint(vs, H('#5a5a60'), .02)
    # logements des cuisiniers (pont supérieur) [C] : petite maison sur le toit
    G_ = Frame(x, y, 0, ang)
    box(b1, G_, -1.4, 1.4, .4, 2.8, 7.2, 8.6, MUR[0], .03)
    for u in (-.7, .7): window(b1, G_, u, 2.8, 7.9, .3, .45)
    prism_x(b1, G_, -1.6, 1.6, .2, 3.0, 8.6, 1.0, TOIT2[2])
    # mâts ordinaires [C], voiles blanches gonflées [C?]
    tops = 0
    for v, h, w in ((4.6, 14.0, 2.9), (-5.4, 12.2, 2.5)):
        vs = C.bm_cyl(b1.bm, F.p(0, v, 1.9), F.p(0, v, h), .22, .13, 10); b1.paint(vs, COQUE[1], .04)
        for zz, ww in ((h * .58, w), (h * .82, w * .8)):
            vs = C.bm_cyl(b1.bm, F.p(-ww, v, zz), F.p(ww, v, zz), .08, .08, 6); b1.paint(vs, COQUE[1], .03)
            hh = h * .2; n = 6
            for k in range(n):                                                 # voile carrée bombée vers l'avant
                a0, a1 = k / n, (k + 1) / n
                c0, c1 = math.sin(math.pi * a0) * .7, math.sin(math.pi * a1) * .7
                q = [(-ww * .95, v + .1, zz - hh * a0), (ww * .95, v + .1, zz - hh * a0), (ww * .95, v + .1 + c1 * .3, zz - hh * a1), (-ww * .95, v + .1 + c1 * .3, zz - hh * a1)]
                q = [(qq[0], qq[1] + (c0 if j < 2 else c1) * (1 - abs(qq[0]) / ww * .5), qq[2]) for j, qq in enumerate(q)]
                vs = [b1.bm.verts.new(F.p(*qq)) for qq in q]; b1.bm.faces.new(vs); b1.paint(vs, VOILE, .02)
        vs = [b1.bm.verts.new(F.p(*q)) for q in ((0, v, h), (0, v - 2.2, h - .3), (0, v, h - .6))]; b1.bm.faces.new(vs); b1.paint(vs, H('#d84a3a'), .02)   # flamme unie [I]
        tops = max(tops, h)
    # canons des flancs [C]
    for s in (-1, 1):
        for v in (-4.0, -1.2, 1.6):
            vs = C.bm_cyl(b1.bm, F.p(s * 4.2, v, 1.55), F.p(s * 5.0, v, 1.62), .17, .14, 8); b1.paint(vs, FER, .02)
    # lanternes [I]
    for v in (-6.5, -2.0, 2.5, 6.0):
        for s in (-1, 1):
            vs = C.bm_ico(b1.bm, F.p(s * 3.7, v, 2.75), .16, 1); b1.paint(vs, H('#ffd27a'), .01)
    return tops
