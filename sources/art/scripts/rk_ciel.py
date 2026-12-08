"""RISK OP — kit ÎLE CÉLESTE (Skypiea, île 23).
[C] masse de nuages fossilisés ; infrastructure faite de nuages ; Upper Yard aux arbres géants ; haricot géant Giant Jack qui perce
les ruines de Shandora ; cloche d'or sur un nuage voisin ; autel sacrificiel ; route lactée ; village shandia de tipis et de mâts
totems ; Porte du Ciel (One Piece Wiki, « Shandian Village » ; Sportskeeda, « Cloud End », consultés le 06/12/2026).
[C?] maisons rondes en nuage de l'île des Anges. [I] toutes les formes, couleurs et proportions.
Aucun personnage, aucun animal géant identifiable, aucun navire, aucune copie de décor officiel.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math, random
import rk_common as C
from rk_port import Frame, box, quad, prism_x
from rk_retrofutur import torus, revolve, coupole

H = C.hexc
G = C.g2b
NUAGE = [H('#ffffff'), H('#f2f6fa'), H('#dde6f0')]
PIERRE = [H('#c8b08a'), H('#b89c78'), H('#d8c4a0'), H('#a88c68')]
OR, VERT = H('#f0c030'), [H('#4a9a3a'), H('#5aac44'), H('#3a8a34'), H('#6ab84c')]


def boule_nuage(B, x, y, z, r, rnd, k=.65):
    vs = C.bm_ico(B.bm, G(x, y, z), r, 2, (1, 1, k), .15, rnd.random() * 9)
    B.paint(vs, lambda co: C.mix(NUAGE[2], NUAGE[0], max(0, min(1, (co.z - z + r * .5) / r))), .02)


def bourrelet(B, pts, z, rnd, s=.9):
    """bourrelet de nuage le long d'un contour"""
    for x, y in pts: boule_nuage(B, x, y, z, s * (.8 + .5 * rnd.random()), rnd)


def haricot(T, x, y, z0, h, rnd):
    """[C : Giant Jack, haricot géant] tiges torsadées qui montent en spirale, grandes feuilles ; renvoie le sommet"""
    Bt, Bf = T; top = None
    for s in range(3):
        pts = []
        for k in range(60):
            t = k / 59; a = s * 2.1 + t * 7.0; rr = 1.1 - .5 * t
            pts.append(G(x + math.cos(a) * rr, y + math.sin(a) * rr, z0 - .5 + t * h))
        vs = C.bm_tube(Bt.bm, pts, lambda t: 1.0 - .55 * t, 8); Bt.paint(vs, lambda co: C.mix(H('#3a7a2a'), H('#6aa842'), .5 + .5 * math.sin(co.z * .7)), .04)
        top = pts[-1]
    for k in range(22):
        t = .15 + .8 * k / 22; a = k * 2.4; z = z0 + t * h; rr = 1.3 - .5 * t
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr; L_ = 2.6 - 1.2 * t
        tip = G(px + math.cos(a) * L_, py + math.sin(a) * L_, z + .4); mid = G(px + math.cos(a) * L_ * .5, py + math.sin(a) * L_ * .5, z + .6)
        sx, sy = -math.sin(a) * L_ * .35, math.cos(a) * L_ * .35
        vs = [Bf.bm.verts.new(G(px, py, z)), Bf.bm.verts.new(mid + G(sx, sy, 0) - G(0, 0, 0)), Bf.bm.verts.new(tip), Bf.bm.verts.new(mid - (G(sx, sy, 0) - G(0, 0, 0)))]
        Bf.bm.faces.new(vs); Bf.paint(vs, VERT[k % 4], .04)
    return z0 + h


def cloche(T, x, y, z, rnd):
    """[C : cloche d'or sur un nuage] nuage-socle, cloche dorée, joug"""
    Bn, Bo = T
    for k in range(9):
        a = k / 9 * 2 * math.pi; boule_nuage(Bn, x + math.cos(a) * 2.0, y + math.sin(a) * 2.0, z, 1.4, random.Random(k))
    boule_nuage(Bn, x, y, z + .2, 2.2, random.Random(9))
    revolve(Bo, x, y, [(1.3, z + 1.2), (1.2, z + 1.6), (.9, z + 2.6), (.7, z + 3.4), (.5, z + 3.7), (0, z + 3.8)], OR, 18, True, True)
    torus(Bo, x, y, z + 1.3, 1.3, .1, H('#d8a020'), 24, 5)
    for s in (-1, 1): vs = C.bm_cyl(Bo.bm, G(x + s * 1.6, y, z + .8), G(x + s * 1.6, y, z + 4.4), .14, .12, 6); Bo.paint(vs, H('#b08040'), .02)
    vs = C.bm_cyl(Bo.bm, G(x - 1.8, y, z + 4.3), G(x + 1.8, y, z + 4.3), .16, .16, 6); Bo.paint(vs, H('#b08040'), .02)
    return z + 4.5


def ruine(B, x, y, z0, ang, w, rnd):
    """[C : ruines de l'ancienne cité de Shandora] socle à gradins, pans de murs ébréchés, colonnes rondes, ornement en spirale [I]"""
    F = Frame(x, y, z0, ang); c = PIERRE[rnd.randrange(4)]
    for k in range(2): box(B, F, -w / 2 + k * .2, w / 2 - k * .2, -w / 2 + k * .2, w / 2 - k * .2, -.4 + k * .3, -.1 + k * .3, C.mix(c, (0, 0, 0, 1), .1), .04)
    h = .9 + 1.6 * rnd.random()
    box(B, F, -w / 2 + .3, w / 2 - .3, w / 2 - .5, w / 2 - .3, .2, h, c, .06)
    box(B, F, -w / 2 + .3, -w / 2 + .5, -w / 2 + .3, w / 2 - .3, .2, h * (.4 + .5 * rnd.random()), c, .06)
    for u in (-w / 4, w / 4):
        p = F.p(u, -w / 4, 0); revolve(B, p.x, -p.y, [(.15, z0 + .2), (.15, z0 + .2 + h * rnd.random())], PIERRE[2], 8)
    pts = [F.p(math.cos(t) * .28 * (1 - t / 13), w / 2 - .28, h * .6 + math.sin(t) * .28 * (1 - t / 13)) for t in [k * .5 for k in range(26)]]
    vs = C.bm_tube(B.bm, pts, lambda t: .04, 4); B.paint(vs, OR, .02)


def autel(B, x, y, z0, rnd):
    """[C : autel sacrificiel] plateforme de pierre à gradins sur un tronc, escalier [forme I]"""
    revolve(B, x, y, [(1.6, z0 - .3), (1.4, z0 + 2.4), (1.6, z0 + 2.6)], H('#7a5a3a'), 12)
    F = Frame(x, y, z0 + 2.6, math.pi / 2)
    for k in range(3): box(B, F, -2.0 + k * .4, 2.0 - k * .4, -2.0 + k * .4, 2.0 - k * .4, k * .3, k * .3 + .3, PIERRE[k % 4], .03)
    for k in range(6): box(B, F, -.5, .5, 2.0 + k * .35, 2.35 + k * .35, -k * .45 - .45, -k * .45, PIERRE[1], .02)


def maison_nuage(B, x, y, z0, ang, s, etages, rnd):
    """[C? maison ronde en nuage] corps cylindrique blanc, coupole, porte et fenêtres rondes bleues, petite terrasse"""
    F = Frame(x, y, z0, ang); r = s * .75; he = .7 * etages
    revolve(B, x, y, [(r, z0 - .4), (r, z0 + he)], NUAGE[1], 14)
    coupole(B, x, y, z0 + he, r * 1.02, NUAGE[0], 14, 4, .8)
    for k in range(etages):
        for a in (-.6, .6):
            Fw = Frame(x + math.cos(ang + a) * (r + .01), y + math.sin(ang + a) * (r + .01), z0, ang + a)
            vs = [B.bm.verts.new(Fw.p(math.cos(t) * .12, 0, k * .7 + .4 + math.sin(t) * .12)) for t in [i / 8 * 2 * math.pi for i in range(8)]]; B.bm.faces.new(vs); B.paint(vs, H('#5aa0d8'), .02)
    Fd = Frame(x + math.cos(ang) * (r + .01), y + math.sin(ang) * (r + .01), z0, ang)
    quad(B, Fd, [(-.14, 0, 0), (.14, 0, 0), (.14, 0, .42), (0, 0, .52), (-.14, 0, .42)], H('#e0a040'), .02)
    if rnd.random() < .5: torus(B, x, y, z0 + he + r * .8 + .05, .12, .05, H('#f0c030'), 8, 4)


def tipi(B, x, y, z0, ang, s, rnd):
    """[C : habitations en forme de tipi] cône de toile, perches, bande peinte [motif I]"""
    r = s * .8; h = s * 2.2
    revolve(B, x, y, [(r, z0 - .2), (0, z0 + h)], lambda co: H('#c8784a') if abs(co.z - z0 - h * .35) < .12 else H('#e8d4b0'), 10, False)
    for k in range(5):
        a = k / 5 * 2 * math.pi; vs = C.bm_cyl(B.bm, G(x, y, z0 + h * .85), G(x + math.cos(a) * r * .1, y + math.sin(a) * r * .1, z0 + h + .4), .03, .02, 3, False); B.paint(vs, H('#6a4a30'), .02)
    F = Frame(x + math.cos(ang) * r * .6, y + math.sin(ang) * r * .6, z0, ang); quad(B, F, [(-.15, .02, 0), (.15, .02, 0), (0, .02, .55)], H('#5a3a24'), .02)


def totem(B, x, y, z0, rnd):
    """[C : mâts totems le long des routes] mât sculpté de blocs peints, ailes [motifs I]"""
    cols = [H('#c8402a'), H('#2a6aa8'), H('#e8b030'), H('#3a8a4a')]
    for k in range(4):
        F = Frame(x, y, z0 + k * .32, math.pi / 2); box(B, F, -.13, .13, -.13, .13, 0, .32, cols[k % 4], .03)
        quad(B, F, [(-.07, .14, .17), (.07, .14, .17), (.07, .14, .24), (-.07, .14, .24)], H('#1a1a1a'), .02)
    F = Frame(x, y, z0 + 1.18, math.pi / 2); quad(B, F, [(-.45, .0, .06), (.45, .0, .06), (.28, .0, .18), (-.28, .0, .18)], cols[2], .02)


def porte_ciel(B, x, y, z0, ang, rnd):
    """[C : Porte du Ciel] arche faite de nuages, piliers, petite guérite, panneau vierge [forme I]"""
    F = Frame(x, y, z0, ang)
    for s in (-1, 1):
        for k in range(6): boule_nuage(B, *(lambda p: (p.x, -p.y))(F.p(s * 2.4, 0, 0)), z0 + k * .8, 1.0, random.Random(k * 7 + s))
    for k in range(9):
        a = k / 8 * math.pi; p = F.p(-math.cos(a) * 2.4, 0, 0); boule_nuage(B, p.x, -p.y, z0 + 4.4 + math.sin(a) * 1.6, .9, random.Random(k))
    box(B, F, 2.8, 4.0, -.6, .6, -.2, 1.2, H('#f6f0e0'), .03); prism_x(B, F, 2.7, 4.1, -.7, .7, 1.2, .5, H('#d8503a'))
    quad(B, F, [(-1.0, .3, 6.0), (1.0, .3, 6.0), (1.0, .3, 6.8), (-1.0, .3, 6.8)], H('#f0e8d0'), .02)


def arbre_geant(B, x, y, z, s, rnd):
    """[C : arbres géants de l'Upper Yard] grand tronc, couronne en étages"""
    vs = C.bm_cyl(B.bm, G(x, y, z - .3), G(x, y, z + 3.2 * s), .32 * s, .2 * s, 7); B.paint(vs, H('#6a4a30'), .04)
    for k in range(3):
        g = VERT[rnd.randrange(4)]
        vs = C.bm_ico(B.bm, G(x + rnd.uniform(-.3, .3) * s, y + rnd.uniform(-.3, .3) * s, z + (2.6 + k * .8) * s), (1.2 - k * .25) * s, 1, (1, 1, .6), .14, rnd.random() * 9)
        B.paint(vs, lambda co, g=g: C.mix(C.mix(g, (0, .05, .02, 1), .3), g, .6), .05)


def palmier(B, x, y, z, s, rnd):
    vs = C.bm_tube(B.bm, [G(x, y, z - .2), G(x + .15 * s, y, z + 1.0 * s), G(x + .3 * s, y, z + 1.9 * s)], lambda t: .08 * s, 5); B.paint(vs, H('#9a7a54'), .03)
    for k in range(6):
        a = k / 6 * 2 * math.pi; tip = G(x + .3 * s + math.cos(a) * 1.0 * s, y + math.sin(a) * 1.0 * s, z + 1.5 * s)
        vs = C.bm_tube(B.bm, [G(x + .3 * s, y, z + 1.95 * s), tip], lambda t: .16 * s * (1 - t) + .02, 3); B.paint(vs, H('#4a9a3a'), .04)
