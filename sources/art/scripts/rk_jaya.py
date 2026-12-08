"""RISK OP — kit MOCK TOWN (Jaya, île 39).
[C] Mock Town : toits rappelant les toits thaïs à pentes, nombreuses fenêtres rondes de style chinois ; maison de brique de Cricket,
moitié de maison masquée par un grand contreplaqué en forme de château (One Piece Wiki, « Jaya », consulté le 06/12/2026).
[I] formes et couleurs : enduits clairs, toits rouges et verts à double pente superposée et épis relevés ; contreplaqué peint gris
clair à créneaux, sans aucune inscription.
Aucun personnage, aucun emblème, aucune inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x

H = C.hexc
G = C.g2b
MURS = [H('#f2e8d4'), H('#e8d6b0'), H('#f0dcc0'), H('#e2cfa8'), H('#d8e2d0')]
TOITS = [H('#b8402e'), H('#2e7a5a'), H('#c8642e'), H('#a8342a')]
BOIS = H('#6a4a32')
BRIQUE = [H('#a8583e'), H('#9a4e36'), H('#b6684a')]
CONTRE = [H('#c8c4bc'), H('#b4b0a8'), H('#a09c94')]


def rond(B, F, u, v, z, r, col=H('#2a2a30')):
    """fenêtre ronde (disque à 10 côtés) sur la face v"""
    vs = [B.bm.verts.new(F.p(u + math.cos(k / 10 * 2 * math.pi) * r, v + .02, z + math.sin(k / 10 * 2 * math.pi) * r)) for k in range(10)]
    B.bm.faces.new(vs); B.paint(vs, col, .02)
    vs = [B.bm.verts.new(F.p(u + math.cos(k / 10 * 2 * math.pi) * r * 1.25, v + .01, z + math.sin(k / 10 * 2 * math.pi) * r * 1.25)) for k in range(10)]
    B.bm.faces.new(vs); B.paint(vs, H('#8a5a3a'), .02)


def toit_thai(B, F, u0, u1, v0, v1, z, col):
    """[C toits « thaïs » à pentes] deux pans raides superposés, pignons en retrait, épis relevés aux extrémités du faîtage"""
    d = v1 - v0; prism_x(B, F, u0 - .12, u1 + .12, v0 - .15, v1 + .15, z, d * .5, col)
    prism_x(B, F, u0 + .15, u1 - .15, v0 + d * .18, v1 - d * .18, z + d * .32, d * .55, col)
    zt = z + d * .32 + d * .55
    for u in (u0 + .15, u1 - .15):
        s = 1 if u > 0 else -1
        vs = C.bm_cyl(B.bm, F.p(u, (v0 + v1) / 2, zt - .02), F.p(u + s * .22, (v0 + v1) / 2, zt + .32), .05, .01, 4); B.paint(vs, H('#e0b040'), .03)
    return zt


def maison(B, x, y, z0, ang, w, d, rnd, etages=1):
    """[C] maison de Mock Town : enduit, fenêtres rondes, toit à pentes superposées"""
    F = Frame(x, y, z0, ang); h = .8 + .75 * etages
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, h, MURS[rnd.randrange(5)], .05)
    for e in range(etages):
        for u in (-w / 4, w / 4): rond(B, F, u, d / 2, .55 + e * .75, .13)
    box(B, F, -.16, .16, d / 2, d / 2 + .02, -.1, .5, BOIS, .03)
    toit_thai(B, F, -w / 2, w / 2, -d / 2, d / 2, h, TOITS[rnd.randrange(4)])


def taverne(B, x, y, z0, ang, w, d, rnd):
    """[C] ville de pirates ; [I] grande taverne à deux niveaux, galerie de bois, toit à pentes superposées"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 2.2, MURS[rnd.randrange(5)], .05)
    box(B, F, -w / 2, w / 2, d / 2, d / 2 + .45, 1.05, 1.15, BOIS, .03)
    for k in range(5):
        u = -w / 2 + .1 + k * (w - .2) / 4; box(B, F, u - .04, u + .04, d / 2 + .38, d / 2 + .45, -.3, 1.6, BOIS, .03)
    box(B, F, -w / 2, w / 2, d / 2 + .38, d / 2 + .45, 1.5, 1.58, BOIS, .03)
    for u in (-w / 3, 0, w / 3):
        rond(B, F, u, d / 2, 1.65, .15); box(B, F, u - .18, u + .18, d / 2, d / 2 + .02, -.1, .7, H('#3a2a20'), .02)
    toit_thai(B, F, -w / 2, w / 2, -d / 2, d / 2, 2.2, TOITS[0])


def maison_cricket(B, x, y, z0, ang, rnd):
    """[C] demi-maison de brique et grand contreplaqué en forme de château tourné vers la mer (face v = mer)"""
    F = Frame(x, y, z0, ang)
    # demi-maison côté terre (v < 0) : murs de brique ouverts côté mer, planchers visibles
    box(B, F, -1.6, 1.6, -2.2, -2.0, -.4, 2.6, BRIQUE[0], .05)
    for s in (-1, 1): box(B, F, s * 1.6 - .1, s * 1.6 + .1, -2.2, -.2, -.4, 2.6, BRIQUE[1], .05)
    box(B, F, -1.6, 1.6, -2.2, -.2, 1.25, 1.35, BOIS, .03)
    prism_x(B, F, -1.7, 1.7, -2.3, -.1, 2.6, .9, TOITS[0])
    box(B, F, -.2, .2, -2.25, -2.15, -.1, .9, H('#3a2a20'), .02)
    # contreplaqué en forme de château, juste devant (v ≈ 0)
    col = CONTRE[0]; e = .08
    box(B, F, -3.2, 3.2, -.05, .05, -.4, 3.4, col, .03)                                   # courtine
    for k in range(9):
        u = -3.0 + k * .75; box(B, F, u - .18, u + .18, -.05, .05, 3.4, 3.75, col, .03)
    for s in (-1, 1):                                                                     # tours latérales
        box(B, F, s * 3.2 - .55, s * 3.2 + .55, -.05, .05, -.4, 4.8, CONTRE[1], .03)
        for k in range(3): box(B, F, s * 3.2 - .5 + k * .4, s * 3.2 - .32 + k * .4, -.05, .05, 4.8, 5.15, CONTRE[1], .03)
    box(B, F, -.8, .8, -.05, .05, -.4, 5.6, CONTRE[2], .03)                               # tour centrale
    quad(B, F, [(-.95, .06, 5.6), (.95, .06, 5.6), (0, .06, 6.9)], H('#7a6a8a'), .03)
    box(B, F, -.45, .45, .05, .08, -.3, 1.4, H('#4a4440'), .02)                           # porte peinte
    for u in (-2.2, -1.2, 1.2, 2.2): box(B, F, u - .12, u + .12, .05, .08, 2.0, 2.5, H('#4a4440'), .02)
    for s in (-1, 1): box(B, F, s * 2.4 - .1, s * 2.4 + .1, -1.0, -.05, -.4, 2.8, BOIS, .03)   # étais
    return 6.9
