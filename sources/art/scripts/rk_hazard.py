"""RISK OP — kit FEU ET GLACE (Punk Hazard, île 28).
[C] moitié brûlante (mer de feu, volcan, bâtiments fondus et déformés), moitié glacée (montagnes de glace, port de navires
capturés, icebergs), lac central, frontière lourdement clôturée, laboratoires côté glace, entrée signalée par un panneau à rayures
(Sportskeeda, « Punk Hazard in One Piece », consulté le 06/12/2026). [I] toutes les formes, couleurs et proportions.
Aucun personnage, aucun dragon, aucun emblème, aucune inscription, aucun navire identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip, coque
from rk_retrofutur import revolve, coupole, torus

H = C.hexc
G = C.g2b
BLANC, GRIS, VITRE, JAUNE, NOIR = H('#e8e8e4'), H('#9a9ea4'), H('#3a4a5a'), H('#f0c020'), H('#1e1e22')
LAVE, LAVE2, CENDRE = H('#ff6a1a'), H('#ffb030'), H('#3a2e2a')


def labo(B, cx, cy, z0, rnd):
    """[C : laboratoire] grand dôme blanc sur socle, anneau de fenêtres, deux ailes, cheminées"""
    revolve(B, cx, cy, [(3.2, z0 - .5), (3.2, z0 + 1.4)], GRIS, 28, False)
    coupole(B, cx, cy, z0 + 1.4, 3.1, BLANC, 28, 6, .85)
    for k in range(20):
        a = k / 20 * 2 * math.pi; F = Frame(cx + math.cos(a) * 3.21, cy + math.sin(a) * 3.21, z0, a)
        quad(B, F, [(-.25, 0, .5), (.25, 0, .5), (.25, 0, 1.1), (-.25, 0, 1.1)], VITRE, .02)
    for s in (-1, 1):
        F = Frame(cx + s * 4.6, cy, z0, math.pi / 2)
        box(B, F, -1.6, 1.6, -1.4, 1.4, -.5, 1.8, BLANC, .03); box(B, F, -1.7, 1.7, -1.5, 1.5, 1.8, 2.0, GRIS, .02)
        for u in (-1.0, 0, 1.0): quad(B, F, [(u - .22, 1.41, .7), (u + .22, 1.41, .7), (u + .22, 1.41, 1.3), (u - .22, 1.41, 1.3)], VITRE, .02)
        vs = C.bm_cyl(B.bm, G(cx + s * 5.4, cy - .8, z0 + 1.8), G(cx + s * 5.4, cy - .8, z0 + 4.2), .25, .22, 8); B.paint(vs, GRIS, .02)
    return z0 + 1.4 + 3.1 * .85


def caserne(B, x, y, z0, ang, w, d, etages, rnd, neige=True):
    """[C : base militaire] bloc gris à toit plat, bandeau, fenêtres, toit enneigé côté glace"""
    F = Frame(x, y, z0, ang); he = .7; hz = he * etages
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, GRIS if rnd.random() < .6 else BLANC, .04)
    box(B, F, -w / 2 - .05, w / 2 + .05, -d / 2 - .05, d / 2 + .05, hz, hz + .12, H('#f4f8fc') if neige else H('#6a6e74'), .02)
    for e in range(etages):
        for u in [-w / 2 + (k + .5) * w / max(2, int(w / .45)) for k in range(max(2, int(w / .45)))]:
            quad(B, F, [(u - .08, d / 2 + .02, e * he + .22), (u + .08, d / 2 + .02, e * he + .22), (u + .08, d / 2 + .02, e * he + .5), (u - .08, d / 2 + .02, e * he + .5)], VITRE, .02)


def fondu(B, x, y, z0, ang, w, d, etages, rnd):
    """[C : bâtiments fondus et déformés par la chaleur] bloc dont le haut s'affaisse et coule, coulures sombres"""
    F = Frame(x, y, z0, ang); hz = .7 * etages + .3; n = 4
    pts = {}
    for i in range(n + 1):
        for j in range(n + 1):
            u = -w / 2 + w * i / n; v = -d / 2 + d * j / n
            sag = hz * (.15 + .35 * rnd.random()) * (1 - abs(2 * i / n - 1) * .5)
            pts[(i, j)] = (u, v, hz - sag)
    vs_all = []
    for i in range(n):
        for j in range(n):
            q = [B.bm.verts.new(F.p(*pts[k])) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; B.bm.faces.new(q); vs_all += q
    for side in range(4):
        for k in range(n):
            if side == 0: a, b = (k, 0), (k + 1, 0)
            elif side == 1: a, b = (n, k), (n, k + 1)
            elif side == 2: a, b = (k + 1, n), (k, n)
            else: a, b = (0, k + 1), (0, k)
            pa, pb = pts[a], pts[b]
            q = [B.bm.verts.new(F.p(pa[0], pa[1], -.4)), B.bm.verts.new(F.p(pb[0], pb[1], -.4)), B.bm.verts.new(F.p(*pb)), B.bm.verts.new(F.p(*pa))]
            B.bm.faces.new(q); vs_all += q
    B.paint(vs_all, lambda co: C.mix(H('#8a8a86'), CENDRE, max(0, min(1, .6 + .4 * math.sin(co.x * 4 + co.y * 3)))) if (co.z - z0) > .3 else H('#5a504a'), .05)


def hangar(B, x, y, z0, ang, rnd):
    F = Frame(x, y, z0, ang)
    box(B, F, -1.0, 1.0, -.7, .7, -.4, 1.0, GRIS, .04)
    n = 8
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        quad(B, F, [(-1.05, -.75 * math.cos(a0), 1.0 + .5 * math.sin(a0)), (1.05, -.75 * math.cos(a0), 1.0 + .5 * math.sin(a0)), (1.05, -.75 * math.cos(a1), 1.0 + .5 * math.sin(a1)), (-1.05, -.75 * math.cos(a1), 1.0 + .5 * math.sin(a1))], H('#f4f8fc'), .02)


def cloture(B, pts, zg, ok=lambda x, y: True):
    """[C : frontière lourdement clôturée] poteaux, deux lisses, panneaux grillagés sombres"""
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        if not ok((x0 + x1) / 2, (y0 + y1) / 2): continue
        z0, z1 = zg(x0, y0), zg(x1, y1)
        vs = C.bm_cyl(B.bm, G(x0, y0, z0 - .2), G(x0, y0, z0 + 1.3), .06, .06, 4); B.paint(vs, NOIR, .02)
        q = [B.bm.verts.new(G(x0, y0, z0 + .1)), B.bm.verts.new(G(x1, y1, z1 + .1)), B.bm.verts.new(G(x1, y1, z1 + 1.2)), B.bm.verts.new(G(x0, y0, z0 + 1.2))]
        B.bm.faces.new(q); B.paint(q, H('#4a4e54'), .02)


def panneau_danger(B, x, y, z0, ang):
    """[C : entrée signalée par un panneau à rayures] cadre de deux poteaux, panneau rayé jaune et noir (sans inscription)"""
    F = Frame(x, y, z0, ang)
    for s in (-1, 1): box(B, F, s * 1.6 - .1, s * 1.6 + .1, -.1, .1, -.3, 2.6, NOIR, .02)
    for k in range(8):
        u0 = -1.5 + k * .375
        quad(B, F, [(u0, .12, 1.6), (u0 + .375, .12, 1.6), (u0 + .375 + .2, .12, 2.4), (u0 + .2, .12, 2.4)], JAUNE if k % 2 == 0 else NOIR, .01)


def volcan_lave(B, x, y, z, r, rnd):
    """[C : volcan] cratère de lave vive, croûte sombre"""
    vs = [B.bm.verts.new(G(x + math.cos(a) * r, y + math.sin(a) * r, z)) for a in [k / 24 * 2 * math.pi for k in range(24)]]
    B.bm.faces.new(vs); B.paint(vs, LAVE, .04)
    for k in range(7):
        a = rnd.uniform(0, 6.28); rr = r * rnd.random() * .7
        vs = C.bm_ico(B.bm, G(x + math.cos(a) * rr, y + math.sin(a) * rr, z), .5, 1, (1, 1, .3), .3, k); B.paint(vs, CENDRE, .04)


def navire_pris(B, x, y, ang, L_, rnd):
    """[C : port plein de navires capturés] coque générique prise dans la glace, mâts nus, gangue de glace"""
    coque(B, x, y, .1, ang, L_, L_ * .3, L_ * .22, 1.0, H('#7a6048'))
    F = Frame(x, y, .1, ang)
    for v in (-L_ * .15, L_ * .2): box(B, F, -.05, .05, v - .05, v + .05, 0, L_ * .6, H('#5a4a3a'), .02)
    vs = C.bm_ico(B.bm, G(x, y, -.1), L_ * .6, 1, (1.0, .5, .25), .2, 3); B.paint(vs, H('#d8eef8'), .03)


def sapin_givre(B, x, y, z, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + .5 * s), .07 * s, .06 * s, 5); B.paint(vs, H('#5a4a40'), .03)
    for k in range(3):
        vs = C.bm_cyl(B.bm, G(x, y, z + (.4 + k * .5) * s), G(x, y, z + (1.2 + k * .5) * s), (.55 - k * .14) * s, .02, 7); B.paint(vs, C.mix(H('#e8f2f8'), H('#5a7a7a'), .3 + .2 * k), .04)


def tronc_calcine(B, x, y, z, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x + rnd.uniform(-.2, .2), y + rnd.uniform(-.2, .2), z + 1.6 * s), .1 * s, .04 * s, 5); B.paint(vs, H('#241c18'), .03)
