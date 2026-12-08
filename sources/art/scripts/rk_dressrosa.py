"""RISK OP — kit DRESSROSA (île 22).
[C] île luxueuse d'inspiration espagnole ; bâtiments colorés et extravagants, motifs ondulés, toits en damier ; plateau du Roi en
forme de couronne, palais au sommet (bâtiment de cinq étages sur une tour-enceinte de trois étages) ; maison des Jouets comme des
blocs de construction géants, quatre entrées ; colline des Fleurs couverte de tournesols ; Colisée de la Corrida, plus grand
bâtiment ; Carta en ruines ; pont de fer vers Green Bit (One Piece Wiki, « Dressrosa », consulté le 06/12/2026).
[I] formes, couleurs exactes, proportions. Aucun personnage, aucun jouet vivant, aucun emblème, aucune copie de décor officiel.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip
from rk_retrofutur import torus, revolve, coupole

H = C.hexc
G = C.g2b
MURS = [H('#f4d27a'), H('#f0a868'), H('#f4a0a8'), H('#8ad0c8'), H('#fff2dc'), H('#f2c0e0'), H('#a8d8f0')]
DAMIER = [(H('#d8503a'), H('#f6efe0')), (H('#3a78b8'), H('#f6efe0')), (H('#e8a030'), H('#c84a30')), (H('#2a9a7a'), H('#f4e4c0')), (H('#9a4ab0'), H('#f6e8f0'))]
ROCHE, ROCHE2, PIERRE, VITRE, BOIS = H('#a07a5a'), H('#8a6648'), H('#e8d8bc'), H('#3a4a62'), H('#8a5a38')


def damier(B, F, a, b, c, d_, n, m, c1, c2):
    """quadrilatère (a, b, c, d en coordonnées locales u, v, z) subdivisé n × m en damier"""
    def L(p, q, t): return tuple(p[i] + (q[i] - p[i]) * t for i in range(3))
    for i in range(n):
        for j in range(m):
            p00 = L(L(a, b, i / n), L(d_, c, i / n), j / m); p10 = L(L(a, b, (i + 1) / n), L(d_, c, (i + 1) / n), j / m)
            p11 = L(L(a, b, (i + 1) / n), L(d_, c, (i + 1) / n), (j + 1) / m); p01 = L(L(a, b, i / n), L(d_, c, i / n), (j + 1) / m)
            quad(B, F, [p00, p10, p11, p01], c1 if (i + j) % 2 else c2, .02)


def toit_damier(B, F, w, d, z, h, cols):
    """[C : toits en damier] toit à deux pans couvert d'un damier, pignons blancs"""
    e = .1; c1, c2 = cols
    damier(B, F, (-w / 2 - e, -d / 2 - e, z), (w / 2 + e, -d / 2 - e, z), (w / 2 + e, 0, z + h), (-w / 2 - e, 0, z + h), 4, 2, c1, c2)
    damier(B, F, (w / 2 + e, d / 2 + e, z), (-w / 2 - e, d / 2 + e, z), (-w / 2 - e, 0, z + h), (w / 2 + e, 0, z + h), 4, 2, c1, c2)
    for s in (-1, 1): quad(B, F, [(s * w / 2, -d / 2, z), (s * w / 2, d / 2, z), (s * w / 2, 0, z + h)], H('#f6efe0'), .02)


def onde(B, F, u0, u1, v, z, amp, col, n=12):
    """[C : motifs ondulés] bandeau en vague sur la façade"""
    for k in range(n):
        a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        za, zb = z + amp * math.sin(k / n * 4 * math.pi), z + amp * math.sin((k + 1) / n * 4 * math.pi)
        quad(B, F, [(a, v, za - .06), (b, v, zb - .06), (b, v, zb + .06), (a, v, za + .06)], col, .02)


def maison(B, x, y, z0, ang, w, d, etages, rnd):
    """[C : maison colorée, extravagante, motifs ondulés, toit en damier ; I : balcons, arcade, tourelle]"""
    F = Frame(x, y, z0, ang); he = .72; hz = he * etages; c = MURS[rnd.randrange(len(MURS))]; dm = DAMIER[rnd.randrange(len(DAMIER))]
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, c, .04)
    for e in range(etages):
        for u in ((-w * .26, w * .26) if w > 1.1 else (w * .2,)):
            if e == 0 and abs(u) < .3: continue
            quad(B, F, [(u - .11, d / 2 + .02, e * he + .2), (u + .11, d / 2 + .02, e * he + .2), (u + .11, d / 2 + .02, e * he + .48), (u, d / 2 + .02, e * he + .58), (u - .11, d / 2 + .02, e * he + .48)], VITRE, .02)
            if e > 0: box(B, F, u - .17, u + .17, d / 2, d / 2 + .14, e * he + .14, e * he + .18, H('#3a3a3a'), .02)
    quad(B, F, [(-.15, d / 2 + .02, 0), (.15, d / 2 + .02, 0), (.15, d / 2 + .02, .45), (0, d / 2 + .02, .56), (-.15, d / 2 + .02, .45)], BOIS, .02)
    onde(B, F, -w / 2, w / 2, d / 2 + .025, hz - .16, .06, dm[0], 10)
    toit_damier(B, F, w, d, hz, .45 + .08 * w, dm)
    if rnd.random() < .12:
        p = F.p(w / 2 - .2, -d / 2 + .2, 0); revolve(B, p.x, -p.y, [(.22, z0 + hz), (.22, z0 + hz + .7), (0, z0 + hz + 1.2)], dm[0], 8, False)
    return hz + .6


def ruine(B, x, y, z0, ang, w, d, rnd):
    """[C : Carta en grande partie en ruines] pans de murs ébréchés, sans toit, pierres au sol"""
    F = Frame(x, y, z0, ang); c = C.mix(MURS[rnd.randrange(len(MURS))], H('#8a8070'), .5)
    box(B, F, -w / 2, w / 2, d / 2 - .1, d / 2, -.3, .5 + rnd.random() * .8, c, .06)
    box(B, F, -w / 2, -w / 2 + .1, -d / 2, d / 2, -.3, .3 + rnd.random() * .9, c, .06)
    for k in range(3):
        vs = C.bm_ico(B.bm, F.p(rnd.uniform(-w / 2, w / 2), rnd.uniform(-d / 2, d / 2), .05), .12, 0, (1, 1, .6)); B.paint(vs, H('#9a9080'), .05)


def plateau_couronne(B, x, y, z0, r, h, rnd):
    """[C : plateau du Roi, immense repère en forme de couronne] flancs de roche verticaux, couronne de pointes au sommet, rampe [I]"""
    revolve(B, x, y, [(r + .4, z0 - .6), (r + .1, z0 + 1.0), (r, z0 + h * .5), (r - .15, z0 + h)], lambda co: C.mix(ROCHE2, ROCHE, .5 + .5 * math.sin(co.z * 1.7 + math.atan2(co.y + y, co.x - x) * 5)), 40)
    n = 12
    for k in range(n):                                                                    # pointes de la couronne
        a0, a1, am = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi, (k + .5) / n * 2 * math.pi
        rr = r - .15; zt = z0 + h
        for rad in (rr, rr - .5):
            vs = [B.bm.verts.new(G(x + math.cos(a0) * rad, y + math.sin(a0) * rad, zt)), B.bm.verts.new(G(x + math.cos(a1) * rad, y + math.sin(a1) * rad, zt)),
                  B.bm.verts.new(G(x + math.cos(am) * rad, y + math.sin(am) * rad, zt + 2.0))]
            B.bm.faces.new(vs); B.paint(vs, ROCHE if rad == rr else ROCHE2, .03)
        vs = C.bm_uvsphere(B.bm, G(x + math.cos(am) * (rr - .25), y + math.sin(am) * (rr - .25), zt + 2.1), .3, 8, 5); B.paint(vs, H('#e8c050'), .02)
    vs = [B.bm.verts.new(G(x + math.cos(a) * (r - .15), y + math.sin(a) * (r - .15), z0 + h + .01)) for a in [k / 40 * 2 * math.pi for k in range(40)]]
    B.bm.faces.new(vs); B.paint(vs, H('#9ab070'), .03)
    for k in range(40):                                                                   # rampe hélicoïdale [I]
        t = k / 40; a = -math.pi / 2 + t * 1.6 * math.pi; z = z0 + t * h
        F = Frame(x + math.cos(a) * (r + .55), y + math.sin(a) * (r + .55), z, a)
        box(B, F, -.5, .5, -.5, .5, -.2, 0, PIERRE, .02)


def palais(B, x, y, z0, rnd):
    """[C : palais : bâtiment de cinq étages sur une tour-enceinte de trois étages] enceinte ronde à créneaux, corps carré à cinq
    étages, tourelles, toits en damier rouges [forme I]"""
    revolve(B, x, y, [(3.2, z0 - .2), (3.2, z0 + 3.0)], PIERRE, 32)
    for k in range(32):
        a = k / 32 * 2 * math.pi; F = Frame(x + math.cos(a) * 3.1, y + math.sin(a) * 3.1, z0 + 3.0, a); box(B, F, -.18, .18, -.12, .12, 0, .32, PIERRE, .02)
    for e in range(3):
        for k in range(12):
            a = k / 12 * 2 * math.pi + e * .2; F = Frame(x + math.cos(a) * 3.21, y + math.sin(a) * 3.21, z0, a)
            quad(B, F, [(-.14, 0, e + .35), (.14, 0, e + .35), (.14, 0, e + .75), (-.14, 0, e + .75)], VITRE, .02)
    F = Frame(x, y, z0 + 3.0, math.pi / 2); he = .9
    box(B, F, -1.8, 1.8, -1.5, 1.5, 0, 5 * he, H('#fff2dc'), .03)
    for e in range(5):
        for u in (-1.2, -.6, 0, .6, 1.2): quad(B, F, [(u - .13, 1.51, e * he + .25), (u + .13, 1.51, e * he + .25), (u + .13, 1.51, e * he + .65), (u, 1.51, e * he + .78), (u - .13, 1.51, e * he + .65)], VITRE, .02)
        onde(B, F, -1.8, 1.8, 1.52, e * he + .1, .05, H('#c84a30'), 14)
    toit_damier(B, F, 3.6, 3.0, 5 * he, 1.3, DAMIER[0])
    for (u, v) in ((-1.8, -1.5), (1.8, -1.5), (-1.8, 1.5), (1.8, 1.5)):
        p = F.p(u, v, 0); revolve(B, p.x, -p.y, [(.35, z0 + 3.0), (.35, z0 + 3.0 + 5 * he + .4)], H('#fff2dc'), 10)
        revolve(B, p.x, -p.y, [(.42, z0 + 3.0 + 5 * he + .4), (0, z0 + 3.0 + 5 * he + 1.5)], H('#d8503a'), 10, False)
    return 3.0 + 5 * he + 1.6


def maison_jouets(B, x, y, z0, ang, rnd):
    """[C : maison des Jouets à la base du plateau, comme des blocs de construction géants, quatre entrées] empilement de blocs
    de couleurs vives, cylindres, triangles, porte en arche sur la façade [I]"""
    F = Frame(x, y, z0, ang); V = [H('#e83a3a'), H('#f0c020'), H('#2a7ad8'), H('#3ab04a'), H('#f07820')]
    blocs = [(-2.0, -.6, -1.0, 1.0, 0, 1.4, 0), (-.6, .6, -1.0, 1.0, 0, 1.4, 1), (.6, 2.0, -1.0, 1.0, 0, 1.4, 2), (-1.6, .1, -.8, .8, 1.4, 2.6, 3),
             (.1, 1.6, -.8, .8, 1.4, 2.6, 4), (-1.0, 1.0, -.7, .7, 2.6, 3.4, 2)]
    for u0, u1, v0, v1, z0_, z1_, c in blocs: box(B, F, u0, u1, v0, v1, z0_, z1_, V[c], .02)
    for u in (-1.3, 1.3):
        for k in range(2):
            vs = C.bm_cyl(B.bm, F.p(u - .2 + k * .4, 1.0, 1.4), F.p(u - .2 + k * .4, 1.12, 1.4), .14, .14, 8); B.paint(vs, V[(k + 3) % 5], .02)
    p = F.p(0, 0, 3.4); quad(B, F, [(-1.0, 0, 3.4), (1.0, 0, 3.4), (0, 0, 4.4)], V[0], .02); prism_x(B, F, -1.0, 1.0, -.7, .7, 3.4, 1.0, V[0])
    quad(B, F, [(-.4, 1.01, 0), (.4, 1.01, 0), (.4, 1.01, .8), (0, 1.01, 1.1), (-.4, 1.01, .8)], H('#2a2a3a'), .02)


def colisee(B, x, y, z0, r, rnd):
    """[C : Colisée de la Corrida, plus grand bâtiment] arène elliptique à trois étages d'arcades, gradins intérieurs, piste de
    sable ; drapeaux colorés [I]"""
    ky = .8; n = 48
    for e in range(3):
        rr = r - e * .25; z = z0 + e * 1.4
        prof_w = [(rr, z - (0.5 if e == 0 else 0)), (rr, z + 1.4)]
        rings = []
        for rad, zz in prof_w: rings.append([B.bm.verts.new(G(x + math.cos(k / n * 2 * math.pi) * rad, y + math.sin(k / n * 2 * math.pi) * rad * ky, zz)) for k in range(n)])
        for k in range(n): B.bm.faces.new((rings[0][k], rings[0][(k + 1) % n], rings[1][(k + 1) % n], rings[1][k]))
        B.paint(rings[0] + rings[1], PIERRE if e % 2 == 0 else H('#e8c8a0'), .03)
        for k in range(n):
            a = (k + .5) / n * 2 * math.pi; px, py = x + math.cos(a) * (rr + .01), y + math.sin(a) * (rr + .01) * ky
            F = Frame(px, py, z, math.atan2(math.sin(a) * ky, math.cos(a)))
            quad(B, F, [(-.25, 0, .15), (.25, 0, .15), (.25, 0, .95), (0, 0, 1.2), (-.25, 0, .95)], H('#5a3a2a'), .02)
    zt = z0 + 4.2
    for k in range(5):                                                                        # gradins intérieurs
        r0, r1 = r - .3 - k * .6, r - .9 - k * .6; z = zt - k * .7
        vs = []
        for j in range(n):
            a0, a1 = j / n * 2 * math.pi, (j + 1) / n * 2 * math.pi
            q = [B.bm.verts.new(G(x + math.cos(a) * rad, y + math.sin(a) * rad * ky, z)) for a, rad in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]
            B.bm.faces.new(q); vs += q
        B.paint(vs, H('#d0b898') if k % 2 else H('#c0a888'), .03)
    vs = [B.bm.verts.new(G(x + math.cos(k / n * 2 * math.pi) * (r - 3.4), y + math.sin(k / n * 2 * math.pi) * (r - 3.4) * ky, zt - 3.2)) for k in range(n)]
    B.bm.faces.new(vs); B.paint(vs, H('#e8c88a'), .03)
    for k in range(12):
        a = k / 12 * 2 * math.pi; px, py = x + math.cos(a) * r, y + math.sin(a) * r * ky
        vs = C.bm_cyl(B.bm, G(px, py, zt), G(px, py, zt + 1.4), .04, .03, 4); B.paint(vs, H('#4a4a4a'), .02)
        F = Frame(px, py, zt + .9, a + math.pi / 2); quad(B, F, [(0, 0, 0), (.6, 0, 0), (.6, 0, .4), (0, 0, .4)], [H('#d8303a'), H('#f0c020')][k % 2], .02)


def tournesol(B, x, y, z):
    vs = C.bm_cyl(B.bm, G(x, y, z), G(x, y, z + .5), .03, .03, 3, False); B.paint(vs, H('#4a8a2a'), .03)
    vs = C.bm_cyl(B.bm, G(x, y, z + .5), G(x, y + .05, z + .58), .22, .22, 6); B.paint(vs, H('#f4c820'), .03)


def pont_fer(B, a, b, z):
    """[C : pont de fer vers Green Bit] tablier sur piles, poutres treillis"""
    ax, ay = a; bx, by = b; L_ = math.hypot(bx - ax, by - ay); ang = math.atan2(by - ay, bx - ax)
    F = Frame((ax + bx) / 2, (ay + by) / 2, 0, ang)
    box(B, F, -1.0, 1.0, -L_ / 2, L_ / 2, z - .25, z, H('#6a6a70'), .03, True, True)
    n = int(L_ / 1.2)
    for k in range(n + 1):
        v = -L_ / 2 + k * L_ / n
        for u in (-.95, .95):
            box(B, F, u - .06, u + .06, v - .06, v + .06, z, z + 1.0, H('#4a4a52'), .02)
            if k < n: vs = C.bm_cyl(B.bm, F.p(u, v, z), F.p(u, v + L_ / n, z + 1.0), .04, .04, 4); B.paint(vs, H('#4a4a52'), .02)
        if k % 2 == 0: box(B, F, -.5, .5, v - .3, v + .3, -2.0, z - .25, H('#8a8070'), .03)
    for u in (-.95, .95): box(B, F, u - .06, u + .06, -L_ / 2, L_ / 2, z + 1.0, z + 1.1, H('#4a4a52'), .02)


def oranger(B, x, y, z, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + .7 * s), .07 * s, .06 * s, 5); B.paint(vs, H('#6a4a34'), .03)
    vs = C.bm_ico(B.bm, G(x, y, z + 1.1 * s), .55 * s, 1, (1, 1, .9), .1, rnd.random() * 9); B.paint(vs, H('#3f8a3a'), .05)
    for k in range(3):
        a = rnd.uniform(0, 6.28); vs = C.bm_ico(B.bm, G(x + math.cos(a) * .45 * s, y + math.sin(a) * .45 * s, z + 1.1 * s), .08 * s, 0); B.paint(vs, H('#f08a20'), .02)


def palmier(B, x, y, z, s, rnd):
    vs = C.bm_tube(B.bm, [G(x, y, z - .2), G(x + .15 * s, y, z + 1.0 * s), G(x + .3 * s, y, z + 1.9 * s)], lambda t: .08 * s, 5); B.paint(vs, H('#9a7a54'), .03)
    for k in range(6):
        a = k / 6 * 2 * math.pi; tip = G(x + .3 * s + math.cos(a) * 1.0 * s, y + math.sin(a) * 1.0 * s, z + 1.5 * s)
        vs = C.bm_tube(B.bm, [G(x + .3 * s, y, z + 1.95 * s), tip], lambda t: .16 * s * (1 - t) + .02, 3); B.paint(vs, H('#4a9a3a'), .04)
