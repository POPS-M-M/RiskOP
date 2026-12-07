"""RISK OP — kit VILLE EN TERRASSES (Lulusia, île 31, montrée avant sa destruction).
[C] royaume de Paradise anéanti par des rayons tombés du ciel (ComicBook.com, consulté le 06/12/2026). [I] tout l'aspect : murs de
soutènement des paliers, maisons de pierre claire à toits bleu-vert, palais à coupoles de cuivre vert, grand escalier, fort de guet.
Aucun personnage, aucun emblème, aucune inscription, aucun navire identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, hip, prism_x, maison as maison_port
from rk_retrofutur import revolve, coupole

H = C.hexc
G = C.g2b
PIERRE, PIERRE2, CUIVRE, CUIVRE2, VITRE = H('#e4dccb'), H('#c8bea8'), H('#5aa88a'), H('#3e8a70'), H('#33495e')


def mur_palier(B, cx, cy, r, z_bas, z_haut, ok, n=None):
    """[I] mur de soutènement circulaire d'un palier, couronné d'un parapet"""
    n = n or int(2 * math.pi * r / .8)
    for k in range(n):
        a = (k + .5) / n * 2 * math.pi; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        if not ok(x, y): continue
        F = Frame(x, y, 0, a)
        box(B, F, -r * math.pi / n - .02, r * math.pi / n + .02, -.15, .25, z_bas - .6, z_haut + .05, PIERRE2, .04)
        if k % 2 == 0: box(B, F, -.15, .15, -.15, .1, z_haut + .05, z_haut + .4, PIERRE, .02)


def escalier(B, x0, y0, x1, y1, z0, z1, w):
    n = max(4, int(abs(z1 - z0) / .25)); dx, dy = x1 - x0, y1 - y0; a = math.atan2(dy, dx)
    for k in range(n):
        t = k / n; F = Frame(x0 + dx * t, y0 + dy * t, 0, a)
        box(B, F, -w / 2, w / 2, 0, math.hypot(dx, dy) / n + .02, z0 - .4, z0 + (z1 - z0) * (k + 1) / n, PIERRE, .03)


def palais(B, cx, cy, z0, rnd):
    """[I] palais : corps carré à colonnade, grande coupole centrale de cuivre vert, quatre coupoles d'angle, lanternon doré"""
    F = Frame(cx, cy, z0, math.pi)
    box(B, F, -3.2, 3.2, -3.2, 3.2, -.5, 3.2, PIERRE, .03)
    box(B, F, -3.3, 3.3, -3.3, 3.3, 3.2, 3.5, PIERRE2, .02)
    for side in range(4):
        Fs = Frame(cx, cy, z0, side * math.pi / 2)
        for k in range(7):
            u = -2.7 + k * .9
            vs = C.bm_cyl(B.bm, Fs.p(u, 3.35, 0), Fs.p(u, 3.35, 3.2), .14, .14, 8); B.paint(vs, H('#f2ece0'), .02)
            quad(B, Fs, [(u - .25, 3.21, 1.0), (u + .25, 3.21, 1.0), (u + .25, 3.21, 2.4), (u - .25, 3.21, 2.4)], VITRE, .02)
    revolve(B, cx, cy, [(2.1, z0 + 3.4), (2.1, z0 + 4.6)], PIERRE, 24, False)
    coupole(B, cx, cy, z0 + 4.6, 2.2, CUIVRE, 24, 6, 1.1)
    revolve(B, cx, cy, [(.35, z0 + 6.9), (.3, z0 + 7.6), (0, z0 + 8.1)], H('#d8b040'), 10)
    for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y = cx + su * 2.7, cy + sv * 2.7
        revolve(B, x, y, [(.7, z0 + 3.4), (.7, z0 + 4.4)], PIERRE, 12, False); coupole(B, x, y, z0 + 4.4, .75, CUIVRE2, 12, 4, 1.1)
    return z0 + 8.1


def maison(B, x, y, z0, ang, w, d, etages, rnd):
    """[I] maison de pierre claire, toit bleu-vert ou ardoise"""
    maison_port(B, x, y, z0, ang, w, d, etages, 'croupe' if rnd.random() < .6 else 'pignon', [PIERRE, H('#efe6d2'), H('#d8ccb4'), H('#f0e2c8')][rnd.randrange(4)],
                [CUIVRE2, H('#4a6a7a'), H('#5a6470'), H('#3e7a6a')][rnd.randrange(4)], rnd, hfloor=.85, balcon=rnd.random() < .3)


def fort(B, x, y, z0, ang, rnd):
    """[I] fort de guet : enceinte carrée basse, tour ronde coiffée de cuivre"""
    F = Frame(x, y, z0, ang)
    for s in (-1, 1):
        box(B, F, -2.0, 2.0, s * 1.8 - .25, s * 1.8 + .25, -.5, 1.2, PIERRE2, .03); box(B, F, s * 1.8 - .25, s * 1.8 + .25, -2.0, 2.0, -.5, 1.2, PIERRE2, .03)
    revolve(B, x, y, [(1.0, z0 - .4), (.9, z0 + 4.0)], PIERRE, 14, False)
    revolve(B, x, y, [(1.15, z0 + 4.0), (0, z0 + 5.6)], CUIVRE2, 14)
