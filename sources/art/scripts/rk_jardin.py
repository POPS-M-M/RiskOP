"""RISK OP — kit JUNGLE PRÉHISTORIQUE (Little Garden, île 40).
[C] camps des géants au pied des Sea Mountains (réserves de nourriture) ; crânes de rois des mers ; maison de cire de Mr. 3 ; volcan
horaire et autres volcans (Sportskeeda Wiki, « Little Garden in One Piece », consulté le 06/12/2026).
[I] formes et couleurs : huttes de troncs et de palmes à l'échelle des géants, tonneaux géants, crânes allongés blanchis, maison de
cire blanche aux arêtes fondues, cercle de pierres du duel, panaches de fumée.
Aucun personnage, animal vivant, arme de géant, emblème ni inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, prism_x

H = C.hexc
G = C.g2b
BOIS = [H('#7a5636'), H('#6a4a2e'), H('#8a6440')]
PALME = [H('#7a8a3a'), H('#6a7a30'), H('#8a9a48')]
OS = [H('#ece4d0'), H('#ddd2b8'), H('#c8bca0')]
CIRE = [H('#f6f4ee'), H('#ebe8de'), H('#dcd8cc')]
PIERRE = [H('#8a847a'), H('#7a746a'), H('#9a948a')]


def _pt(F, u, v): return (F.x + u * F.t[0] + v * F.f[0], F.y + u * F.t[1] + v * F.f[1])


def hutte_geant(B, x, y, z0, ang, w, d, rnd):
    """[C] camp d'un géant ; [I] hutte de troncs entiers et de palmes, foyer de pierres, grand tonneau"""
    F = Frame(x, y, z0, ang)
    for su in (-1, 1):
        for sv in (-1, 1):
            vs = C.bm_cyl(B.bm, F.p(su * w / 2, sv * d / 2, -.3), F.p(su * w / 2 * .9, sv * d / 2 * .9, 3.2), .22, .18, 6); B.paint(vs, BOIS[rnd.randrange(3)], .05)
    box(B, F, -w / 2, w / 2, -d / 2, -d / 2 + .3, -.3, 2.4, BOIS[1], .06)
    for s in (-1, 1): box(B, F, s * w / 2 - .15, s * w / 2 + .15, -d / 2, d / 2 * .4, -.3, 2.4, BOIS[2], .06)
    prism_x(B, F, -w / 2 - .5, w / 2 + .5, -d / 2 - .6, d / 2 + .6, 3.0, 1.9, PALME[0])
    fx, fy = _pt(F, 0, d / 2 + 2.0)
    for k in range(8):
        a = k / 8 * 2 * math.pi; vs = C.bm_ico(B.bm, G(fx + math.cos(a) * .9, fy + math.sin(a) * .9, z0 + .15), .25, 1); B.paint(vs, PIERRE[k % 3], .04)
    for k in range(3):
        a = k * 2.1; vs = C.bm_cyl(B.bm, G(fx + math.cos(a) * .6, fy + math.sin(a) * .6, z0), G(fx - math.cos(a) * .3, fy - math.sin(a) * .3, z0 + .5), .09, .09, 5); B.paint(vs, BOIS[0], .04)
    vs = C.bm_ico(B.bm, G(fx, fy, z0 + .3), .35, 1, (1, 1, 1.4)); B.paint(vs, H('#f0902a'), .1)
    tonneau(B, *_pt(F, w / 2 + 1.2, -d / 4), z0, 1.0, rnd)


def tonneau(B, x, y, z0, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .2), G(x, y, z0 + 1.0 * s), .55 * s, .55 * s, 10); B.paint(vs, BOIS[2], .05)
    for zz in (.15, .75):
        vs = C.bm_cyl(B.bm, G(x, y, z0 + zz * s), G(x, y, z0 + (zz + .08) * s), .58 * s, .58 * s, 10); B.paint(vs, H('#4a4440'), .02)


def reserve(B, x, y, z0, ang, w, d, rnd):
    """[C] réserve de nourriture d'un géant ; [I] tonneaux géants, caisses, tas de fruits"""
    F = Frame(x, y, z0, ang)
    tonneau(B, *_pt(F, -w / 4, 0), z0, .8, rnd); tonneau(B, *_pt(F, w / 4, .2), z0, .7, rnd)
    box(B, F, -w / 2, -w / 2 + .6, -d / 2, -d / 2 + .6, -.2, .6, BOIS[1], .05)
    for k in range(5):
        vs = C.bm_ico(B.bm, G(*_pt(F, rnd.uniform(-.4, .4), d / 2 - .2), z0 + .15 + .1 * k), .2, 1); B.paint(vs, rnd.choice((H('#d8402a'), H('#e8a030'), H('#6aa040'))), .05)


def abri(B, x, y, z0, ang, w, d, rnd):
    """[I] abri de branchages appuyé sur deux perches"""
    F = Frame(x, y, z0, ang)
    for s in (-1, 1):
        vs = C.bm_cyl(B.bm, F.p(s * w / 2, d / 2, -.2), F.p(s * w / 2, d / 2, 1.0), .05, .05, 4); B.paint(vs, BOIS[0], .04)
    vs = [B.bm.verts.new(F.p(*p)) for p in ((-w / 2 - .1, -d / 2, 0), (w / 2 + .1, -d / 2, 0), (w / 2 + .1, d / 2 + .1, 1.05), (-w / 2 - .1, d / 2 + .1, 1.05))]
    B.bm.faces.new(vs); B.paint(vs, PALME[rnd.randrange(3)], .06)


def maison_cire(B, x, y, z0, ang, w, d, rnd):
    """[C] maison de cire ; [I] corps blanc lisse, toit bombé fondu, coulures, fenêtres sombres"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 2.0, CIRE[0], .02)
    vs = C.bm_ico(B.bm, G(x, y, z0 + 2.0), 1, 2, (w * .62, d * .62, .9)); B.paint(vs, CIRE[1], .02)
    for k in range(9):
        u = -w / 2 + .15 + k * (w - .3) / 8; L_ = .3 + .5 * rnd.random()
        box(B, F, u - .08, u + .08, d / 2, d / 2 + .06, 2.0 - L_, 2.05, CIRE[2], .02)
    for u in (-w / 3, w / 3): box(B, F, u - .2, u + .2, d / 2, d / 2 + .02, .7, 1.3, H('#5a5a64'), .02)
    box(B, F, -.3, .3, d / 2, d / 2 + .02, -.1, 1.0, H('#7a7480'), .02)
    for su in (-1, 1):                                                   # piliers de cire [I]
        vs = C.bm_cyl(B.bm, F.p(su * (w / 2 + .5), d / 2 + .5, -.3), F.p(su * (w / 2 + .5), d / 2 + .5, 2.6), .22, .16, 8); B.paint(vs, CIRE[0], .02)


def crane(B, x, y, z0, ang, s, rnd):
    """[C] crâne de roi des mers ; [I] boîte crânienne allongée blanchie, orbites sombres, mâchoire ouverte, dents"""
    F = Frame(x, y, z0, ang)
    vs = C.bm_ico(B.bm, F.p(0, 0, .9 * s), 1, 2, (1.4 * s, 2.6 * s, 1.0 * s)); B.paint(vs, OS[0], .04)            # boîte crânienne
    vs = C.bm_ico(B.bm, F.p(0, 2.6 * s, .55 * s), 1, 1, (1.0 * s, 1.6 * s, .55 * s)); B.paint(vs, OS[1], .04)     # museau
    vs = C.bm_ico(B.bm, F.p(0, 2.2 * s, -.05 * s), 1, 1, (.9 * s, 1.8 * s, .3 * s)); B.paint(vs, OS[2], .04)      # mâchoire
    for su in (-1, 1):
        vs = C.bm_ico(B.bm, F.p(su * .95 * s, 1.0 * s, 1.15 * s), .42 * s, 1); B.paint(vs, H('#3a3430'), .03)     # orbites
    for k in range(6):
        for su in (-1, 1):
            vs = C.bm_cyl(B.bm, F.p(su * .6 * s, (1.8 + k * .35) * s, .3 * s), F.p(su * .6 * s, (1.8 + k * .35) * s, .05 * s), .09 * s, .01, 4); B.paint(vs, OS[0], .03)


def arene(B, cx, cy, r, zg, rnd):
    """[C] duel quotidien des géants ; [I] cercle de grandes pierres dressées autour de la clairière"""
    n = 14
    for k in range(n):
        a = k / n * 2 * math.pi; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        F = Frame(x, y, zg(x, y), a, roll=rnd.uniform(-.06, .06))
        box(B, F, -.35, .35, -.25, .25, -.4, 1.6 + .8 * rnd.random(), PIERRE[k % 3], .06)


def fumee(B, x, y, z, rnd, n=5):
    """[C] volcan en éruption ; [I] panache de fumée grise"""
    for k in range(n):
        for j in range(3):
            a = j * 2.1 + k; vs = C.bm_ico(B.bm, G(x + math.cos(a) * (.3 + .15 * k) + k * .35, y + math.sin(a) * (.3 + .15 * k), z + .8 + k * 1.1), .45 + k * .14, 1, (1, 1, .8)); B.paint(vs, C.mix(H('#8a8682'), H('#d8d4cc'), k / n), .05)
