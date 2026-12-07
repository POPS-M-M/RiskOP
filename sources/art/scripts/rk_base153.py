"""RISK OP — kit BASE DE LA MARINE D'EAST BLUE (Shells Town, île 52).
[C] mur autour de la base, cour avec un poteau, tour avec un balcon en haut (TV Tropes, « Recap / One Piece Romance Dawn Arc » ;
daddyjim.com, « 153rd Branch », consultés le 07/12/2026). La statue du capitaine n'est PAS représentée (personnage).
[I] formes et couleurs : enceinte blanche à chaperon bleu-gris, porte charretière, bâtiment principal blanc à toits bleus, tour
cylindrique à balcon en couronne et toit conique, cour sablée, poteau de bois ; aucune inscription ni aucun emblème.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port.
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, hip, prism_x, window

H = C.hexc
G = C.g2b
BLANC = H('#f2f0ea'); BLEU = H('#3c5f9e'); GRIS = H('#5a6a7a'); SOMBRE = H('#2e3440')


def enceinte(B, cx, cy, hw, hh, z, porte_u=0.0):
    """[C] mur autour de la base ; [I] mur blanc à chaperon, porte au sud"""
    for (x0, x1, y0, y1, sud) in ((cx - hw, cx + hw, cy + hh - .3, cy + hh, True), (cx - hw, cx + hw, cy - hh, cy - hh + .3, False),
                                  (cx - hw, cx - hw + .3, cy - hh, cy + hh, False), (cx + hw - .3, cx + hw, cy - hh, cy + hh, False)):
        if sud:
            for a, b in ((x0, cx + porte_u - 1.0), (cx + porte_u + 1.0, x1)):
                F = Frame((a + b) / 2, (y0 + y1) / 2, z, 0)
                box(B, F, y0 - (y0 + y1) / 2, y1 - (y0 + y1) / 2, a - (a + b) / 2, b - (a + b) / 2, -.8, 1.6, BLANC, .03)
                box(B, F, y0 - (y0 + y1) / 2 - .05, y1 - (y0 + y1) / 2 + .05, a - (a + b) / 2, b - (a + b) / 2, 1.6, 1.72, GRIS, .02)
        else:
            F = Frame((x0 + x1) / 2, (y0 + y1) / 2, z, 0)
            box(B, F, y0 - (y0 + y1) / 2, y1 - (y0 + y1) / 2, x0 - (x0 + x1) / 2, x1 - (x0 + x1) / 2, -.8, 1.6, BLANC, .03)
            box(B, F, y0 - (y0 + y1) / 2 - .05, y1 - (y0 + y1) / 2 + .05, x0 - (x0 + x1) / 2, x1 - (x0 + x1) / 2, 1.6, 1.72, GRIS, .02)
    Fp = Frame(cx + porte_u, cy + hh - .15, z, math.pi / 2)                  # piliers de porte
    for s in (-1.05, 1.05): box(B, Fp, s - .22, s + .22, -.25, .25, -.5, 2.3, BLANC, .03); box(B, Fp, s - .26, s + .26, -.29, .29, 2.3, 2.42, BLEU, .02)


def batiment(B, x, y, z, ang, w, d, etages=3):
    """[I] bâtiment principal blanc, rangées de fenêtres, toit à croupes bleu, porche"""
    F = Frame(x, y, z, ang); h = .9 * etages + .3
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.6, h, BLANC, .03)
    for e in range(etages):
        for k in range(int(w / .55)):
            u = -w / 2 + .35 + k * .55; window(B, F, u, d / 2, .45 + e * .9, .22, .4)
        box(B, F, -w / 2 - .03, w / 2 + .03, d / 2, d / 2 + .04, .3 + e * .9, .36 + e * .9, GRIS, .02)
    hip(B, F, -w / 2 - .2, w / 2 + .2, -d / 2 - .2, d / 2 + .2, h, .9, BLEU)
    box(B, F, -.8, .8, d / 2, d / 2 + .9, 1.2, 1.32, BLEU, .02)
    for s in (-.7, .7): box(B, F, s - .07, s + .07, d / 2 + .8, d / 2 + .9, 0, 1.2, BLANC, .02)
    quad(B, F, [(-.35, d / 2 + .01, 0), (.35, d / 2 + .01, 0), (.35, d / 2 + .01, 1.0), (-.35, d / 2 + .01, 1.0)], SOMBRE, .02)
    return h


def tour(B, x, y, z, h=10.0):
    """[C] tour de la base avec un balcon en haut ; [I] fût cylindrique blanc, bandeaux, balcon en couronne, salle haute, toit conique bleu"""
    vs = C.bm_cyl(B.bm, G(x, y, z - .6), G(x, y, z + h), 1.5, 1.3, 16); B.paint(vs, BLANC, .03)
    for k in range(3):
        zz = z + 2.5 + k * 2.6; vs = C.bm_cyl(B.bm, G(x, y, zz), G(x, y, zz + .14), 1.5 - .02 * k * 2.6, 1.5 - .02 * k * 2.6, 16); B.paint(vs, GRIS, .02)
        for j in range(4):
            a = j * math.pi / 2 + k * .4; r = 1.42 - .02 * (zz - z)
            F = Frame(x + math.cos(a) * r, y + math.sin(a) * r, zz + .4, a); box(B, F, -.15, .15, 0, .05, 0, .55, SOMBRE, .02)
    vs = C.bm_cyl(B.bm, G(x, y, z + h), G(x, y, z + h + .2), 2.3, 2.3, 20); B.paint(vs, GRIS, .02)          # balcon
    for k in range(20):
        a = k / 20 * 2 * math.pi
        vs = C.bm_cyl(B.bm, G(x + math.cos(a) * 2.2, y + math.sin(a) * 2.2, z + h + .2), G(x + math.cos(a) * 2.2, y + math.sin(a) * 2.2, z + h + .8), .04, .04, 4); B.paint(vs, BLANC, .02)
    vs = C.bm_tube(B.bm, [G(x + math.cos(k / 24 * 2 * math.pi) * 2.2, y + math.sin(k / 24 * 2 * math.pi) * 2.2, z + h + .8) for k in range(25)], lambda t: .05, 4); B.paint(vs, BLANC, .02)
    vs = C.bm_cyl(B.bm, G(x, y, z + h + .2), G(x, y, z + h + 2.0), 1.25, 1.25, 16); B.paint(vs, BLANC, .03)
    for k in range(6):
        a = k / 6 * 2 * math.pi; F = Frame(x + math.cos(a) * 1.26, y + math.sin(a) * 1.26, z + h + .7, a); box(B, F, -.2, .2, 0, .05, 0, .7, SOMBRE, .02)
    vs = C.bm_cyl(B.bm, G(x, y, z + h + 2.0), G(x, y, z + h + 3.6), 1.6, .05, 16); B.paint(vs, BLEU, .03)
    vs = C.bm_cyl(B.bm, G(x, y, z + h + 3.6), G(x, y, z + h + 4.6), .03, .03, 4); B.paint(vs, H('#d8d8d8'))
    return z + h + 4.6


def poteau(B, x, y, z):
    """[C] poteau de la cour ; [I] pieu de bois seul (sans traverse, pour ne pas évoquer une croix), cordes"""
    vs = C.bm_cyl(B.bm, G(x, y, z - .3), G(x, y, z + 2.0), .1, .09, 6); B.paint(vs, H('#7a5634'), .04)
    vs = C.bm_cyl(B.bm, G(x, y, z + .8), G(x, y, z + 1.0), .14, .14, 6); B.paint(vs, H('#c8b080'), .03)


def caserne(B, x, y, z, ang, w, d):
    """[I] dortoir bas des marins"""
    F = Frame(x, y, z, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.6, 1.1, BLANC, .03)
    for k in range(int(w / .5)): window(B, F, -w / 2 + .3 + k * .5, d / 2, .4, .2, .35)
    prism_x(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .1, d / 2 + .1, 1.1, .5, BLEU)


def canon(B, x, y, z, ang):
    F = Frame(x, y, z, ang)
    box(B, F, -.25, .25, -.3, .3, 0, .25, H('#6a4a30'), .03)
    vs = C.bm_cyl(B.bm, F.p(0, -.2, .35), F.p(0, .8, .42), .12, .09, 8); B.paint(vs, SOMBRE, .02)
