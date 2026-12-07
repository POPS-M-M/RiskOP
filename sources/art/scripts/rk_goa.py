"""RISK OP — kit ROYAUME DE GOA (Île de Dawn, île 26).
[C] royaume de Goa, terres agricoles ; capitale entourée de montagnes vertes ; mont Colubo ; Gray Terminal, décharge
(Sportskeeda Wiki « Dawn Island in One Piece », consulté le 06/12/2026).
[C?] Haute Ville noble autour du château, ville basse, mur entre la ville et la décharge, moulin à vent du village de Fuchsia,
cabane de montagne (de mémoire). [I] toutes les formes, couleurs et proportions ; cabane perchée générique.
Aucun personnage, aucun emblème, aucune inscription, aucun navire identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip, maison as maison_port, MURS, TOITS
from rk_retrofutur import torus, revolve

H = C.hexc
G = C.g2b
PIERRE, PIERRE2, BLANC, BLEU, BOIS = H('#d8d0bc'), H('#b8ae98'), H('#f2eee4'), H('#3a5a9a'), H('#8a6040')


def chateau(B, cx, cy, z0, rnd):
    """[C? château de la Haute Ville] socle à gradins, corps de logis, donjon central, quatre tours rondes à toits coniques bleus"""
    F = Frame(cx, cy, z0, math.pi / 2)
    box(B, F, -3.0, 3.0, -2.6, 2.6, -.5, .6, PIERRE2, .03)
    box(B, F, -2.4, 2.4, -2.0, 2.0, .6, 3.4, BLANC, .03)
    for u in [-1.8 + k * .6 for k in range(7)]:
        for z in (1.2, 2.3): quad(B, F, [(u - .12, 2.01, z), (u + .12, 2.01, z), (u + .12, 2.01, z + .6), (u - .12, 2.01, z + .6)], H('#3a4a6a'), .02)
    quad(B, F, [(-.4, 2.01, .6), (.4, 2.01, .6), (.4, 2.01, 1.5), (0, 2.01, 1.8), (-.4, 2.01, 1.5)], H('#5a3a2a'), .02)
    hip(B, F, -2.6, 2.6, -2.2, 2.2, 3.4, 1.2, BLEU)
    revolve(B, cx, cy, [(1.2, z0 + 3.4), (1.2, z0 + 7.2)], BLANC, 16, False)
    revolve(B, cx, cy, [(1.45, z0 + 7.2), (0, z0 + 9.6)], BLEU, 16)
    for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p = F.p(su * 2.4, sv * 2.0, 0); tx, ty = p.x, -p.y
        revolve(B, tx, ty, [(.75, z0 + .2), (.75, z0 + 5.0)], BLANC, 12, False)
        revolve(B, tx, ty, [(.95, z0 + 5.0), (0, z0 + 6.8)], BLEU, 12)
    return z0 + 9.6


def mur(B, cx, cy, r, zg, h, ok, rnd):
    """[C? mur de la capitale] courtine crénelée en anneau, tours carrées, porte sud"""
    n = int(2 * math.pi * r / .9)
    for k in range(n):
        a = (k + .5) / n * 2 * math.pi; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        if not ok(x, y): continue
        z = zg(x, y); F = Frame(x, y, z, a)
        box(B, F, -.48, .48, -.3, .3, -.8, h, PIERRE, .03)
        if k % 2 == 0: box(B, F, -.2, .2, -.32, .32, h, h + .35, PIERRE, .02)
        if k % 9 == 0: box(B, F, -.7, .7, -.55, .55, -.8, h + 1.4, PIERRE2, .03); hip(B, F, -.8, .8, -.65, .65, h + 1.4, .7, BLEU)


def basse(B, x, y, z0, ang, w, d, etages, rnd):
    """[C? ville basse] maisons serrées de bois et d'enduit fané, toits bruns"""
    mur_ = [H('#c8b49a'), H('#b8a088'), H('#d0c0a4'), H('#a89078')][rnd.randrange(4)]
    maison_port(B, x, y, z0, ang, w, d, etages, 'pignon', mur_, [H('#7a5a44'), H('#6a5a50'), H('#8a4a34')][rnd.randrange(3)], rnd, hfloor=.8, cheminee=rnd.random() < .4)


def noble(B, x, y, z0, ang, w, d, etages, rnd):
    """[C? Haute Ville] demeures blanches à toits bleus ou ardoise, balcons"""
    maison_port(B, x, y, z0, ang, w, d, etages, 'mansarde' if rnd.random() < .5 else 'croupe', BLANC, BLEU if rnd.random() < .6 else TOITS['ardoise'], rnd, balcon=True, hfloor=.9)


def village(B, x, y, z0, ang, w, d, etages, rnd):
    """[C? village de Fuchsia] maisons basses claires, toits rouges ou verts"""
    maison_port(B, x, y, z0, ang, w, d, 1, 'pignon', [MURS['blanc'], MURS['creme'], MURS['ocre']][rnd.randrange(3)], [TOITS['tuile'], TOITS['vert'], H('#c86a3a')][rnd.randrange(3)], rnd, hfloor=.9)


def ferme(B, x, y, z0, ang, w, d, rnd):
    """[C : terres agricoles] ferme : maison basse, grange rouge"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, .8, MURS['creme'], .04); prism_x(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .1, d / 2 + .1, .8, .5, TOITS['tuile'])
    box(B, F, w / 2 + .3, w / 2 + 1.5, -d / 2, d / 2 + .2, -.4, 1.0, H('#a8402e'), .04); prism_x(B, F, w / 2 + .25, w / 2 + 1.55, -d / 2 - .1, d / 2 + .3, 1.0, .55, H('#5a4a40'))


def moulin(B, x, y, z0, rnd):
    """[C? moulin à vent de Fuchsia] tour tronconique blanche, chapeau, quatre ailes"""
    revolve(B, x, y, [(1.1, z0 - .4), (.8, z0 + 4.2)], BLANC, 14, False)
    revolve(B, x, y, [(.95, z0 + 4.2), (0, z0 + 5.4)], H('#a8402e'), 14)
    hub = G(x + 1.0, y, z0 + 4.4)
    for k in range(4):
        a = k / 4 * 2 * math.pi + .3
        tip = G(x + 1.05, y + math.cos(a) * 3.0, z0 + 4.4 + math.sin(a) * 3.0)
        side = G(x + 1.05, y + math.cos(a + .25) * 2.8, z0 + 4.4 + math.sin(a + .25) * 2.8)
        mid = G(x + 1.05, y + math.cos(a + .35) * .5, z0 + 4.4 + math.sin(a + .35) * .5)
        vs = [B.bm.verts.new(p) for p in (hub, tip, side, mid)]; B.bm.faces.new(vs); B.paint(vs, H('#e8dcc0'), .03)
        vs = C.bm_cyl(B.bm, hub, tip, .06, .04, 4); B.paint(vs, BOIS, .02)


def decharge(B, cx, cy, z0, r, rnd):
    """[C : Gray Terminal, décharge] tas de rebuts gris, planches, tonneaux, cabanes de fortune, fumerolles figées"""
    for k in range(40):
        a = rnd.uniform(0, 2 * math.pi); rr = r * math.sqrt(rnd.random()) * .9; x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        s = .5 + 1.2 * rnd.random()
        vs = C.bm_ico(B.bm, G(x, y, z0 - .2), s, 1, (1, 1, .55), .35, rnd.random() * 9); B.paint(vs, lambda co: C.mix(H('#6a6660'), H('#8a8070'), .5 + .5 * math.sin(co.x * 5 + co.y * 3)), .08)
        for j in range(2):
            F = Frame(x + rnd.uniform(-s, s) * .6, y + rnd.uniform(-s, s) * .6, z0 + s * .3, rnd.uniform(0, 6), rnd.uniform(-.5, .5), rnd.uniform(-.5, .5))
            box(B, F, -.5, .5, -.06, .06, 0, .1, [BOIS, H('#5a5a5e'), H('#8a4a2a')][rnd.randrange(3)], .04)
    for k in range(9):
        a = rnd.uniform(0, 2 * math.pi); rr = r * (.6 + .3 * rnd.random()); x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        F = Frame(x, y, z0, rnd.uniform(0, 6))
        box(B, F, -.45, .45, -.35, .35, -.3, .6, H('#7a6a58'), .06); prism_x(B, F, -.55, .55, -.45, .45, .6, .25, H('#5a5550'))


def cabane_montagne(B, x, y, z0, ang, rnd):
    """[C? cabane dans la montagne] grande maison de rondins sur pilotis courts, toit de chaume"""
    F = Frame(x, y, z0, ang)
    for u in (-1.2, 1.2):
        for v in (-.8, .8): box(B, F, u - .08, u + .08, v - .08, v + .08, -.6, .3, BOIS, .02)
    box(B, F, -1.4, 1.4, -1.0, 1.0, .3, 1.5, H('#9a6a44'), .05); prism_x(B, F, -1.6, 1.6, -1.2, 1.2, 1.5, .9, H('#b89a5a'))
    quad(B, F, [(-.25, 1.01, .3), (.25, 1.01, .3), (.25, 1.01, 1.1), (-.25, 1.01, 1.1)], H('#3a2a1e'), .02)


def cabane_arbre(B, x, y, z0, rnd):
    """[I] grand arbre portant une cabane de planches, échelle"""
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .3), G(x, y, z0 + 5.0), .55, .35, 8); B.paint(vs, H('#5a3e2a'), .03)
    F = Frame(x, y, z0 + 3.2, .4); box(B, F, -1.1, 1.1, -1.0, 1.0, 0, .12, BOIS, .03)
    box(B, F, -.8, .8, -.7, .7, .12, 1.1, H('#9a7048'), .05); prism_x(B, F, -.95, .95, -.85, .85, 1.1, .5, H('#7a5a3a'))
    for k in range(3):
        vs = C.bm_ico(B.bm, G(x + (k - 1) * .9, y + (k % 2) * .6, z0 + 5.4 + k * .3), 1.6, 1, (1, 1, .7), .15, k); B.paint(vs, H('#3e7a3a'), .06)
    vs = C.bm_cyl(B.bm, G(x + .9, y + .3, z0), G(x + .7, y + .3, z0 + 3.2), .04, .04, 4); B.paint(vs, BOIS, .02)


def feuillu(B, x, y, z, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + .9 * s), .1 * s, .08 * s, 5); B.paint(vs, H('#5a4030'), .03)
    vs = C.bm_ico(B.bm, G(x, y, z + 1.4 * s), .75 * s, 1, (1, 1, .85), .14, rnd.random() * 9); B.paint(vs, [H('#3e8a3a'), H('#4a9a42'), H('#357a34')][rnd.randrange(3)], .06)
