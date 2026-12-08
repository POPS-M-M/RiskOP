"""RISK OP — kit NOUVEAU QG (Nouveau Marineford, ancienne base G-1, île 20).
[C] forteresse circulaire à trois étages avec beaucoup de canons, arches immenses montant le long des flancs avec un petit
bâtiment au sommet de chacune, tour principale de style pagode entre les arches, entrée près de la côte, air rempli de bulles
(One Piece Wiki, « Marine Headquarters », consulté le 06/12/2026).
[I] proportions, couleurs, créneaux, détails ; casernes à toits plats et bandeaux bleus, blocs administratifs, entrepôts,
champ de manœuvre, chantier naval. Aucune inscription, aucun emblème, aucun navire identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip, coque
from rk_retrofutur import torus, revolve

H = C.hexc
G = C.g2b
BLANC, BLANC2, GRIS, BLEU, BLEU2, VITRE = H('#f2f2ee'), H('#dcdcd6'), H('#a8a8a8'), H('#3a62a8'), H('#2a4a88'), H('#34465e')
NOIR, PIERRE = H('#3a3a40'), H('#c8c4b8')


def etage(B, cx, cy, z0, r, h, n_canons, rnd):
    """un étage circulaire : mur blanc, bandeau bleu, créneaux, rangée de canons sortant des embrasures"""
    revolve(B, cx, cy, [(r, z0 - .3), (r, z0 + h)], BLANC, 48)
    revolve(B, cx, cy, [(r + .03, z0 + h * .55), (r + .03, z0 + h * .7)], BLEU, 48, False)
    for k in range(40):
        a = k / 40 * 2 * math.pi; F = Frame(cx + math.cos(a) * (r - .12), cy + math.sin(a) * (r - .12), z0 + h, a)
        box(B, F, -.16, .16, -.12, .12, 0, .3, BLANC2, .02)
    for k in range(n_canons):
        a = k / n_canons * 2 * math.pi + .05
        p0 = G(cx + math.cos(a) * (r - .1), cy + math.sin(a) * (r - .1), z0 + h * .32); p1 = G(cx + math.cos(a) * (r + .55), cy + math.sin(a) * (r + .55), z0 + h * .36)
        vs = C.bm_cyl(B.bm, p0, p1, .1, .08, 6); B.paint(vs, NOIR, .02)
        F = Frame(cx + math.cos(a) * (r + .01), cy + math.sin(a) * (r + .01), z0, a); quad(B, F, [(-.2, 0, h * .2), (.2, 0, h * .2), (.2, 0, h * .46), (-.2, 0, h * .46)], NOIR, .02)


def forteresse(B, cx, cy, z0, tiers, rnd):
    """[C] forteresse circulaire à trois étages ; terrasses peintes ; escalier d'entrée au nord [côté I]"""
    z = z0
    for i, (r, h) in enumerate(tiers):
        etage(B, cx, cy, z, r, h, 36 - i * 8, rnd)
        if i + 1 < len(tiers):
            r2 = tiers[i + 1][0]
            vs = []
            for k in range(48):
                a0, a1 = k / 48 * 2 * math.pi, (k + 1) / 48 * 2 * math.pi
                q = [B.bm.verts.new(G(cx + math.cos(a) * rr, cy + math.sin(a) * rr, z + h + .01)) for a, rr in ((a0, r2), (a1, r2), (a1, r), (a0, r))]
                B.bm.faces.new(q); vs += q
            B.paint(vs, PIERRE, .03)
        z += h
    vs = []
    r = tiers[-1][0]
    for k in range(48):                                                                   # toit du dernier étage
        a0, a1 = k / 48 * 2 * math.pi, (k + 1) / 48 * 2 * math.pi
        q = [B.bm.verts.new(G(cx, cy, z + .01)), B.bm.verts.new(G(cx + math.cos(a0) * r, cy + math.sin(a0) * r, z + .01)), B.bm.verts.new(G(cx + math.cos(a1) * r, cy + math.sin(a1) * r, z + .01))]
        B.bm.faces.new(q); vs += q
    B.paint(vs, PIERRE, .03)
    F = Frame(cx, cy - tiers[0][0], z0, -math.pi / 2)                                      # porte et escalier vers la mer
    box(B, F, -1.4, 1.4, -.1, .5, -.3, 2.0, BLANC2, .03); quad(B, F, [(-.9, .51, 0), (.9, .51, 0), (.9, .51, 1.4), (0, .51, 1.8), (-.9, .51, 1.4)], NOIR, .02)
    for k in range(6): box(B, F, -1.6, 1.6, .5 + k * .4, .9 + k * .4, -.3 - k * .25, 0 - k * .25, PIERRE, .02)
    return z


def arche(B, cx, cy, z0, x_out, x_in, z_top, rnd):
    """[C] arche immense montant le long du flanc : deux arcs épais (quart d'ellipse) du sol, hors de la forteresse, jusqu'au
    sommet, reliés par des traverses ; petit bâtiment au sommet"""
    s_ = 1 if x_out > cx else -1; dx = abs(x_out - x_in)
    def P_(t, dy, dz=0):
        a = t * math.pi / 2; return G(x_in + s_ * dx * math.cos(a), cy + dy, z0 - .5 + dz + (z_top + .5 - z0) * math.sin(a))
    for dy in (-1.6, 1.6):
        vs = C.bm_tube(B.bm, [P_(k / 20, dy) for k in range(21)], lambda t: .8 - .3 * t, 8)
        B.paint(vs, lambda co: BLEU if (co.z % 2.4) > 1.9 else BLANC, .03)
    for k in range(2, 19, 3):
        vs = C.bm_cyl(B.bm, P_(k / 20, -1.6), P_(k / 20, 1.6), .3, .3, 6); B.paint(vs, BLANC2, .02)
    F = Frame(x_in, cy, z_top + .3, math.pi / 2)                                         # [C] petit bâtiment au sommet
    box(B, F, -1.1, 1.1, -1.9, 1.9, -.2, 1.6, BLANC, .03); hip(B, F, -1.3, 1.3, -2.1, 2.1, 1.6, .8, BLEU)
    for u in (-.5, .5): quad(B, F, [(u - .2, 1.91, .5), (u + .2, 1.91, .5), (u + .2, 1.91, 1.1), (u - .2, 1.91, 1.1)], VITRE, .02)
    return z_top + 2.7


def pagode(B, cx, cy, z0, rnd, n=6, w0=3.6):
    """[C : tour principale de style pagode] étages carrés décroissants, toits bleus à bords relevés, fenêtres, flèche"""
    z = z0; w = w0
    for i in range(n):
        F = Frame(cx, cy, z, math.pi / 2); he = 1.5 if i else 2.2
        box(B, F, -w / 2, w / 2, -w / 2, w / 2, 0, he, BLANC, .03)
        for u in [(-w / 2 + .35 + j * (w - .7) / 3) for j in range(4)]:
            for side in range(4):
                Fs = Frame(cx, cy, z, math.pi / 2 + side * math.pi / 2)
                quad(B, Fs, [(u - .14, w / 2 + .01, he * .35), (u + .14, w / 2 + .01, he * .35), (u + .14, w / 2 + .01, he * .75), (u - .14, w / 2 + .01, he * .75)], VITRE, .02)
        e = .6
        lo = [F.p(u, v, he) for u, v in ((-w / 2 - e, -w / 2 - e), (w / 2 + e, -w / 2 - e), (w / 2 + e, w / 2 + e), (-w / 2 - e, w / 2 + e))]
        lo = [B.bm.verts.new(p + C.g2b(0, 0, .18) - C.g2b(0, 0, 0)) for p in lo]
        hi = [B.bm.verts.new(F.p(u, v, he + .55)) for u, v in ((-w / 2 * .75, -w / 2 * .75), (w / 2 * .75, -w / 2 * .75), (w / 2 * .75, w / 2 * .75), (-w / 2 * .75, w / 2 * .75))]
        for k in range(4): B.bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]))
        B.bm.faces.new(hi); B.paint(lo + hi, BLEU2 if i % 2 else BLEU, .03)
        z += he + .45; w *= .8
    vs = C.bm_cyl(B.bm, G(cx, cy, z), G(cx, cy, z + 2.2), .12, .02, 6); B.paint(vs, H('#d8c080'), .02)
    return z + 2.2


def caserne(B, x, y, z0, ang, w, d, etages, rnd):
    """[I] caserne : long bloc blanc à toit plat, bandeau bleu, rangées de fenêtres, porche"""
    F = Frame(x, y, z0, ang); he = .7; hz = he * etages
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, BLANC if rnd.random() < .7 else BLANC2, .03)
    box(B, F, -w / 2 - .02, w / 2 + .02, -d / 2 - .02, d / 2 + .02, hz - .14, hz, BLEU, .02)
    box(B, F, -w / 2 - .04, w / 2 + .04, -d / 2 - .04, d / 2 + .04, hz, hz + .08, BLANC2, .02)
    n = max(2, int(w / .38))
    for e in range(etages):
        for k in range(n):
            u = -w / 2 + (k + .5) * w / n
            if e == 0 and abs(u) < .25: continue
            quad(B, F, [(u - .1, d / 2 + .02, e * he + .22), (u + .1, d / 2 + .02, e * he + .22), (u + .1, d / 2 + .02, e * he + .5), (u - .1, d / 2 + .02, e * he + .5)], VITRE, .02)
    box(B, F, -.3, .3, d / 2, d / 2 + .3, 0, .6, BLANC2, .02)
    return hz + .1


def bloc(B, x, y, z0, ang, w, d, etages, rnd):
    """[I] bloc administratif : volume blanc, toit à croupes bleu"""
    F = Frame(x, y, z0, ang); he = .75; hz = he * etages
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, BLANC, .03)
    for e in range(etages):
        for u in (-w * .25, w * .25): quad(B, F, [(u - .1, d / 2 + .02, e * he + .25), (u + .1, d / 2 + .02, e * he + .25), (u + .1, d / 2 + .02, e * he + .55), (u - .1, d / 2 + .02, e * he + .55)], VITRE, .02)
    hip(B, F, -w / 2 - .08, w / 2 + .08, -d / 2 - .08, d / 2 + .08, hz, .45, BLEU if rnd.random() < .7 else BLEU2)
    return hz + .45


def entrepot(B, x, y, z0, ang, rnd):
    F = Frame(x, y, z0, ang)
    box(B, F, -1.0, 1.0, -.7, .7, -.4, 1.1, H('#c8c0b0'), .04); prism_x(B, F, -1.05, 1.05, -.75, .75, 1.1, .45, H('#6a7a8a'))
    quad(B, F, [(-.45, .71, 0), (.45, .71, 0), (.45, .71, .85), (-.45, .71, .85)], H('#5a5a60'), .02)


def quai(B, x, y, ang, L_, w=1.2):
    F = Frame(x, y, 0, ang)
    box(B, F, -w / 2, w / 2, -1.0, L_, -1.0, .45, PIERRE, .04, True, False)
    for v in [k * 1.2 for k in range(int(L_ / 1.2) + 1)]: box(B, F, -.08, .08, v - .08, v + .08, .45, .7, NOIR, .02)


def cuirasse(B, x, y, ang, L_, rnd):
    """[I] grand navire militaire générique : coque grise et blanche, superstructure, mâts sans voile ni emblème"""
    coque(B, x, y, .2, ang, L_, L_ * .26, L_ * .2, 1.0, H('#e8e6e0'))
    F = Frame(x, y, .2, ang)
    box(B, F, -L_ * .08, L_ * .08, -L_ * .2, L_ * .12, L_ * .1, L_ * .2, BLANC2, .03)
    for v in (-L_ * .25, L_ * .05, L_ * .3): box(B, F, -.05, .05, v - .05, v + .05, L_ * .1, L_ * .55, H('#6a5a4a'), .02)


def pin(B, x, y, z, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + .5 * s), .08 * s, .07 * s, 5); B.paint(vs, H('#6a4a34'), .03)
    for k in range(3):
        vs = C.bm_cyl(B.bm, G(x, y, z + (.4 + k * .5) * s), G(x, y, z + (1.2 + k * .5) * s), (.6 - k * .15) * s, .02, 7); B.paint(vs, C.mix(H('#2f6a44'), H('#4a8a52'), k / 3), .05)


def arbre_rond(B, x, y, z, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + .8 * s), .08 * s, .07 * s, 5); B.paint(vs, H('#6a4a34'), .03)
    vs = C.bm_ico(B.bm, G(x, y, z + 1.25 * s), .6 * s, 1, (1, 1, .9), .12, rnd.random() * 9); B.paint(vs, H('#4f8e3e'), .06)
