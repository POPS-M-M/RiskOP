"""RISK OP — kit PRISON (Impel Down, île 24).
[C] grande tour de prison fondée sous la mer, au centre de la Calm Belt ; navires de guerre en défense ; Portes de la Justice
au bord de la Calm Belt (Sportskeeda Wiki « Impel Down » ; One Piece Wiki « Gates of Justice », consultés le 06/12/2026).
[C?] partie émergée : tour de pierre grise massive, large porte d'accès pour les navires. [I] toutes les formes, couleurs et
proportions : bandeaux, meurtrières, créneaux, tourelles, herse, casernes de gardiens, tours de guet, mur d'enceinte, cheminées.
Aucun personnage, aucun Roi des mers, aucun emblème, aucune inscription, aucun navire identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip
from rk_retrofutur import torus, revolve

H = C.hexc
G = C.g2b
PIERRE, PIERRE2, BANDE, SOMBRE = H('#7c8088'), H('#6a6e76'), H('#50545c'), H('#24262c')
FER, ROUILLE, ARDOISE, BEIGE = H('#3a3c42'), H('#7a4a34'), H('#3e4652'), H('#b4ab98')


def tour_prison(B, cx, cy, z0, r0, r1, h, rnd):
    """[C? énorme tour de pierre] tronc de cône à pans légèrement fruités, bandeaux sombres, meurtrières, créneaux, quatre
    tourelles coiffées ; renvoie l'altitude du sommet"""
    n = 6; z = z0
    for i in range(n):
        ra = r0 + (r1 - r0) * i / n; rb = r0 + (r1 - r0) * (i + 1) / n; hz = h / n
        revolve(B, cx, cy, [(ra, z - (.6 if i == 0 else 0)), (rb, z + hz)], PIERRE if i % 2 == 0 else PIERRE2, 40, False)
        revolve(B, cx, cy, [(rb + .06, z + hz - .35), (rb + .06, z + hz)], BANDE, 40, False)
        for k in range(18):                                                              # meurtrières
            a = k / 18 * 2 * math.pi + i * .17; rr = (ra + rb) / 2 + .02
            if i == 0 and abs(math.atan2(math.sin(a), math.cos(a))) < .5: continue        # porte à l'est
            F = Frame(cx + math.cos(a) * rr, cy + math.sin(a) * rr, z, a)
            quad(B, F, [(-.09, .0, hz * .35), (.09, .0, hz * .35), (.09, .0, hz * .75), (-.09, .0, hz * .75)], SOMBRE, .02)
        z += hz
    revolve(B, cx, cy, [(r0 + 1.4, z0 - .6), (r0 + .2, z0 + 1.6)], PIERRE2, 40, False)           # talus du pied
    for k in range(12):                                                                  # contreforts
        a = k / 12 * 2 * math.pi + math.pi / 12
        if abs(math.atan2(math.sin(a), math.cos(a))) < .45: continue
        p0 = G(cx + math.cos(a) * (r0 + .5), cy + math.sin(a) * (r0 + .5), z0 - .4); p1 = G(cx + math.cos(a) * (r1 + .25), cy + math.sin(a) * (r1 + .25), z)
        vs = C.bm_cyl(B.bm, p0, p1, .7, .4, 4); B.paint(vs, PIERRE2, .03)
    revolve(B, cx, cy, [(r1 + .3, z), (r1 + .3, z + .5), (0, z + .5)], BANDE, 40)            # corniche et toit plat
    for k in range(36):                                                                  # créneaux
        a = k / 36 * 2 * math.pi; F = Frame(cx + math.cos(a) * (r1 + .15), cy + math.sin(a) * (r1 + .15), z + .5, a)
        box(B, F, -.22, .22, -.15, .15, 0, .45, PIERRE2, .02)
    for k in range(4):                                                                   # tourelles
        a = k / 4 * 2 * math.pi + math.pi / 4; tx, ty = cx + math.cos(a) * (r1 - .6), cy + math.sin(a) * (r1 - .6)
        revolve(B, tx, ty, [(1.0, z + .4), (1.0, z + 3.6)], PIERRE, 14, False)
        revolve(B, tx, ty, [(1.25, z + 3.6), (0, z + 5.4)], ARDOISE, 14)
    revolve(B, cx, cy, [(2.4, z + .4), (2.2, z + 4.5), (2.6, z + 4.6), (2.6, z + 5.0), (0, z + 5.0)], PIERRE2, 20)   # donjon central
    for k in range(8):
        a = k / 8 * 2 * math.pi; F = Frame(cx + math.cos(a) * 2.32, cy + math.sin(a) * 2.32, z, a)
        quad(B, F, [(-.12, 0, 2.6), (.12, 0, 2.6), (.12, 0, 3.6), (-.12, 0, 3.6)], SOMBRE, .02)
    return z + 5.0


def porte_navires(B, cx, cy, z0, r0, ang, w, h):
    """[C? large porte d'accès pour les navires] arche profonde au pied de la tour, herse de fer levée, contreforts"""
    F = Frame(cx + math.cos(ang) * (r0 - .2), cy + math.sin(ang) * (r0 - .2), z0, ang)
    for s in (-1, 1): box(B, F, s * w / 2 - .3, s * w / 2 + .3, .2, 1.2, -1.2, h + 1.0, PIERRE2, .03)       # piédroits
    box(B, F, -w / 2 - .5, w / 2 + .5, .2, 1.2, h * .62, h + 1.6, PIERRE2, .03)                       # linteau
    quad(B, F, [(-w / 2 + .02, 1.21, -1.0), (w / 2 - .02, 1.21, -1.0), (w / 2 - .02, 1.21, h * .62), (-w / 2 + .02, 1.21, h * .62)], SOMBRE, .01)   # ouverture sombre
    for u in [(-w / 2 + .2 + k * (w - .4) / 8) for k in range(9)]:                         # herse levée
        box(B, F, u - .06, u + .06, 1.2, 1.3, h * .3, h * .62, FER, .02)
    for z in (h * .36, h * .5): box(B, F, -w / 2, w / 2, 1.2, 1.3, z, z + .08, FER, .02)


def garde(B, x, y, z0, ang, w, d, etages, rnd):
    """[I] caserne de gardiens : bloc de pierre grise, toit plat bordé, fenêtres étroites, porte ferrée"""
    F = Frame(x, y, z0, ang); he = .7; hz = he * etages
    c = PIERRE if rnd.random() < .6 else BEIGE
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, c, .04)
    box(B, F, -w / 2 - .05, w / 2 + .05, -d / 2 - .05, d / 2 + .05, hz, hz + .14, BANDE, .02)
    n = max(2, int(w / .45))
    for e in range(etages):
        for k in range(n):
            u = -w / 2 + (k + .5) * w / n
            if e == 0 and abs(u) < .25: continue
            quad(B, F, [(u - .06, d / 2 + .02, e * he + .2), (u + .06, d / 2 + .02, e * he + .2), (u + .06, d / 2 + .02, e * he + .52), (u - .06, d / 2 + .02, e * he + .52)], SOMBRE, .02)
    quad(B, F, [(-.18, d / 2 + .02, 0), (.18, d / 2 + .02, 0), (.18, d / 2 + .02, .5), (-.18, d / 2 + .02, .5)], ROUILLE, .02)
    return hz + .14


def bloc(B, x, y, z0, ang, w, d, etages, rnd):
    """[I] bâtiment administratif : pierre, toit à croupes d'ardoise"""
    F = Frame(x, y, z0, ang); he = .75; hz = he * etages
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, BEIGE if rnd.random() < .5 else PIERRE, .04)
    for e in range(etages):
        for u in (-w * .25, w * .25): quad(B, F, [(u - .08, d / 2 + .02, e * he + .25), (u + .08, d / 2 + .02, e * he + .25), (u + .08, d / 2 + .02, e * he + .55), (u - .08, d / 2 + .02, e * he + .55)], SOMBRE, .02)
    hip(B, F, -w / 2 - .08, w / 2 + .08, -d / 2 - .08, d / 2 + .08, hz, .45, ARDOISE)
    return hz + .45


def entrepot(B, x, y, z0, ang, rnd):
    F = Frame(x, y, z0, ang)
    box(B, F, -.95, .95, -.6, .6, -.4, 1.0, BEIGE, .04); prism_x(B, F, -1.0, 1.0, -.65, .65, 1.0, .4, ROUILLE)
    quad(B, F, [(-.4, .61, 0), (.4, .61, 0), (.4, .61, .8), (-.4, .61, .8)], FER, .02)


def tour_guet(B, x, y, z0, rnd):
    """[I] tour de guet ronde, plate-forme crénelée, toit conique"""
    revolve(B, x, y, [(.75, z0 - .4), (.6, z0 + 4.0)], PIERRE, 12, False)
    revolve(B, x, y, [(.95, z0 + 4.0), (.95, z0 + 4.4)], BANDE, 12)
    revolve(B, x, y, [(1.0, z0 + 4.9), (0, z0 + 6.0)], ARDOISE, 12)
    for k in range(4):
        a = k / 4 * 2 * math.pi; vs = C.bm_cyl(B.bm, G(x + math.cos(a) * .8, y + math.sin(a) * .8, z0 + 4.4), G(x + math.cos(a) * .8, y + math.sin(a) * .8, z0 + 4.95), .07, .07, 4); B.paint(vs, FER, .02)


def mur(B, pts, zg, h=1.1, ep=.5, ok=lambda x, y: True):
    """[I] mur d'enceinte crénelé le long de pts"""
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if not ok(mx, my): continue
        L_ = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); z = zg(mx, my)
        F = Frame(mx, my, z, a - math.pi / 2)
        box(B, F, -ep / 2, ep / 2, -L_ / 2 - .02, L_ / 2 + .02, -.6, h, PIERRE2, .03)
        box(B, F, -ep / 2 - .02, ep / 2 + .02, -.12, .12, h, h + .3, PIERRE, .02)


def cheminee(B, x, y, z0, rnd):
    """[I] cheminée d'aération : socle carré, fût de briques, couronne de fer, lueur rouge au sommet"""
    F = Frame(x, y, z0, 0)
    box(B, F, -1.0, 1.0, -1.0, 1.0, -.4, .8, PIERRE2, .03)
    revolve(B, x, y, [(.55, z0 + .8), (.45, z0 + 5.5)], H('#8a5a44'), 10, False)
    torus(B, x, y, z0 + 5.5, .5, .1, FER, 12, 4)
    revolve(B, x, y, [(.4, z0 + 5.45), (0, z0 + 5.46)], H('#e8502a'), 10)


def buisson(B, x, y, z, s, rnd):
    vs = C.bm_ico(B.bm, G(x, y, z + .25 * s), .45 * s, 1, (1, 1, .7), .15, rnd.random() * 9); B.paint(vs, H('#3c5a3a'), .06)


def cuirasse(B, x, y, ang, L_, rnd):
    """[I] grand navire militaire générique : coque gris-blanc, superstructure, mâts sans voile ni emblème"""
    from rk_port import coque
    coque(B, x, y, .2, ang, L_, L_ * .26, L_ * .2, 1.0, H('#d8d6d0'))
    F = Frame(x, y, .2, ang)
    box(B, F, -L_ * .08, L_ * .08, -L_ * .2, L_ * .12, L_ * .1, L_ * .2, H('#c8c6c0'), .03)
    for v in (-L_ * .25, L_ * .05, L_ * .3): box(B, F, -.05, .05, v - .05, v + .05, L_ * .1, L_ * .55, H('#6a5a4a'), .02)
