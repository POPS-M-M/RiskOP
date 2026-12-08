"""RISK OP — kit TOTLAND / Whole Cake Island (refonte 08/12/2026, DA actuelle : volumes facettés, couleurs franches).
[C] bâtiments-gâteaux gigantesques ; Whole Cake Chateau, plus grand bâtiment-gâteau, surmonté de grands poteaux en forme de bougies ;
Sweet City, bâtiments en bonbons et biscuits ; Seducing Woods (arbres, sucettes) ; cascade de jus de pomme ; maison de Brûlée
(moulin à eau, murs de biscuit, grand miroir) ; rive de meringue ; structures de corail de la baie de l'est ; bâtiment-gâteau sombre
(One Piece Wiki « Totland » ; Sportskeeda Wiki « Whole Cake Island », consultés le 08/12/2026).
[I] formes, couleurs, proportions. Aucun personnage, aucun objet vivant à visage (homies), aucune lettre, aucun emblème, aucun navire.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
from mathutils import Vector, noise
import rk_common as C
from rk_port import Frame, box, quad, prism_x
from rk_retrofutur import revolve, coupole
from rk_zou import tube, courbe

H = C.hexc
G = C.g2b
CREME, CREME2, ROSE, ROSE2, FRAISE = H('#fff4e6'), H('#f6e2cc'), H('#f6a8c8'), H('#e87aa8'), H('#e03a50')
CHOCO, CHOCO2, BISCUIT, BISCUIT2, MENTHE = H('#7a4a32'), H('#5a3424'), H('#e0b070'), H('#c89050'), H('#a8e0c8')
CITRON, LILAS, CIEL, ORANGE, VERT_P = H('#f8e070'), H('#c8a8e8'), H('#9ad0f0'), H('#f8a050'), H('#b0e090')
FLAMME, OR, VITRE = H('#ffd040'), H('#e8b830'), H('#5a3a5a')
GLACAGES = [ROSE, MENTHE, CITRON, LILAS, CIEL, CREME]
CORPS = [BISCUIT, CHOCO, ROSE2, CREME2, H('#f0c8a0')]
JUS = {'jus': H('#f8a838'), 'melon': H('#a0d870'), 'lac': H('#f0b060'), 'pomme': H('#f0d060')}


def gouttes(B, x, y, z, r, col, n=16, amp=.45):
    """bord de glaçage qui coule : couronne en dents irrégulières"""
    top = [B.bm.verts.new(G(x + math.cos(k / n * 2 * math.pi) * r * 1.03, y + math.sin(k / n * 2 * math.pi) * r * 1.03, z + .02)) for k in range(n)]
    bot = [B.bm.verts.new(G(x + math.cos((k + .5) / n * 2 * math.pi) * r * 1.03, y + math.sin((k + .5) / n * 2 * math.pi) * r * 1.03,
                            z - amp * (.45 + .55 * abs(math.sin(k * 2.3))))) for k in range(n)]
    for k in range(n):
        B.bm.faces.new((top[k], top[(k + 1) % n], bot[k]))
    B.paint(top + bot, col, .03)


def etage(B, x, y, z, r, h, corps, glace, n=16, fenetres=0, rnd=None):
    """étage de gâteau : corps cylindrique facetté, dessus glacé, coulures, bourrelets de crème, fenêtres"""
    revolve(B, x, y, [(r, z), (r, z + h)], corps, n, False)
    revolve(B, x, y, [(r * 1.03, z + h), (r * 1.03, z + h + .12), (0, z + h + .14)], glace, n, False)
    gouttes(B, x, y, z + h, r, glace, n)
    nd = int(n * .75) if r > 1.4 else 0                                        # bourrelets de crème : grands gâteaux seulement
    for k in range(nd):
        a = k / nd * 2 * math.pi
        B.paint(C.bm_ico(B.bm, G(x + math.cos(a) * r * .98, y + math.sin(a) * r * .98, z + .12), .16 * max(1, r * .35), 1), CREME, .03)
    for k in range(fenetres):
        a = k / fenetres * 2 * math.pi + .2; F = Frame(x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, z, a)
        for zz in ([h * .5] if h < 2 else [h * .3, h * .65]):
            quad(B, F, [(-.2, .03, zz - .22), (.2, .03, zz - .22), (.2, .03, zz + .2), (0, .03, zz + .32), (-.2, .03, zz + .2)], VITRE, .02)


def bougie(B, x, y, z, h, r, col):
    """[C : poteaux en forme de bougies] bougie torsadée à rayures, mèche et flamme"""
    revolve(B, x, y, [(r, z), (r, z + h)], lambda co: col if math.sin(co.z * 2.6 + math.atan2(co.y + y, co.x - x) * 2) > 0 else CREME, 8, True)
    revolve(B, x, y, [(.04, z + h), (.04, z + h + .25)], CHOCO2, 4, False)
    B.paint(C.bm_ico(B.bm, G(x, y, z + h + .55), 1, 1, (.28, .28, .55)), FLAMME, .02)


def chateau(B, Bl, x, y, z0, R_, face):
    """[C : Whole Cake Chateau, plus grand bâtiment-gâteau, bougies au sommet] quatre étages, fraises, escalier vers la ville"""
    tiers = [(R_, 3.0, ROSE2, CREME), (R_ * .76, 2.8, CREME2, ROSE), (R_ * .54, 2.6, CHOCO, CREME), (R_ * .34, 2.2, ROSE, CREME)]
    z = z0
    for k, (r, h, c, g) in enumerate(tiers):
        etage(B, x, y, z, r, h, c, g, 24 if k < 2 else 18, 14 - 3 * k); z += h + .14
        for j in range(8 - k):                                                              # fraises sur le rebord [I]
            a = j / (8 - k) * 2 * math.pi + k * .3; rr = (r + (tiers[k + 1][0] if k < 3 else 0)) / 2
            if k < 3: B.paint(C.bm_ico(B.bm, G(x + math.cos(a) * rr, y + math.sin(a) * rr, z + .3), 1, 1, (.38, .38, .48)), FRAISE, .04)
    for j in range(6):                                                                      # couronne de bougies
        a = j / 6 * 2 * math.pi; bougie(Bl, x + math.cos(a) * R_ * .22, y + math.sin(a) * R_ * .22, z, 3.2, .28, [ROSE2, CIEL, CITRON, MENTHE, LILAS, ORANGE][j])
    bougie(Bl, x, y, z, 5.0, .42, FRAISE)
    # grand escalier de crème vers Sweet City
    F = Frame(x + math.cos(face) * R_, y + math.sin(face) * R_, z0, face)
    for k in range(8): box(B, F, -1.4, 1.4, k * .45, k * .45 + .5, -.2, 3.0 - k * .37, CREME if k % 2 else CREME2, .03)
    box(B, F, -.8, .8, -.1, .05, 0, 2.2, CHOCO2, .02)                                         # porte
    return z + 5.6


def maison_gateau(B, x, y, z0, s, rnd):
    """maison-gâteau ronde à deux étages, toit de crème et cerise [C : bâtiments-gâteaux ; formes I]"""
    c = CORPS[rnd.randrange(5)]; g = GLACAGES[rnd.randrange(6)]
    etage(B, x, y, z0 - .3, s, 1.2, c, g, 10, 3)
    etage(B, x, y, z0 + 1.04, s * .7, .8, CORPS[rnd.randrange(5)], GLACAGES[rnd.randrange(6)], 10, 0)
    B.paint(C.bm_ico(B.bm, G(x, y, z0 + 2.15), .28 * s + .1, 1), FRAISE, .03)


def maison_biscuit(B, x, y, z0, ang, w, d, etages, rnd):
    """[C : bâtiments en biscuits] murs de biscuit, toit en chocolat, bordures de glaçage"""
    F = Frame(x, y, z0, ang); h = .8 * etages + .3
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, h, BISCUIT if rnd.random() < .6 else H('#e8c890'), .05)
    for u in (-w / 2, w / 2):
        for v in (-d / 2, d / 2): box(B, F, u - .08, u + .08, v - .08, v + .08, -.4, h + .05, BISCUIT2, .03)
    for e in range(etages):
        for u in ((-w * .25, w * .25) if w > 1 else (0,)):
            if e == 0 and abs(u) < .2: continue
            quad(B, F, [(u - .13, d / 2 + .02, e * .8 + .2), (u + .13, d / 2 + .02, e * .8 + .2), (u + .13, d / 2 + .02, e * .8 + .55), (u - .13, d / 2 + .02, e * .8 + .55)], VITRE, .02)
    quad(B, F, [(-.15, d / 2 + .02, 0), (.15, d / 2 + .02, 0), (.15, d / 2 + .02, .5), (-.15, d / 2 + .02, .5)], CHOCO2, .02)
    prism_x(B, F, -w / 2 - .12, w / 2 + .12, -d / 2 - .12, d / 2 + .12, h, .5 + .1 * w, CHOCO if rnd.random() < .6 else CHOCO2)
    box(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .1, d / 2 + .1, h - .08, h + .02, GLACAGES[rnd.randrange(6)], .03)


def maison_bonbon(B, x, y, z0, ang, w, d, etages, rnd):
    """[C : bâtiments en bonbons] maison pastel, tourelle-berlingot rayée, toit en dôme de guimauve"""
    F = Frame(x, y, z0, ang); h = .75 * etages + .3; c = GLACAGES[rnd.randrange(6)]
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, h, c, .05)
    for u in ((-w * .25, w * .25) if w > 1 else (0,)):
        quad(B, F, [(u - .12, d / 2 + .02, h * .45), (u + .12, d / 2 + .02, h * .45), (u + .12, d / 2 + .02, h * .8), (u - .12, d / 2 + .02, h * .8)], VITRE, .02)
    quad(B, F, [(-.15, d / 2 + .02, 0), (.15, d / 2 + .02, 0), (.15, d / 2 + .02, .5), (-.15, d / 2 + .02, .5)], CHOCO2, .02)
    p = F.p(0, 0, h); coupole(B, p.x, -p.y, z0 + h, min(w, d) * .55, CREME if c != CREME else ROSE, 8, 3, .8)
    p = F.p(w / 2, -d / 2, 0); col = [FRAISE, CIEL, MENTHE, ORANGE][rnd.randrange(4)]
    revolve(B, p.x, -p.y, [(.3, z0 - .3), (.3, z0 + h + .5)], lambda co: col if math.sin(co.z * 5) > 0 else CREME, 8, False)
    revolve(B, p.x, -p.y, [(.38, z0 + h + .5), (0, z0 + h + 1.3)], col, 8, False)


def sucette(B, x, y, z, s, rnd):
    """sucette géante : bâton, disque en spirale bicolore"""
    revolve(B, x, y, [(.07 * s, z - .2), (.07 * s, z + 2.0 * s)], CREME, 5, False)
    c1, c2 = [(FRAISE, CREME), (CIEL, CREME), (MENTHE, ROSE), (CITRON, ORANGE)][rnd.randrange(4)]
    a0 = rnd.uniform(0, 3.14); F = Frame(x, y, z + 2.4 * s, a0); n = 10; r = .75 * s
    cen = B.bm.verts.new(F.p(0, 0, 0)); B.paint([cen], c1, .0)
    rim = [B.bm.verts.new(F.p(math.cos(k / n * 2 * math.pi) * r, 0, math.sin(k / n * 2 * math.pi) * r)) for k in range(n)]
    for k in range(n):
        f = B.bm.faces.new((cen, rim[k], rim[(k + 1) % n])); B.paint([rim[k]], c1 if k % 2 else c2, .0)


def barbe(B, x, y, z, s, rnd):
    """arbre-barbe à papa : bâton, boule facettée pastel"""
    revolve(B, x, y, [(.09 * s, z - .2), (.07 * s, z + 1.5 * s)], CREME2, 5, False)
    B.paint(C.bm_ico(B.bm, G(x, y, z + 1.9 * s), .85 * s, 1, (1, 1, .9), .22, x + y), [ROSE, CIEL, LILAS, MENTHE][rnd.randrange(4)], .06)


def sucre_orge(B, x, y, z, s, rnd):
    """sucre d'orge planté (canne rayée)"""
    a = rnd.uniform(0, 6.28); d = (math.cos(a) * .5 * s, math.sin(a) * .5 * s)
    pts = courbe([(x, y, z - .2), (x, y, z + 1.6 * s), (x + d[0], y + d[1], z + 2.1 * s), (x + 2 * d[0], y + 2 * d[1], z + 1.7 * s)], 3)
    tube(B, pts, lambda u: .13 * s, lambda co: FRAISE if math.sin(co.z * 7 + co.x * 3) > 0 else CREME, 6, .02)


def arbre_bois(B, x, y, z, s, rnd):
    """arbre des Seducing Woods (sans visage) : tronc de chocolat, houppier menthe et vert, fruits-bonbons"""
    revolve(B, x, y, [(.2 * s, z - .3), (.13 * s, z + 1.7 * s)], CHOCO, 6, False)
    for k in range(2):
        B.paint(C.bm_ico(B.bm, G(x + (k - .5) * .5 * s, y, z + (2.0 + .55 * k) * s), (.95 - .2 * k) * s, 1, (1, 1, .85), .2, x * y + k),
                [H('#5aa86a'), H('#78c07a'), H('#4a9a7a')][(k + int(x * 7)) % 3], .1)
    for k in range(3):
        a = rnd.uniform(0, 6.28); B.paint(C.bm_ico(B.bm, G(x + math.cos(a) * .8 * s, y + math.sin(a) * .8 * s, z + 2.0 * s), .14 * s, 0), GLACAGES[k], .0)


def cascade(B, x0, y0, z0, x1, y1, z1, w, col):
    """[C : cascade de jus de pomme] nappe inclinée et écume au pied"""
    ang = math.atan2(y1 - y0, x1 - x0); t = (-math.sin(ang) * w / 2, math.cos(ang) * w / 2); n = 6; rows = []
    for k in range(n + 1):
        u = k / n; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; z = z0 + (z1 - z0) * (u ** .5)
        rows.append((B.bm.verts.new(G(x + t[0], y + t[1], z)), B.bm.verts.new(G(x - t[0], y - t[1], z))))
    for k in range(n): B.bm.faces.new((rows[k][0], rows[k + 1][0], rows[k + 1][1], rows[k][1]))
    B.paint([v for r in rows for v in r], col, .06)
    for k in range(5): B.paint(C.bm_ico(B.bm, G(x1 + (k - 2) * w * .2, y1, z1 + .1), .4, 1, (1, 1, .5)), CREME, .03)


def moulin(B, x, y, z0, ang, rnd):
    """[C : maison de Brûlée, moulin à eau, murs de biscuit, grand miroir] (formes I)"""
    F = Frame(x, y, z0, ang)
    box(B, F, -1.3, 1.3, -1.0, 1.0, -.4, 1.9, BISCUIT); prism_x(B, F, -1.5, 1.5, -1.2, 1.2, 1.9, 1.2, CHOCO2)
    quad(B, F, [(-.45, 1.02, .4), (.45, 1.02, .4), (.45, 1.02, 1.5), (-.45, 1.02, 1.5)], H('#d8e8f0'), .02)    # grand miroir
    box(B, F, -.55, .55, 1.0, 1.06, .3, 1.6, OR, .02)
    c = F.p(1.55, 0, .9); n = 10
    for k in range(n):
        a = k / n * 2 * math.pi; p = Frame(c.x, -c.y, c.z, ang)
        box(B, p, -.08, .08, math.cos(a) * .9 - .25, math.cos(a) * .9 + .25, math.sin(a) * .9 - .08, math.sin(a) * .9 + .08, BISCUIT2, .03)
    box(B, Frame(c.x, -c.y, c.z, ang), -.1, .1, -.15, .15, -.15, .15, CHOCO2, .02)


def meringue(B, x, y, z, s):
    """[C : rive couverte de meringue] tourbillon blanc pointu"""
    revolve(B, x, y, [(.55 * s, z - .2), (.45 * s, z + .3 * s), (.3 * s, z + .6 * s), (0, z + 1.1 * s)], lambda co: C.mix(CREME, H('#f4dcc0'), .5 + .5 * math.sin(co.z * 9)), 7, False)


def corail(B, x, y, z, s, rnd):
    """[C : structures de corail de la baie de l'est] ramures rose corail"""
    col = [H('#f88a8a'), H('#f8b060'), H('#e870a8')][rnd.randrange(3)]
    for k in range(3):
        a = rnd.uniform(0, 6.28); d = (math.cos(a), math.sin(a))
        tube(B, courbe([(x, y, z - .3), (x + d[0] * .4 * s, y + d[1] * .4 * s, z + 1.0 * s), (x + d[0] * .9 * s, y + d[1] * .9 * s, z + 1.8 * s)], 3), lambda u: (.28 - .18 * u) * s, col, 6, .04)


def gateau_sombre(B, x, y, z0, R_):
    """[C : grand bâtiment-gâteau sombre au nord-ouest] gâteau au chocolat noir à trois étages"""
    z = z0
    for k, (f, h) in enumerate(((1, 2.2), (.72, 1.9), (.46, 1.6))):
        etage(B, x, y, z, R_ * f, h, CHOCO2, H('#3a2420'), 14, 8 - 2 * k); z += h + .14
    revolve(B, x, y, [(.3, z), (.3, z + 1.8)], H('#3a2420'), 6, True)
