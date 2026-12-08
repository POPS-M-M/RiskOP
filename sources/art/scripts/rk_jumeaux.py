"""RISK OP — kit CAP DES JUMEAUX (île 45).
[C] phare tenu par Crocus au pied de Reverse Mountain, Red Line en fond (Sportskeeda Wiki, « Twin Cape in One Piece », consulté le 06/12/2026).
[C?] petit jardin au parasol et à la chaise longue près du phare, maisonnette ; caps rocheux.
[I] forme du phare (tour blanche ronde, galerie, lanterne, dôme rouge), paroi de la Red Line en strates rouges, rochers rouges,
canal de descente à bourrelets d'écume, maisons de marins.
Aucun personnage, animal, emblème ni inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port.
"""
import math
import rk_common as C
from rk_port import Frame, box, prism_x, hip, window

H = C.hexc
G = C.g2b
BLANC = H('#f4f0e6')
ROUGE = [H('#b4432e'), H('#9a3626'), H('#c85a3a'), H('#7e2c20')]
TOITS = [H('#c8553a'), H('#3a6a8a'), H('#5a7a4a'), H('#a8743e')]
MURS = [H('#efe4cc'), H('#e4d4b4'), H('#f2ece0')]


def phare(B, x, y, z0):
    """[C] phare ; [I] tour ronde blanche légèrement conique, bandeau rouge, galerie à garde-corps, lanterne vitrée, dôme rouge"""
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .6), G(x, y, z0 + .4), 2.2, 2.0, 16); B.paint(vs, H('#9a8e7c'), .05)        # socle de pierre
    h = 9.0
    for k in range(3):
        a, b = z0 + .4 + k * h / 3, z0 + .4 + (k + 1) * h / 3
        r0, r1 = 1.35 - .18 * k, 1.35 - .18 * (k + 1)
        vs = C.bm_cyl(B.bm, G(x, y, a), G(x, y, b), r0, r1, 16); B.paint(vs, ROUGE[0] if k == 1 else BLANC, .02)
    zt = z0 + .4 + h
    for k in range(4):                                                                         # petites fenêtres de l'escalier
        a = k * math.pi / 2 + .4; zz = z0 + 2 + k * 2.0; r = 1.32 - .055 * (zz - z0)
        F = Frame(x + math.cos(a) * r, y + math.sin(a) * r, zz, a)
        box(B, F, -.14, .14, -.02, .04, 0, .4, H('#3a4450'), .02)
    vs = C.bm_cyl(B.bm, G(x, y, zt), G(x, y, zt + .18), 1.3, 1.3, 16); B.paint(vs, H('#3a3a40'), .02)            # galerie
    for k in range(16):
        a = k / 16 * 2 * math.pi
        vs = C.bm_cyl(B.bm, G(x + math.cos(a) * 1.25, y + math.sin(a) * 1.25, zt + .18), G(x + math.cos(a) * 1.25, y + math.sin(a) * 1.25, zt + .6), .03, .03, 4); B.paint(vs, H('#2e2e34'), .02)
    vs = C.bm_tube(B.bm, [G(x + math.cos(k / 24 * 2 * math.pi) * 1.25, y + math.sin(k / 24 * 2 * math.pi) * 1.25, zt + .6) for k in range(25)], lambda t: .035, 4); B.paint(vs, H('#2e2e34'), .02)
    vs = C.bm_cyl(B.bm, G(x, y, zt + .18), G(x, y, zt + 1.4), .75, .75, 12); B.paint(vs, H('#ffe4a0'), .02)      # lanterne
    for k in range(6):
        a = k / 6 * 2 * math.pi
        vs = C.bm_cyl(B.bm, G(x + math.cos(a) * .77, y + math.sin(a) * .77, zt + .18), G(x + math.cos(a) * .77, y + math.sin(a) * .77, zt + 1.4), .04, .04, 4); B.paint(vs, H('#2e2e34'), .02)
    vs = C.bm_ico(B.bm, G(x, y, zt + 1.4), .85, 2, (1, 1, .7)); B.paint(vs, ROUGE[0], .03)
    for v in vs: v.co.z = max(v.co.z, zt + 1.4)
    vs = C.bm_cyl(B.bm, G(x, y, zt + 1.9), G(x, y, zt + 2.5), .06, .02, 6); B.paint(vs, H('#2e2e34'), .02)
    return zt + 2.5


def maisonnette(B, x, y, z0, ang, rnd):
    """[C?] petite maison accolée au phare ; [I] murs blancs, toit rouge"""
    F = Frame(x, y, z0, ang)
    box(B, F, -1.1, 1.1, -.8, .8, -.5, 1.4, BLANC, .04); prism_x(B, F, -1.25, 1.25, -.95, .95, 1.4, .8, ROUGE[2])
    window(B, F, -.5, .8, .6, .3, .4); window(B, F, .5, .8, .6, .3, .4)
    box(B, F, -.18, .18, .8, .84, -.1, .9, H('#5a3a2a'), .02)
    vs = C.bm_cyl(B.bm, F.p(.7, -.4, 1.6), F.p(.7, -.4, 2.6), .14, .14, 6); B.paint(vs, H('#8a7a6a'), .03)


def jardin(B, x, y, z, ang, rnd):
    """[C?] jardin du gardien : parasol rayé, chaise longue, table, carrés de fleurs, clôture basse [I]"""
    F = Frame(x, y, z, ang)
    vs = C.bm_cyl(B.bm, F.p(0, 0, 0), F.p(0, 0, 1.9), .04, .04, 6); B.paint(vs, H('#e8e0d0'), .02)
    for k in range(8):                                                                          # toile en 8 pans alternés
        a0, a1 = k / 8 * 2 * math.pi, (k + 1) / 8 * 2 * math.pi
        p = [F.p(0, 0, 2.1), F.p(math.cos(a0) * 1.4, math.sin(a0) * 1.4, 1.6), F.p(math.cos(a1) * 1.4, math.sin(a1) * 1.4, 1.6)]
        vs = [B.bm.verts.new(q) for q in p]; B.bm.faces.new(vs); B.paint(vs, [H('#e04a3a'), H('#f6f0e4')][k % 2], .02)
    box(B, F, .3, .75, -.9, .5, .25, .32, H('#2e5a8a'), .03)                                     # chaise longue
    quad(B, F, [(.3, .5, .32), (.75, .5, .32), (.75, .85, .75), (.3, .85, .75)], H('#2e5a8a'), .03)
    for su in (.33, .72):
        for sv in (-.85, .45): box(B, F, su - .03, su + .03, sv - .03, sv + .03, 0, .28, H('#d8d8d8'), .02)
    vs = C.bm_cyl(B.bm, F.p(-.6, .2, 0), F.p(-.6, .2, .55), .05, .05, 6); B.paint(vs, H('#d8d8d8'))
    vs = C.bm_cyl(B.bm, F.p(-.6, .2, .55), F.p(-.6, .2, .6), .35, .35, 12); B.paint(vs, BLANC, .02)
    for k in range(6):
        a = k / 6 * 2 * math.pi + .3; px, py = math.cos(a) * 2.3, math.sin(a) * 2.3
        box(B, F, px - .45, px + .45, py - .3, py + .3, -.1, .12, H('#6a4a30'), .04)
        for j in range(3):
            vs = C.bm_ico(B.bm, F.p(px + (j - 1) * .28, py, .22), .13, 1); B.paint(vs, [H('#f0c838'), H('#e8607a'), H('#f4f0f0'), H('#8a6ad8')][(k + j) % 4], .08)


def quad(B, F, pts, col, var=.05):
    vs = [B.bm.verts.new(F.p(*p)) for p in pts]; B.bm.faces.new(vs); B.paint(vs, col, var)


def maison(B, x, y, z0, ang, w, d, rnd):
    """[I] maison de marins : murs chaulés, toit à deux pans coloré, petite fenêtre"""
    F = Frame(x, y, z0, ang); mur = MURS[rnd.randrange(3)]; toit = TOITS[rnd.randrange(4)]
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.5, 1.05, mur, .05)
    prism_x(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .1, d / 2 + .1, 1.05, d * .5, toit)
    window(B, F, -w / 4, d / 2, .45, .22, .3); box(B, F, w / 6 - .15, w / 6 + .15, d / 2, d / 2 + .02, -.1, .7, H('#4a3426'), .02)


def entrepot(B, x, y, z0, ang, w, d, rnd):
    """[I] entrepôt de vivres pour la traversée : bois, portes larges, tonneaux"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.5, 1.4, H('#9a6a42'), .05)
    prism_x(B, F, -w / 2 - .08, w / 2 + .08, -d / 2 - .08, d / 2 + .08, 1.4, d * .4, H('#5a4a3e'))
    box(B, F, -.4, .4, d / 2, d / 2 + .03, -.1, 1.0, H('#5a3a24'), .02)
    for k in range(3):
        px, py = F.x + (w / 2 + .35) * F.t[0] + (k * .5 - .5) * F.f[0], F.y + (w / 2 + .35) * F.t[1] + (k * .5 - .5) * F.f[1]
        vs = C.bm_cyl(B.bm, G(px, py, z0 - .1), G(px, py, z0 + .5), .2, .2, 8); B.paint(vs, H('#8a5a36'), .04)


def rocher_rouge(B, x, y, z, s, rnd):
    """[I] rocher rouge en strates (aperçu 2.5D « redrock »)"""
    n = 2 + rnd.randrange(2)
    for k in range(n):
        r = s * (1 - k * .28)
        vs = C.bm_ico(B.bm, G(x + rnd.uniform(-.2, .2) * s, y + rnd.uniform(-.2, .2) * s, z + k * s * .55), r, 1, (1.15, 1, .6), .18, rnd.random() * 9)
        B.paint(vs, ROUGE[(k + rnd.randrange(4)) % 4], .06)


def bourrelets(B, pts, zg):
    """[I] bourrelets d'écume sur le canal de descente"""
    for x0, x1, y in pts:
        z = zg((x0 + x1) / 2, y) + .08
        vs = C.bm_tube(B.bm, [G(x0 + (x1 - x0) * k / 6, y + .25 * math.sin(k * 1.3), z) for k in range(7)], lambda t: .14, 5); B.paint(vs, H('#f4fbff'), .03)
