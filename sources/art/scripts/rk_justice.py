"""RISK OP — kit ÎLE JUDICIAIRE (Enies Lobby, île 21).
[C] ville de bâtiments bruns comme en argile, de hauteurs variées ; bâtiments judiciaires en marbre blanc à carrés vert jade et
fins liserés d'or ; tribunal ; deux tours de commande du pont-levis ; tour de la Justice, la plus haute ; porte principale, porte de
l'île ; gare du train des mers ; Portes de la Justice immenses, haut dans les airs ; cascade vers un vide noir
(One Piece Wiki, « Enies Lobby », consulté le 06/12/2026).
[I] toutes les formes, proportions et détails. Aucun emblème, aucune inscription, aucun personnage, aucun train identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip
from rk_retrofutur import torus, revolve, coupole

H = C.hexc
G = C.g2b
ARGILE = [H('#b07a52'), H('#a06a44'), H('#c08a60'), H('#946040'), H('#b88a68')]
MARBRE, MARBRE2, JADE, OR, VITRE = H('#f4f2ec'), H('#e4e2da'), H('#3aa07a'), H('#e0b850'), H('#3a4a5a')
ROCHE, BOIS = H('#6a6460'), H('#7a5a3e')


def argile(B, x, y, z0, ang, w, d, etages, rnd):
    """[C : bâtiments bruns comme en argile, hauteurs variées] murs lisses, angles arrondis par des contreforts, toit-terrasse à
    acrotère, petites fenêtres sombres, parfois un dôme bas"""
    F = Frame(x, y, z0, ang); he = .7; hz = he * etages; c = ARGILE[rnd.randrange(5)]
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, c, .05)
    box(B, F, -w / 2 - .04, w / 2 + .04, -d / 2 - .04, d / 2 + .04, hz, hz + .14, C.mix(c, (0, 0, 0, 1), .12), .03)
    for e in range(etages):
        for u in ((-w * .25, w * .25) if w > 1 else (0,)):
            if e == 0 and abs(u) < .2: continue
            quad(B, F, [(u - .09, d / 2 + .02, e * he + .25), (u + .09, d / 2 + .02, e * he + .25), (u + .09, d / 2 + .02, e * he + .5), (u - .09, d / 2 + .02, e * he + .5)], VITRE, .02)
    quad(B, F, [(-.14, d / 2 + .02, 0), (.14, d / 2 + .02, 0), (.14, d / 2 + .02, .45), (0, d / 2 + .02, .55), (-.14, d / 2 + .02, .45)], H('#4a3020'), .02)
    if rnd.random() < .2: coupole(B, x, y, z0 + hz + .1, min(w, d) * .35, C.mix(c, (1, 1, 1, 1), .15), 10, 4, .8)
    return hz + .2


def panneaux_jade(B, F, u0, u1, v, z0, z1, n):
    """carrés vert jade cernés d'or sur une façade de marbre"""
    du = (u1 - u0) / n
    for k in range(n):
        uc = u0 + (k + .5) * du; s = du * .32; zc = (z0 + z1) / 2
        quad(B, F, [(uc - s - .03, v + .015, zc - s - .03), (uc + s + .03, v + .015, zc - s - .03), (uc + s + .03, v + .015, zc + s + .03), (uc - s - .03, v + .015, zc + s + .03)], OR, .02)
        quad(B, F, [(uc - s, v + .025, zc - s), (uc + s, v + .025, zc - s), (uc + s, v + .025, zc + s), (uc - s, v + .025, zc + s)], JADE, .02)


def palais_justice(B, x, y, z0, rnd):
    """[C : bâtiments judiciaires et QG en marbre blanc, carrés vert jade, fins liserés d'or] grand corps à trois niveaux, tour
    centrale à toit pyramidal, ailes, colonnade [forme I]"""
    F = Frame(x, y, z0, math.pi / 2)
    box(B, F, -3.2, 3.2, -1.8, 1.8, -.5, 3.6, MARBRE, .03)
    for z in (1.2, 2.4): box(B, F, -3.25, 3.25, -1.85, 1.85, z - .06, z, OR, .02)
    box(B, F, -3.3, 3.3, -1.9, 1.9, 3.6, 3.72, MARBRE2, .02)
    for e in range(3): panneaux_jade(B, F, -3.0, 3.0, 1.8, e * 1.2 + .2, e * 1.2 + 1.0, 8)
    for u in [-2.8 + i * .8 for i in range(8)]: box(B, F, u - .1, u + .1, 1.8, 2.1, 0, 1.15, MARBRE2, .02)
    box(B, F, -1.2, 1.2, -1.2, 1.2, 3.6, 6.2, MARBRE, .03)
    panneaux_jade(B, F, -1.1, 1.1, 1.2, 4.0, 5.8, 3)
    hip(B, F, -1.35, 1.35, -1.35, 1.35, 6.2, 1.6, JADE)
    box(B, F, -4.8, -3.2, -1.3, 1.3, -.5, 2.4, MARBRE2, .03); box(B, F, 3.2, 4.8, -1.3, 1.3, -.5, 2.4, MARBRE2, .03)
    for u0 in (-4.8, 3.2): hip(B, F, u0 - .1, u0 + 1.7, -1.4, 1.4, 2.4, .8, JADE); panneaux_jade(B, F, u0 + .1, u0 + 1.5, 1.3, .4, 2.0, 2)
    for k in range(5): box(B, F, -2.0 + k * .1, 2.0 - k * .1, 2.1 + k * .3, 2.4 + k * .3, -.5 - k * .2, 0 - k * .2, MARBRE2, .02)
    return 7.8


def tribunal(B, x, y, z0, rnd):
    """[C : tribunal] édifice de marbre à fronton et colonnes, trois tribunes [I], deux tours de commande du pont-levis [C]"""
    F = Frame(x, y, z0, math.pi / 2)
    box(B, F, -2.2, 2.2, -1.6, 1.6, -.5, 2.8, MARBRE, .03)
    for u in [-1.9 + i * .475 for i in range(9)]: revolve(B, *(lambda p: (p.x, -p.y))(F.p(u, 1.85, 0)), [(.13, z0), (.13, z0 + 2.6)], MARBRE2, 8)
    box(B, F, -2.3, 2.3, 1.5, 2.1, 2.6, 2.85, OR, .02); prism_x(B, F, -2.3, 2.3, -1.7, 2.1, 2.85, 1.0, MARBRE2)
    quad(B, F, [(-1.0, 2.11, 3.0), (1.0, 2.11, 3.0), (0, 2.11, 3.65)], JADE, .02)
    panneaux_jade(B, F, -2.0, 2.0, 1.6, .5, 2.2, 5)
    for u in (1.9, 3.0):                                                                   # deux tours de commande (vers l'est)
        p = F.p(u + .8, -1.2, 0); tx, ty = p.x, -p.y
        revolve(B, tx, ty, [(.5, z0 - .4), (.5, z0 + 3.8)], MARBRE, 12); revolve(B, tx, ty, [(.58, z0 + 3.8), (0, z0 + 4.8)], JADE, 12, False)
        torus(B, tx, ty, z0 + 3.0, .52, .04, OR, 16, 4)
    return 3.9


def pont_levis(B, a, b, z):
    ax, ay = a; bx, by = b; L_ = math.hypot(bx - ax, by - ay); ang = math.atan2(by - ay, bx - ax)
    F = Frame((ax + bx) / 2, (ay + by) / 2, 0, ang)
    box(B, F, -.8, .8, -L_ / 2, L_ / 2, z - .3, z, BOIS, .04, True, True)
    for u in (-.75, .75): box(B, F, u - .05, u + .05, -L_ / 2, L_ / 2, z, z + .35, H('#5a4030'), .02)
    for v in (-L_ / 2, L_ / 2):
        for u in (-.8, .8):
            vs = C.bm_cyl(B.bm, F.p(u, v, z), F.p(u * .3, 0, z + 2.0), .03, .03, 4); B.paint(vs, H('#4a4a4a'), .02)


def tour_justice(B, x, y, z0, rnd, h=17.0):
    """[C : tour de la Justice, la plus haute construction] tour de marbre à pans, bandes d'or, carrés jade, sommet en flèche [forme I]"""
    revolve(B, x, y, [(2.2, z0 - .8), (2.2, z0 + 1.0), (1.8, z0 + 1.4)], ROCHE, 8)
    revolve(B, x, y, [(1.6, z0 + 1.0), (1.45, z0 + h * .6), (1.3, z0 + h)], MARBRE, 8)
    for z in [z0 + 3 + k * 2.6 for k in range(5)]: revolve(B, x, y, [(1.6 - (z - z0) / h * .3 + .05, z), (1.6 - (z - z0) / h * .3 + .05, z + .12)], OR, 8, False)
    for k in range(8):
        a = k / 8 * 2 * math.pi + math.pi / 8
        for z in [z0 + 4 + j * 2.6 for j in range(4)]:
            r = 1.55 - (z - z0) / h * .3; F = Frame(x + math.cos(a) * r, y + math.sin(a) * r, z, a)
            quad(B, F, [(-.25, .02, 0), (.25, .02, 0), (.25, .02, .5), (-.25, .02, .5)], JADE, .02)
    revolve(B, x, y, [(1.5, z0 + h), (1.5, z0 + h + .5), (0, z0 + h + 3.2)], JADE, 8, False)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + h + 3.0), G(x, y, z0 + h + 4.2), .06, .02, 4); B.paint(vs, OR, .02)
    return h + 4.2


def portes_justice(B, x, y, z0, ang, rnd, h=13.0, w=10.0):
    """[C : Portes de la Justice, immenses, bâties haut dans les airs] deux piliers massifs posés dans la mer, deux vantaux
    légèrement entrouverts, linteau ; sans emblème [forme I]"""
    F = Frame(x, y, z0, ang); NOIRB = H('#2a2a30')
    for s in (-1, 1):
        box(B, F, s * w / 2 - 1.2, s * w / 2 + 1.2, -1.2, 1.2, -2.0, h + 1.2, H('#8a8a8a'), .04)
        for z in (2, 5, 8, 11): box(B, F, s * w / 2 - 1.25, s * w / 2 + 1.25, -1.25, 1.25, z, z + .25, H('#6a6a6a'), .02)
    box(B, F, -w / 2 - 1.4, w / 2 + 1.4, -1.4, 1.4, h + 1.2, h + 2.6, H('#7a7a7a'), .03)
    L_ = w / 2 - 1.2
    for s in (-1, 1):                                                                       # vantaux entrouverts
        p = F.p(s * L_, 0, 0); Fv = Frame(p.x, -p.y, z0, ang + s * .12)
        u0, u1 = min(0, -s * L_), max(0, -s * L_)
        box(B, Fv, u0, u1, -.3, .3, 1.0, h + 1.2, NOIRB, .03)
        for z in (3, 7, 11): box(B, Fv, u0, u1, .3, .4, z, z + .3, H('#5a5a64'), .02)
    return h + 2.6


def porte(B, x, y, z0, ang, w, h, rnd, col=None):
    """[C : porte principale / porte de l'île] mur épais percé d'une haute arche, deux tours"""
    F = Frame(x, y, z0, ang); c = col or H('#a89c8a')
    box(B, F, -w / 2, -1.1, -.6, .6, -.6, h, c, .03); box(B, F, 1.1, w / 2, -.6, .6, -.6, h, c, .03)
    box(B, F, -1.1, 1.1, -.6, .6, h * .7, h, c, .03)
    for s in (-1, 1):
        box(B, F, s * w / 2 - .7, s * w / 2 + .7, -.8, .8, -.6, h + 1.4, C.mix(c, (0, 0, 0, 1), .1), .03)
        hip(B, F, s * w / 2 - .8, s * w / 2 + .8, -.9, .9, h + 1.4, .9, JADE)
    for u in [-w / 2 + .3 + k * .5 for k in range(int(w / .5))]: box(B, F, u - .12, u + .12, -.6, .6, h, h + .3, c, .02)


def gare(B, x, y, z0, ang, rnd):
    """[C : gare du train des mers devant la porte principale] quai, halle à toit courbe, rails qui partent sur la mer"""
    F = Frame(x, y, z0, ang)
    box(B, F, -3.0, 3.0, -1.2, 1.2, -.6, .3, H('#a8a090'), .03)
    for u in (-2.6, -1.3, 0, 1.3, 2.6):
        for v in (-1.0, 1.0): box(B, F, u - .08, u + .08, v - .08, v + .08, .3, 2.0, H('#5a4a3a'), .02)
    n = 10
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        quad(B, F, [(-3.2, -1.3 * math.cos(a0), 2.0 + .7 * math.sin(a0)), (3.2, -1.3 * math.cos(a0), 2.0 + .7 * math.sin(a0)), (3.2, -1.3 * math.cos(a1), 2.0 + .7 * math.sin(a1)), (-3.2, -1.3 * math.cos(a1), 2.0 + .7 * math.sin(a1))], H('#8a4a3a'), .03)
    for u in (-.3, .3): box(B, F, u - .04, u + .04, 1.2, 9.0, .0, .08, H('#5a5a5a'), .02)


def cascade(Be, Bf, Bn, P, rnd):
    """[C : grande cascade qui coule vers un immense vide noir] rideau d'eau du bord de l'anneau jusqu'au fond, rayé d'écume ;
    bourrelet d'écume continu sur le bord"""
    n = 144
    for k in range(n):
        a0, a1 = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi
        if any(P.pont_ok(*P.at_coast(a, P.TROU - .02)) for a in (a0, a1)): continue
        rows = []
        for j in range(7):
            t = j / 6; k_ = P.TROU - .045 * t ** .7; z = P.RIM_Z + .02 + (P.VOID_Z + .02 - P.RIM_Z - .02) * t
            rows.append((Be.bm.verts.new(G(*P.at_coast(a0, k_), z)), Be.bm.verts.new(G(*P.at_coast(a1, k_), z))))
        for j in range(6): Be.bm.faces.new((rows[j][0], rows[j][1], rows[j + 1][1], rows[j + 1][0]))
        for j, (va, vb) in enumerate(rows):
            c = C.mix(H('#f4fbff'), H('#20384a'), (j / 6) ** .8) if (k % 4) else C.mix(H('#ffffff'), H('#5a8aa8'), j / 6)
            Be.paint((va, vb), c, .04)
    pts = []
    for k in range(181):
        a = k / 180 * 2 * math.pi; x, y = P.at_coast(a, P.TROU + .006); pts.append((x, y, P.pont_ok(x, y)))
    seg = []
    for x, y, bad in pts + [(0, 0, True)]:
        if bad:
            if len(seg) > 2:
                vs = C.bm_tube(Bf.bm, [G(px, py, P.RIM_Z + .05) for px, py in seg], lambda t: .32, 6); Bf.paint(vs, H('#f4fbff'), .03)
            seg = []
        else: seg.append((x, y))
