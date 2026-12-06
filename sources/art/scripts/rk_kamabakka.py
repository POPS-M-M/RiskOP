"""RISK OP — kit KAMABAKKA (Royaume de Kamabakka, île Momoiro, île 19).
[C] île où les plantes et les animaux sont roses ; « tout est rose et à froufrous » ; base de l'Armée révolutionnaire après
Baltigo (One Piece Wiki, « Momoiro Island » ; épisode 419, consultés le 06/12/2026). [C?] palais royal (architecture non décrite).
[I] toutes les formes : cottages « rococo » à toits festonnés et volants de dentelle, fenêtres en cœur, palais à coupoles en
bulbe et cœur doré, théâtre en plein air à gradins, base grise et sobre (sans emblème), arbres roses en boule, palmiers roses.
Aucun personnage, aucun animal identifiable, aucun emblème, aucune copie de décor officiel.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math, random
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip
from rk_retrofutur import torus, revolve, coupole

H = C.hexc
G = C.g2b
ROSE = [H('#f48cc0'), H('#f8a8d0'), H('#e870a8'), H('#fcc4e0')]
FUCHSIA, MAGENTA, BLANC, OR, CREME = H('#d83c8c'), H('#b8286c'), H('#fff4f8'), H('#f0c040'), H('#fbe8d8')
MURS = [H('#fff0f6'), H('#ffe0ee'), H('#fcd8e8'), H('#fff8e8'), H('#f4e0f8')]
TOITS = [H('#e0509a'), H('#c8408a'), H('#f070b0'), H('#a85ac8'), H('#f2a0c8')]
VITRE, BOIS = H('#6a3a5a'), H('#c08070')
FEUILLE = [H('#f070b0'), H('#f890c8'), H('#e05aa0'), H('#fcb0d8')]


def coeur_pts(cx, cz, s, n=18):
    """contour d'un cœur dans le plan (u, z)"""
    out = []
    for k in range(n):
        t = k / n * 2 * math.pi
        u = 16 * math.sin(t) ** 3; z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((cx + u / 17 * s, cz + z / 17 * s))
    return out


def coeur(B, F, u, v, z, s, col):
    vs = [B.bm.verts.new(F.p(a, v, b)) for a, b in coeur_pts(u, z, s)]; B.bm.faces.new(vs); B.paint(vs, col, .02); return vs


def festons(B, F, u0, u1, v, z, col, n=None, prof=.14):
    """volant de dentelle : demi-disques le long d'une rive"""
    n = n or max(2, int((u1 - u0) / .2))
    for k in range(n):
        a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n; c = (a + b) / 2; r = (b - a) / 2
        vs = [B.bm.verts.new(F.p(c + math.cos(t) * r, v, z - math.sin(t) * r * 1.2)) for t in [i / 6 * math.pi for i in range(7)]]
        B.bm.faces.new(vs); B.paint(vs, col, .02)


def cottage(B, x, y, z0, ang, w, d, etages, rnd):
    """[I] cottage rococo : murs pâles, toit en mansarde festonné rose, volants blancs, fenêtres en cœur, porte arrondie"""
    F = Frame(x, y, z0, ang); he = .75; hz = he * etages; c = MURS[rnd.randrange(5)]; tc = TOITS[rnd.randrange(5)]
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, c, .04)
    for e in range(etages):
        for u in ((-w * .26, w * .26) if w > 1.05 else (w * .22,)):
            if e == 0 and abs(u) < .3: continue
            coeur(B, F, u, d / 2 + .03, e * he + .45, .3, VITRE)
    quad(B, F, [(-.17, d / 2 + .03, 0), (.17, d / 2 + .03, 0), (.17, d / 2 + .03, .5), (0, d / 2 + .03, .62), (-.17, d / 2 + .03, .5)], MAGENTA, .02)
    # mansarde : brisis pentu puis terrasson, festons blancs sous l'avant-toit
    hb = .45; k = .22
    P_ = [(-w / 2 - .08, -d / 2 - .08), (w / 2 + .08, -d / 2 - .08), (w / 2 + .08, d / 2 + .08), (-w / 2 - .08, d / 2 + .08)]
    Q_ = [(u * (1 - k * 2 / w * .9 if w else 1), v * (1 - k * 2 / d * .9)) for u, v in P_]
    low = [B.bm.verts.new(F.p(u, v, hz)) for u, v in P_]; up = [B.bm.verts.new(F.p(u, v, hz + hb)) for u, v in Q_]
    for i in range(4): B.bm.faces.new((low[i], low[(i + 1) % 4], up[(i + 1) % 4], up[i]))
    top = B.bm.verts.new(F.p(0, 0, hz + hb + .3)); B.paint(low + up, tc, .04)
    for i in range(4): B.bm.faces.new((up[i], up[(i + 1) % 4], top))
    B.paint([top], C.mix(tc, BLANC, .2), .02)
    festons(B, F, -w / 2 - .08, w / 2 + .08, d / 2 + .09, hz, BLANC)
    if rnd.random() < .5: vs = C.bm_uvsphere(B.bm, F.p(0, 0, hz + hb + .38), .09, 8, 5); B.paint(vs, OR, .02)
    return hz + hb + .4


def villa(B, x, y, z0, ang, rnd):
    """[I] villa de la colline : deux ailes, tourelle à bulbe, balustrade"""
    cottage(B, x, y, z0, ang, 1.6, 1.2, 2, rnd)
    F = Frame(x, y, z0, ang); tx, ty = F.p(.95, .4, 0).x, -F.p(.95, .4, 0).y
    revolve(B, tx, ty, [(.32, z0 - .3), (.32, z0 + 2.0)], MURS[0], 10)
    revolve(B, tx, ty, [(.36, z0 + 2.0), (.42, z0 + 2.3), (.25, z0 + 2.7), (0, z0 + 3.1)], TOITS[0], 10, False)


def arbre_boule(B, x, y, z, s, rnd):
    """[C : plantes roses] arbre à couronne ronde rose"""
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + 1.0 * s), .11 * s, .08 * s, 5); B.paint(vs, H('#8a5a5a'), .04)
    g = FEUILLE[rnd.randrange(4)]
    for k in range(3):
        o = (rnd.uniform(-.3, .3) * s, rnd.uniform(-.3, .3) * s, rnd.uniform(0, .3) * s)
        vs = C.bm_ico(B.bm, G(x + o[0], y + o[1], z + 1.45 * s + o[2]), (.62 - .1 * k) * s, 1, (1, 1, .9), .12, rnd.random() * 9)
        B.paint(vs, lambda co: C.mix(C.mix(g, (.3, 0, .1, 1), .25), C.mix(g, (1, 1, 1, 1), .2), max(0, min(1, (co.z - z - 1.0 * s) / (1.1 * s)))), .05)


def palmier_rose(B, x, y, z, s, rnd):
    vs = C.bm_tube(B.bm, [G(x, y, z - .2), G(x + .18 * s, y, z + 1.0 * s), G(x + .35 * s, y, z + 2.0 * s)], lambda t: .08 * s, 5); B.paint(vs, H('#c89a8a'), .03)
    for k in range(7):
        a = k / 7 * 2 * math.pi; tip = G(x + .35 * s + math.cos(a) * 1.05 * s, y + math.sin(a) * 1.05 * s, z + 1.55 * s)
        vs = C.bm_tube(B.bm, [G(x + .35 * s, y, z + 2.05 * s), tip], lambda t: .17 * s * (1 - t) + .02, 3); B.paint(vs, FEUILLE[k % 4], .04)


def fleur(B, x, y, z, col):
    vs = C.bm_ico(B.bm, G(x, y, z + .12), .14, 1, (1, 1, .6)); B.paint(vs, col, .05)


def palais(T, x, y, z0, rnd):
    """[C? palais royal ; forme I] corps principal à arcades, deux ailes, quatre tours à bulbe, coupole centrale surmontée
    d'un cœur doré, perron monumental, jardins à la française (niveau 1)"""
    B, Bl = T
    F = Frame(x, y, z0, math.pi / 2)
    box(B, F, -3.2, 3.2, -1.8, 1.8, -.6, 3.0, MURS[0], .03)                                  # corps
    for e in range(2):
        for u in [-2.6 + i * .65 for i in range(9)]:
            quad(B, F, [(u - .17, 1.81, e * 1.4 + .3), (u + .17, 1.81, e * 1.4 + .3), (u + .17, 1.81, e * 1.4 + .95), (0 + u, 1.81, e * 1.4 + 1.15), (u - .17, 1.81, e * 1.4 + .95)], VITRE, .02)
            box(B, F, u - .3, u - .22, 1.8, 1.92, 0, 2.8, ROSE[3], .02)
    box(B, F, -3.3, 3.3, -1.9, 1.9, 2.95, 3.15, ROSE[0], .02); festons(B, F, -3.3, 3.3, 1.91, 2.95, FUCHSIA, 26, .14)
    for s in (-1, 1):                                                                       # ailes
        box(B, F, s * 3.2 - 1.2, s * 3.2 + 1.2, -1.4, 1.4, -.6, 2.2, MURS[1], .03) if s > 0 else box(B, F, -4.4, -2.0, -1.4, 1.4, -.6, 2.2, MURS[1], .03)
        hip(B, F, min(s * 3.2 - 1.3, s * 3.2 + 1.3), max(s * 3.2 - 1.3, s * 3.2 + 1.3), -1.5, 1.5, 2.2, .8, TOITS[1])
    for (u, v) in ((-3.2, -1.8), (3.2, -1.8), (-3.2, 1.8), (3.2, 1.8)):                      # tours à bulbe
        p = F.p(u, v, 0); tx, ty = p.x, -p.y
        revolve(B, tx, ty, [(.55, z0 - .4), (.55, z0 + 4.0)], MURS[2], 12)
        revolve(B, tx, ty, [(.62, z0 + 4.0), (.75, z0 + 4.4), (.6, z0 + 5.0), (.2, z0 + 5.6), (0, z0 + 6.0)], TOITS[0], 12, False)
        vs = C.bm_cyl(B.bm, G(tx, ty, z0 + 6.0), G(tx, ty, z0 + 6.5), .03, .02, 4); B.paint(vs, OR, .02)
    revolve(B, x, y, [(1.6, z0 + 3.1), (1.6, z0 + 3.8)], MURS[0], 20)                          # tambour et coupole
    coupole(B, x, y, z0 + 3.8, 1.6, lambda co: ROSE[0] if int((math.atan2(co.y + y, co.x - x) + 7) * 2.9) % 2 else ROSE[2], 20, 6, 1.15)
    Fh = Frame(x, y, z0 + 3.8 + 1.85, math.pi / 2)
    coeur(Bl, Fh, 0, 0, .55, 1.15, OR)
    for k in range(7): box(B, F, -1.8 + k * .08, 1.8 - k * .08, 1.9 + k * .35, 2.25 + k * .35, -.6 - k * .45, .1 - k * .45, CREME, .02)   # perron
    for s in (-1, 1):                                                                       # jardins
        for i in range(3):
            for j in range(2):
                p = F.p(s * (1.6 + i * 1.1), 5.6 + j * 1.1, 0); vs = C.bm_ico(B.bm, (p.x, p.y, p.z + .1), .38, 1, (1, 1, .55)); B.paint(vs, FEUILLE[(i + j) % 4], .04)
    return 8.6


def theatre(B, x, y, z0, r, rnd):
    """[I] théâtre en plein air : gradins en arc de cercle, scène à rideau rose et arche festonnée"""
    for k in range(5):
        rr = r - k * .55; zz = z0 + k * .28
        prof = []
        a0, a1 = math.radians(30), math.radians(150)
        n = 24; vs_in, vs_out = [], []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            vs_out.append(B.bm.verts.new(G(x + math.cos(a) * rr, y - math.sin(a) * rr * -1, zz + .28)))
            vs_in.append(B.bm.verts.new(G(x + math.cos(a) * (rr - .55), y - math.sin(a) * (rr - .55) * -1, zz + .28)))
        for i in range(n): B.bm.faces.new((vs_in[i], vs_in[i + 1], vs_out[i + 1], vs_out[i]))
        B.paint(vs_in + vs_out, CREME if k % 2 else ROSE[3], .03)
    F = Frame(x, y - r * .55, z0, math.pi / 2)
    box(B, F, -2.0, 2.0, -.8, .8, -.4, .5, MURS[3], .03)
    box(B, F, -2.1, -1.7, -.2, .2, .5, 3.1, ROSE[0], .02); box(B, F, 1.7, 2.1, -.2, .2, .5, 3.1, ROSE[0], .02)
    box(B, F, -1.7, 1.7, -.18, .18, 2.7, 3.05, ROSE[0], .02); festons(B, F, -1.7, 1.7, .21, 2.7, BLANC, 10)
    quad(B, F, [(-1.7, -.15, .5), (1.7, -.15, .5), (1.7, -.15, 2.7), (-1.7, -.15, 2.7)], FUCHSIA, .03)
    coeur(B, F, 0, .22, 3.15, .8, OR)


def base_revolutionnaire(B, x, y, z0, rnd):
    """[C : base de l'Armée révolutionnaire après Baltigo ; forme I] enceinte grise, bâtiment carré à toit plat, tour de guet,
    hangars ; sobre, sans emblème — contraste volontaire avec le rose de l'île"""
    F = Frame(x, y, z0, math.pi / 2); GR, GR2 = H('#8a8a90'), H('#6a6a72')
    for (u0, u1, v0, v1) in ((-2.6, 2.6, -2.6, -2.3), (-2.6, -2.3, -2.6, 2.6), (2.3, 2.6, -2.6, 2.6), (-2.6, -.6, 2.3, 2.6), (.6, 2.6, 2.3, 2.6)):
        box(B, F, u0, u1, v0, v1, -.4, 1.0, GR, .03)
    box(B, F, -1.8, 1.0, -1.9, .4, -.4, 2.2, H('#a0a0a6'), .03); box(B, F, -1.9, 1.1, -2.0, .5, 2.2, 2.35, GR2, .02)
    for u in (-1.4, -.8, -.2, .4): quad(B, F, [(u - .15, .41, 1.2), (u + .15, .41, 1.2), (u + .15, .41, 1.7), (u - .15, .41, 1.7)], H('#3a3a44'), .02)
    box(B, F, 1.4, 2.1, -2.0, -1.3, -.4, 3.8, GR, .03); box(B, F, 1.3, 2.2, -2.1, -1.2, 3.8, 4.3, GR2, .02)
    for v in (.9, 1.7): box(B, F, -.2, 2.0, v - .3, v + .3, -.4, .9, H('#9a9078'), .03); prism_x(B, F, -.3, 2.1, v - .4, v + .4, .9, .4, GR2)
    return 4.3


def jetee(B, x, y, ang, L_):
    F = Frame(x, y, 0, ang)
    box(B, F, -.45, .45, -.8, L_, .25, .4, BOIS, .05, True, True)
    for v in [k * .9 for k in range(int(L_ / .9) + 1)]:
        for u in (-.38, .38): box(B, F, u - .06, u + .06, v - .06, v + .06, -1.0, .3, H('#8a5a50'), .02)
