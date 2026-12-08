"""RISK OP — kit VILLE BLANCHE (Flevance, île 41).
[C] arbres et herbe d'un blanc pur, bâtiments blancs, chemins de carreaux blancs ; hôpital comme une immense maison de ville clôturée de
grilles en fer forgé (Sportskeeda Wiki, « Flevance in One Piece », consulté le 06/12/2026).
[I] formes et couleurs : enduits blancs, toits gris-bleu pâle (comme l'aperçu 2.5D existant), fer forgé noir, arbres à couronne blanche.
Aucun personnage, emblème, inscription ni symbole religieux.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, prism_x, window, mansard

H = C.hexc
G = C.g2b
BLANC = [H('#fbfbfc'), H('#f1f2f5'), H('#e6e8ee')]
TOIT = [H('#b4c2d8'), H('#a4b4cc'), H('#c2cede')]   # un ton plus soutenu que l'aperçu 2.5D (#d9e2ee) pour la lisibilité [I]
FER = H('#2a2a30')


def maison(B, x, y, z0, ang, w, d, rnd, etages=1):
    """[C] bâtiment blanc ; [I] maison de ville à toit pentu gris-bleu, cheminée"""
    F = Frame(x, y, z0, ang); h = .8 + .8 * etages
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, h, BLANC[rnd.randrange(3)], .02)
    for e in range(etages):
        for u in (-w / 4, w / 4): window(B, F, u, d / 2, .5 + e * .8, .2, .34)
    prism_x(B, F, -w / 2 - .08, w / 2 + .08, -d / 2 - .08, d / 2 + .08, h, d * .6, TOIT[rnd.randrange(3)])
    box(B, F, w / 2 - .3, w / 2 - .1, -.1, .1, h, h + d * .6, BLANC[2], .02)


def ferme(B, x, y, z0, ang, w, d, rnd):
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 1.1, BLANC[1], .02)
    prism_x(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .1, d / 2 + .1, 1.1, d * .55, TOIT[2])
    box(B, F, w / 2 + .1, w / 2 + .9, -d / 3, d / 3, -.4, .7, BLANC[2], .02)
    prism_x(B, F, w / 2 + .05, w / 2 + .95, -d / 3 - .05, d / 3 + .05, .7, .4, TOIT[1])


def hopital(B, x, y, z0, ang, w, d, rnd):
    """[C] hôpital-école : immense maison de ville blanche, grilles de fer forgé ; [I] trois niveaux, toit mansardé, perron"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 3.0, BLANC[0], .02)
    for e in range(3):
        for k in range(6): window(B, F, -w / 2 + .35 + k * (w - .7) / 5, d / 2, .55 + e * .9, .22, .42)
    mansard(B, F, -w / 2 - .06, w / 2 + .06, -d / 2 - .06, d / 2 + .06, 3.0, 1.1, TOIT[1], TOIT[0])
    box(B, F, -.6, .6, d / 2, d / 2 + .6, -.4, .2, BLANC[2], .02)
    box(B, F, -.35, .35, d / 2, d / 2 + .02, .2, 1.0, H('#6a6a72'), .02)
    gx0, gx1, gy0, gy1 = -w / 2 - 1.0, w / 2 + 1.0, -d / 2 - .8, d / 2 + 1.6               # grille de fer forgé
    for (u0, v0), (u1, v1) in (((gx0, gy1), (-.7, gy1)), ((.7, gy1), (gx1, gy1)), ((gx1, gy1), (gx1, gy0)), ((gx1, gy0), (gx0, gy0)), ((gx0, gy0), (gx0, gy1))):
        L_ = math.hypot(u1 - u0, v1 - v0); n = max(1, int(L_ / .22))
        for k in range(n + 1):
            u = u0 + (u1 - u0) * k / n; v = v0 + (v1 - v0) * k / n
            box(B, F, u - .02, u + .02, v - .02, v + .02, -.2, .75, FER, .02)
        box(B, F, min(u0, u1) - .02, max(u0, u1) + .02, min(v0, v1) - .02, max(v0, v1) + .02, .62, .68, FER, .02)
    for s in (-1, 1): box(B, F, s * .7 - .1, s * .7 + .1, gy1 - .1, gy1 + .1, -.2, 1.0, BLANC[2], .02)


def arbre_blanc(B, x, y, z, s, rnd):
    """[C] arbre d'un blanc pur"""
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + .9 * s), .08 * s, .06 * s, 5); B.paint(vs, H('#c8c8cc'), .03)
    for k in range(2):
        vs = C.bm_ico(B.bm, G(x + (k - .5) * .25 * s, y, z + (1.1 + .35 * k) * s), (.6 - .15 * k) * s, 1, (1, 1, .9), .15, k); B.paint(vs, BLANC[k], .03)
