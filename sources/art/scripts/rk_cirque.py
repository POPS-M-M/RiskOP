"""RISK OP — kit CHAPITEAU (Karai Bari, île 29).
[C] quartier général d'une entreprise de mercenaires pirates dans le Nouveau Monde, encerclé par une flotte de la Marine
(DaddyJim, « Buggy's Delivery », consulté le 06/12/2026). [C?] thème du cirque. [I] toutes les formes et couleurs : chapiteau
rayé, tentes, arène, panneaux d'affichage vierges, fanions sans motif.
Aucun personnage ni statue de personnage, aucun Jolly Roger, aucun emblème, aucune inscription, aucun navire identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x
from rk_retrofutur import revolve, torus

H = C.hexc
G = C.g2b
ROUGE, BLANC, JAUNE, BLEU, BOIS = H('#d83a2e'), H('#f6f0e2'), H('#f0b828'), H('#2e5aa8'), H('#8a6040')


def raye(B, cx, cy, prof, seg, c1, c2):
    """surface de révolution à bandes verticales alternées"""
    for k in range(seg):
        a0, a1 = k / seg * 2 * math.pi, (k + 1) / seg * 2 * math.pi; col = c1 if k % 2 == 0 else c2
        for j in range(len(prof) - 1):
            (r0, z0), (r1, z1) = prof[j], prof[j + 1]
            q = [B.bm.verts.new(G(cx + math.cos(a) * r, cy + math.sin(a) * r, z)) for a, r, z in ((a0, r0, z0), (a1, r0, z0), (a1, r1, z1), (a0, r1, z1))]
            B.bm.faces.new(q); B.paint(q, col, .02)


def chapiteau(B, cx, cy, z0, r, rnd):
    """[C? cirque ; I] grand chapiteau : mur rayé, toit en deux pentes à bandes rouges et blanches, mâts, fanions, entrée à auvent"""
    h1 = 2.4
    raye(B, cx, cy, [(r, z0 - .4), (r, z0 + h1)], 32, ROUGE, BLANC)
    raye(B, cx, cy, [(r + .3, z0 + h1), (r * .55, z0 + h1 + 2.6), (.4, z0 + h1 + 5.0)], 32, ROUGE, BLANC)
    torus(B, cx, cy, z0 + h1, r + .3, .12, JAUNE, 32, 4)
    tops = []
    for k in range(4):
        a = k / 4 * 2 * math.pi + math.pi / 4; px, py = cx + math.cos(a) * r * .5, cy + math.sin(a) * r * .5
        vs = C.bm_cyl(B.bm, G(px, py, z0), G(px, py, z0 + h1 + 4.2), .1, .08, 6); B.paint(vs, BOIS, .02)
    vs = C.bm_cyl(B.bm, G(cx, cy, z0 + h1 + 4.8), G(cx, cy, z0 + h1 + 7.2), .12, .08, 6); B.paint(vs, BOIS, .02)
    F = Frame(cx, cy, z0 + h1 + 6.6, 0); quad(B, F, [(0, 0, 0), (0, 1.4, .3), (0, 0, .6)], JAUNE, .02)
    for k in range(16):                                                                     # guirlande de fanions
        a = k / 16 * 2 * math.pi; x, y = cx + math.cos(a) * (r + .4), cy + math.sin(a) * (r + .4)
        p = [G(x, y, z0 + h1 + .1), G(x + math.cos(a + 1.57) * .3, y + math.sin(a + 1.57) * .3, z0 + h1 + .1), G(x + math.cos(a) * .35, y + math.sin(a) * .35, z0 + h1 - .4)]
        v3 = [B.bm.verts.new(q) for q in p]; B.bm.faces.new(v3); B.paint(v3, [JAUNE, BLEU, ROUGE][k % 3], .02)
    F = Frame(cx + r, cy, z0, 0)                                                            # entrée vers l'est
    box(B, F, -1.2, 1.2, -.2, 1.2, -.3, .05, H('#c8a878'), .03)
    quad(B, F, [(-.8, .01, 0), (.8, .01, 0), (.8, .01, 1.8), (0, .01, 2.2), (-.8, .01, 1.8)], H('#2a1a18'), .02)
    for s in (-1, 1): vs = C.bm_cyl(B.bm, F.p(s * 1.1, 1.3, 0), F.p(s * 1.1, 1.3, 2.4), .08, .08, 6); B.paint(vs, JAUNE, .02)
    quad(B, F, [(-1.3, .2, 2.3), (1.3, .2, 2.3), (1.3, 1.5, 2.0), (-1.3, 1.5, 2.0)], ROUGE, .02)
    return z0 + h1 + 7.2


def tente(B, x, y, z0, ang, s, rnd):
    """[I] tente de cirque : mur bas rayé, toit conique rayé, pointe"""
    c = [(ROUGE, BLANC), (BLEU, BLANC), (JAUNE, ROUGE), (H('#2a8a5a'), BLANC)][rnd.randrange(4)]
    raye(B, x, y, [(s, z0 - .3), (s, z0 + .6), (0, z0 + .6 + s * 1.3)], 10, *c)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + .6 + s * 1.3), G(x, y, z0 + .9 + s * 1.3), .04, .03, 4); B.paint(vs, BOIS, .02)


def arene(B, cx, cy, z0, r, rnd):
    """[I] arène d'entraînement : piste de sable, palissade, gradins de bois en couronne"""
    vs = [B.bm.verts.new(G(cx + math.cos(a) * r * .6, cy + math.sin(a) * r * .6, z0 + .05)) for a in [k / 32 * 2 * math.pi for k in range(32)]]
    B.bm.faces.new(vs); B.paint(vs, H('#e0c890'), .03)
    for j in range(3):
        rr = r * (.66 + j * .12); h = .35 + j * .35
        n = 36
        for k in range(n):
            a = k / n * 2 * math.pi; F = Frame(cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0, a)
            box(B, F, -rr * math.pi / n - .02, rr * math.pi / n + .02, -.2, .2, -.3, h, BOIS if j % 2 else H('#a87a50'), .03)


def panneau(B, x, y, z0, ang):
    """[I] panneau d'affichage des contrats, feuilles vierges"""
    F = Frame(x, y, z0, ang)
    for s in (-1, 1): box(B, F, s * .7 - .06, s * .7 + .06, -.06, .06, -.3, 1.6, BOIS, .02)
    box(B, F, -.85, .85, -.04, .04, .7, 1.5, H('#6a4a30'), .02)
    for k in range(4): quad(B, F, [(-.7 + k * .36, .05, .8), (-.42 + k * .36, .05, .8), (-.42 + k * .36, .05, 1.35), (-.7 + k * .36, .05, 1.35)], H('#f0e8d0'), .03)


def arbuste_sec(B, x, y, z, s, rnd):
    for k in range(3):
        a = rnd.uniform(0, 6.28); vs = C.bm_cyl(B.bm, G(x, y, z - .1), G(x + math.cos(a) * .4 * s, y + math.sin(a) * .4 * s, z + .9 * s), .05 * s, .02, 4); B.paint(vs, H('#6a5040'), .03)
    vs = C.bm_ico(B.bm, G(x, y, z + .7 * s), .35 * s, 1, (1, 1, .7), .2, rnd.random() * 9); B.paint(vs, H('#8a8a4a'), .06)
