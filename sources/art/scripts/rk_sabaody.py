"""RISK OP — kit SABAODY (Archipel des Sabaody, île 18).
[C] mangroves Yarukiman géantes (groves numérotés), bulles produites par les arbres, ponts entre les racines, grande roue,
tour de chute et montagnes russes du parc, Sabao Dome, maison des ventes, enduit des navires à la résine, hôtels à bulles,
base de la Marine (One Piece Wiki, « Sabaody Archipelago », consulté le 06/12/2026).
[C?] numéros peints en grand sur les arbres. [I] toutes les formes, couleurs et proportions ; maisons « foraines » pastel à
auvents rayés, boutiques, tavernes, ateliers, casernes.
Aucun personnage, aucun emblème, aucun navire identifiable, aucune copie de décor officiel.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math, random
import bmesh
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip, coque
from rk_retrofutur import torus, revolve, coupole

H = C.hexc
G = C.g2b
ECORCE = [H('#8a6a4e'), H('#7a5c42'), H('#9c7c5a'), H('#6a4e38')]
FEUILLE = [H('#8cbc4a'), H('#a4c858'), H('#78aa42'), H('#b4d068')]
PASTEL = [H('#f4b8c8'), H('#f8e0a0'), H('#b8e4c8'), H('#b8d4f0'), H('#f0c8a0'), H('#e0c8f0'), H('#fff0d8')]
VIF = [H('#e05a6a'), H('#f0a030'), H('#3aa0c8'), H('#58b060'), H('#9a68c0')]
TOIT = [H('#c85a50'), H('#4a7ab0'), H('#e0a040'), H('#7a5aa0'), H('#4a9a7a')]
BOIS, BOIS2, VITRE = H('#a07a50'), H('#6a4a30'), H('#3a5070')
BULLE = [H('#c8f0ff'), H('#e8faff'), H('#a0e0f8')]
BLANC, BLEU_M = H('#f2f2ee'), H('#3a5a9a')


def angd_(a, b): return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


# ------------------------------------------------------------------ chiffres peints (numéros des groves) [C?]
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}


def numero(B, x, y, z, ang, r, txt, h=2.2, col=H('#f6f0e0')):
    """numéro peint sur l'écorce, façade tournée vers ang, à la surface d'un cylindre de rayon r (segments en relief léger)"""
    w = h * .52; t = h * .19; n = len(txt); gap = w * .45
    tot = n * w + (n - 1) * gap
    for i, ch in enumerate(txt):
        u0 = -tot / 2 + i * (w + gap)
        S = {'a': (u0, u0 + w, h - t, h), 'g': (u0, u0 + w, h / 2 - t / 2, h / 2 + t / 2), 'd': (u0, u0 + w, 0, t),
             'f': (u0, u0 + t, h / 2, h), 'b': (u0 + w - t, u0 + w, h / 2, h), 'e': (u0, u0 + t, 0, h / 2), 'c': (u0 + w - t, u0 + w, 0, h / 2)}
        for s in SEG[ch]:
            a0, a1, z0, z1 = S[s]
            nu = max(1, int((a1 - a0) / .25)); pts_b, pts_h = [], []
            for i in range(nu + 1):
                a = ang - (a0 + (a1 - a0) * i / nu) / r
                pts_b.append(G(x + math.cos(a) * (r + .08), y + math.sin(a) * (r + .08), z + z0)); pts_h.append(G(x + math.cos(a) * (r + .08), y + math.sin(a) * (r + .08), z + z1))
            vs = []
            for i in range(nu):
                q = [B.bm.verts.new(p) for p in (pts_b[i], pts_b[i + 1], pts_h[i + 1], pts_h[i])]; B.bm.faces.new(q); vs += q
            B.paint(vs, col, .02)


# ------------------------------------------------------------------ mangrove Yarukiman [C]
def yarukiman(T, x, y, z0, num, rnd, h=15.0, rt=1.7, couronne=5.2):
    """tronc évasé posé sur un faisceau de racines aériennes arquées, numéro peint face au sud, couronne en parasol"""
    Bp, Bf = T
    prof = [(rt * 1.5, z0 + 2.0), (rt * 1.15, z0 + 3.5), (rt, z0 + 6.0), (rt * .9, z0 + h * .8), (rt * 1.05, z0 + h)]
    revolve(Bp, x, y, prof, lambda co: C.mix(ECORCE[1], ECORCE[2], .5 + .5 * math.sin(math.atan2(co.y + y, co.x - x) * 11 + co.z * .4)), 22, False)
    nr = 11
    for k in range(nr):                                                                         # racines arquées jusqu'au plateau
        a = k / nr * 2 * math.pi + rnd.uniform(-.15, .15); L_ = rt * (2.4 + .5 * rnd.random())
        pts = [G(x + math.cos(a) * rt * .9, y + math.sin(a) * rt * .9, z0 + 3.4), G(x + math.cos(a) * rt * 1.7, y + math.sin(a) * rt * 1.7, z0 + 2.6),
               G(x + math.cos(a) * L_ * .85, y + math.sin(a) * L_ * .85, z0 + 1.1), G(x + math.cos(a) * L_, y + math.sin(a) * L_, z0 - .5)]
        vs = C.bm_tube(Bp.bm, C.catmull(pts, 3), lambda t: rt * (.32 - .17 * t), 6); Bp.paint(vs, ECORCE[k % 4], .05)
    numero(Bp, x, y, z0 + 6.6, math.pi / 2, rt * 1.0, str(num), 3.0)                             # [C?] numéro peint face au sud
    zt = z0 + h; blobs = []
    for k in range(7):                                                                          # branches en parasol
        a = k / 7 * 2 * math.pi + .4; L_ = couronne * (.75 + .2 * rnd.random())
        p1 = G(x, y, zt - 1.5); p2 = G(x + math.cos(a) * L_ * .5, y + math.sin(a) * L_ * .5, zt + .8); p3 = G(x + math.cos(a) * L_, y + math.sin(a) * L_, zt + 1.4)
        vs = C.bm_tube(Bp.bm, [p1, p2, p3], lambda t: rt * (.38 - .25 * t), 6); Bp.paint(vs, ECORCE[0], .04); blobs.append((p3, 2.3))
    blobs.append((G(x, y, zt + 2.4), 3.0))
    for k in range(9):
        a = rnd.uniform(0, 2 * math.pi); dd = rnd.uniform(0, couronne * .7); blobs.append((G(x + math.cos(a) * dd, y + math.sin(a) * dd, zt + 2.0 + rnd.uniform(-.4, .6)), 2.0 + rnd.random()))
    for p, r in blobs:
        g = FEUILLE[rnd.randrange(4)]
        vs = C.bm_ico(Bf.bm, p, r, 2, (1, 1, .55), .14, rnd.random() * 9)
        Bf.paint(vs, lambda co, g=g, p=p: C.mix(C.mix(g, (0, .05, .02, 1), .35), C.mix(g, (1, 1, .85, 1), .15), max(0, min(1, (co.z - p.z + 1.2) / 2.2))), .05)
    return zt + 4.0


def bulles(B, x, y, z0, z1, n, rmax, rnd, rmin=.18, rr=.55):
    """bulles qui montent des racines [C]"""
    out = []
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi); d = rmax * math.sqrt(rnd.random()); z = rnd.uniform(z0, z1); r = rmin + rr * rnd.random() ** 2
        out.append((x + math.cos(a) * d, y + math.sin(a) * d, z, r))
    return out


def bulles_verre(coll, name, pts, mat):
    """bulles transparentes, 2.5D seulement (Cycles)"""
    bm = bmesh.new()
    for x, y, z, r in pts: C.bm_uvsphere(bm, G(x, y, z), r, 14, 8)
    o = C.mk_obj(name, bm, coll, mat, True); o['rk_25d_seul'] = True; return o


def bulles_3d(B, pts):
    """en 3D (glTF sans transparence) : anneaux clairs à la place des bulles"""
    for x, y, z, r in pts:
        if r < .3: continue
        torus(B, x, y, z, r, .05, BULLE[2], 12, 4, .02)


# ------------------------------------------------------------------ bâtiments « forains » [I]
def auvent(B, F, u0, u1, v, z, prof, cols):
    n = max(2, int((u1 - u0) / .22))
    for k in range(n):
        a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        quad(B, F, [(a, v, z), (b, v, z), (b, v + prof, z - .28), (a, v + prof, z - .28)], cols[k % 2], .02)


def maison(B, x, y, z0, ang, w, d, etages, rnd, kind='maison'):
    """maison pastel : murs, fenêtres rondes, auvent rayé, toit varié (coupole, cône, croupe, terrasse)"""
    F = Frame(x, y, z0, ang); he = .75; hz = he * etages; c = BLANC if kind == 'caserne' else PASTEL[rnd.randrange(len(PASTEL))]
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, c, .04)
    box(B, F, -w / 2 - .03, w / 2 + .03, -d / 2 - .03, d / 2 + .03, hz - .08, hz + .02, C.mix(c, (1, 1, 1, 1), .4), .02)
    for e in range(etages):
        for u in ((-w * .25, w * .25) if w > 1 else (0,)):
            if e == 0 and kind in ('boutique', 'taverne'): continue
            zc = e * he + .42; vs = [B.bm.verts.new(F.p(u + math.cos(t) * .13, d / 2 + .03, zc + math.sin(t) * .13)) for t in [k / 8 * 2 * math.pi for k in range(8)]]
            B.bm.faces.new(vs); B.paint(vs, VITRE, .02)
    if kind in ('boutique', 'taverne', 'stand'):
        quad(B, F, [(-w * .38, d / 2 + .03, .05), (w * .38, d / 2 + .03, .05), (w * .38, d / 2 + .03, .55), (-w * .38, d / 2 + .03, .55)], VITRE, .02)
        auvent(B, F, -w / 2, w / 2, d / 2, .72, .4, (VIF[rnd.randrange(5)], BLANC))
        quad(B, F, [(-w * .35, d / 2 + .04, hz - .05 if etages > 1 else .8), (w * .35, d / 2 + .04, hz - .05 if etages > 1 else .8),
                    (w * .35, d / 2 + .04, hz + .3 if etages > 1 else 1.1), (-w * .35, d / 2 + .04, hz + .3 if etages > 1 else 1.1)], VIF[rnd.randrange(5)], .03)   # enseigne (vierge)
    else:
        quad(B, F, [(-.14, d / 2 + .03, 0), (.14, d / 2 + .03, 0), (.14, d / 2 + .03, .5), (-.14, d / 2 + .03, .5)], BOIS2, .03)
    t = rnd.randrange(4) if kind != 'caserne' else 2; tc = BLEU_M if kind == 'caserne' else TOIT[rnd.randrange(5)]
    if t == 0: coupole(B, x, y, z0 + hz, min(w, d) * .52, tc, 12, 4, .9)
    elif t == 1: revolve(B, x, y, [(min(w, d) * .62, z0 + hz), (0, z0 + hz + .9)], tc, 10, False)
    elif t == 2: hip(B, F, -w / 2 - .12, w / 2 + .12, -d / 2 - .12, d / 2 + .12, hz, .5, tc)
    else:
        for u in (-w / 2, w / 2):
            for v in (-d / 2, d / 2): box(B, F, u - .04, u + .04, v - .04, v + .04, hz, hz + .3, BLANC, .02)
        box(B, F, -w / 2, w / 2, d / 2 - .03, d / 2 + .03, hz + .22, hz + .28, BLANC, .02)
    return hz + .9


def stand(B, x, y, z0, ang, rnd):
    """[I] stand de fête foraine : comptoir, toit pointu rayé"""
    F = Frame(x, y, z0, ang); c = VIF[rnd.randrange(5)]
    box(B, F, -.42, .42, -.35, .35, -.3, .55, BLANC, .03)
    box(B, F, -.42, .42, .3, .4, .1, .5, c, .03)
    for u in (-.4, .4):
        for v in (-.33, .33): box(B, F, u - .03, u + .03, v - .03, v + .03, .55, 1.0, BLANC, .02)
    n = 8
    for k in range(n):
        a0, a1 = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi
        vs = [B.bm.verts.new(G(x + math.cos(a) * .66, y + math.sin(a) * .66, z0 + 1.0)) for a in (a0, a1)] + [B.bm.verts.new(G(x, y, z0 + 1.6))]
        B.bm.faces.new(vs); B.paint(vs, c if k % 2 else BLANC, .02)


def hotel(T, x, y, z0, ang, etages, rnd):
    """[C : chambres d'hôtel en bulles] immeuble pastel coiffé de grappes de chambres-bulles (opaques claires) ; renvoie les bulles 2.5D"""
    B, Bb = T
    F = Frame(x, y, z0, ang); w, d = 1.7, 1.4; he = .8; hz = he * (etages + 1); c = PASTEL[rnd.randrange(len(PASTEL))]
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, hz, c, .04)
    for e in range(etages + 1):
        for u in (-.5, 0, .5): quad(B, F, [(u - .13, d / 2 + .03, e * he + .3), (u + .13, d / 2 + .03, e * he + .3), (u + .13, d / 2 + .03, e * he + .62), (u - .13, d / 2 + .03, e * he + .62)], VITRE, .02)
    auvent(B, F, -w / 2, w / 2, d / 2, .72, .45, (TOIT[1], BLANC))
    for k in range(5):
        a = k / 5 * 2 * math.pi + rnd.random(); r = .45 + .15 * rnd.random(); bx, by = x + math.cos(a) * .45, y + math.sin(a) * .35
        vs = C.bm_uvsphere(Bb.bm, G(bx, by, z0 + hz + r * .8), r, 12, 7); Bb.paint(vs, lambda co: C.mix(BULLE[2], BULLE[1], .5), .02)
    vs = C.bm_uvsphere(Bb.bm, G(x, y, z0 + hz + 1.25), .55, 12, 7); Bb.paint(vs, BULLE[0], .02)
    return hz + 1.8


def atelier_enduit(T, x, y, z0, ang, rnd):
    """[C : enduit des navires à la résine] cale inclinée, coque générique, échafaudage, cuve de résine ; renvoie la bulle 2.5D"""
    B, Bb = T
    F = Frame(x, y, z0, ang)
    box(B, F, -1.0, 1.0, -2.6, 2.2, -.6, .05, BOIS2, .04)
    for v in (-2.4, -1.2, 0, 1.2): box(B, F, -1.0, 1.0, v - .06, v + .06, .05, .12, BOIS, .02)
    coque(B, *_pt(F, 0, 0), z0 + .55, ang + math.pi / 2, 3.4, 1.15, .8, 1.0, H('#8a5a3a'))
    for u in (-.95, .95):
        for v in (-1.6, 0, 1.6): box(B, F, u - .04, u + .04, v - .04, v + .04, 0, 1.7, BOIS, .02)
        box(B, F, u - .04, u + .04, -1.7, 1.7, 1.65, 1.72, BOIS, .02)
    revolve(B, *_pt(F, 1.5, -2.0), [(.4, z0), (.4, z0 + .9), (.3, z0 + 1.0)], H('#d8a040'), 10)          # cuve de résine [I]
    return (*_pt(F, 0, 0), z0 + 1.0, 1.9)


def _pt(F, u, v):
    p = F.p(u, v, 0); return (p.x, -p.y)


def taverne(B, x, y, z0, ang, rnd):
    """[I] taverne de la zone de non-droit : bois sombre, balcon, tonneaux"""
    F = Frame(x, y, z0, ang); w, d = 1.3, 1.0
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 1.4, [H('#c87a58'), H('#d8a868'), H('#8ab0a0'), H('#b88aa8'), H('#a8a070')][rnd.randrange(5)], .05)
    for z in (.45, .95): box(B, F, -w / 2 - .02, w / 2 + .02, -d / 2 - .02, d / 2 + .02, z, z + .05, BOIS2, .02)
    box(B, F, -w / 2, w / 2, d / 2, d / 2 + .3, .72, .78, BOIS, .03)
    quad(B, F, [(-.18, d / 2 + .03, 0), (.18, d / 2 + .03, 0), (.18, d / 2 + .03, .55), (-.18, d / 2 + .03, .55)], H('#3a2418'), .02)
    quad(B, F, [(-.45, d / 2 + .04, 1.0), (.45, d / 2 + .04, 1.0), (.45, d / 2 + .04, 1.3), (-.45, d / 2 + .04, 1.3)], H('#e0b860'), .03)
    prism_x(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .1, d / 2 + .1, 1.4, .5, TOIT[rnd.randrange(5)])
    for k in range(2): revolve(B, *_pt(F, w / 2 + .2, d / 2 + .1 - k * .35), [(.14, z0), (.16, z0 + .2), (.14, z0 + .4)], BOIS, 8)
    return 1.9


# ------------------------------------------------------------------ monuments
def grande_roue(T, x, y, z0, ang, rnd, R_=4.0):
    """[C : grande roue à bulles du parc Sabaody] roue verticale, rayons, nacelles-bulles, deux pieds en A"""
    B, Bb = T
    F = Frame(x, y, z0, ang); zc = R_ + 1.6
    ring = [F.p(math.cos(a) * R_, 0, zc + math.sin(a) * R_) for a in [k / 40 * 2 * math.pi for k in range(41)]]
    for off in (-.18, .18):
        vs = C.bm_tube(B.bm, [F.p(math.cos(a) * R_, off, zc + math.sin(a) * R_) for a in [k / 40 * 2 * math.pi for k in range(41)]], lambda t: .09, 5); B.paint(vs, H('#e8e8f0'), .02)
    for k in range(16):
        a = k / 16 * 2 * math.pi
        vs = C.bm_cyl(B.bm, F.p(0, 0, zc), F.p(math.cos(a) * R_, 0, zc + math.sin(a) * R_), .04, .04, 4); B.paint(vs, H('#f0d0e0'), .02)
        p = F.p(math.cos(a) * R_, 0, zc + math.sin(a) * R_ - .45)
        vs = C.bm_uvsphere(Bb.bm, p, .36, 10, 6); Bb.paint(vs, C.mix(BULLE[2], VIF[k % 5], .25), .02)
    vs = C.bm_cyl(B.bm, F.p(0, -.4, zc), F.p(0, .4, zc), .35, .35, 10); B.paint(vs, VIF[0], .02)
    for s in (-1, 1):
        for off in (-.5, .5):
            vs = C.bm_cyl(B.bm, F.p(s * 2.2, off * 1.4, 0), F.p(0, off * .5, zc), .13, .1, 6); B.paint(vs, H('#f4f4f8'), .02)
    box(B, F, -1.2, 1.2, -.9, .9, -.3, .45, VIF[0], .03)
    return zc + R_ + .5


def montagnes_russes(B, cx, cy, z0, rnd, r=4.6):
    """[C : montagnes russes du parc] circuit en boucle ondulée sur pylônes"""
    pts = []
    for k in range(73):
        a = k / 72 * 2 * math.pi; rr = r * (1 + .18 * math.sin(3 * a)); z = z0 + 2.6 + 1.6 * math.sin(2 * a) + .8 * math.sin(5 * a)
        pts.append(G(cx + math.cos(a) * rr, cy + math.sin(a) * rr * .8, z))
    for off in (-.12, .12):
        vs = C.bm_tube(B.bm, [p + (p - G(cx, cy, p.z)).normalized() * off for p in pts], lambda t: .06, 4); B.paint(vs, H('#e05a6a'), .02)
    for k in range(0, 72, 4):
        p = pts[k]; vs = C.bm_cyl(B.bm, (p.x, p.y, z0 - .2), (p.x, p.y, p.z - .05), .06, .05, 4); B.paint(vs, BLANC, .02)
    for k in (8, 9, 10):
        p = pts[k]; vs = C.bm_box(B.bm, (p.x, p.y, p.z + .18), (.35, .35, .25)); B.paint(vs, VIF[1], .02)


def tour_chute(B, x, y, z0):
    """[C : tour de chute du parc] mât, anneau de sièges, sommet"""
    vs = C.bm_cyl(B.bm, G(x, y, z0), G(x, y, z0 + 8.0), .32, .25, 8); B.paint(vs, BLANC, .02)
    torus(B, x, y, z0 + 4.2, .55, .18, VIF[2], 16, 5); revolve(B, x, y, [(.5, z0 + 8.0), (0, z0 + 8.8)], VIF[0], 10, False)


def sabao_dome(B, x, y, z0, r=2.0):
    """[C : Sabao Dome au grove 33] dôme bas côtelé, anneau d'entrée [I]"""
    revolve(B, x, y, [(r * 1.08, z0 - .3), (r * 1.08, z0 + .6)], PASTEL[3], 24)
    coupole(B, x, y, z0 + .6, r, lambda co: BLANC if int((math.atan2(co.y + y, co.x - x) + 7) * 3.8) % 2 else PASTEL[0], 24, 6, .7)
    torus(B, x, y, z0 + .6, r * 1.1, .08, VIF[1], 32, 4)


def maison_ventes(B, x, y, z0, ang, rnd):
    """[C : maison des ventes aux enchères au grove 1] grand hall à façade de théâtre, fronton, marquise, toit arrondi [forme I]"""
    F = Frame(x, y, z0, ang); w, d = 5.0, 3.4
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 2.6, H('#d8b890'), .04)
    n = 12
    for k in range(n):                                                                             # toit en berceau
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        quad(B, F, [(-w / 2 - .1, -d / 2 * math.cos(a0), 2.6 + d / 2 * .7 * math.sin(a0)), (w / 2 + .1, -d / 2 * math.cos(a0), 2.6 + d / 2 * .7 * math.sin(a0)),
                    (w / 2 + .1, -d / 2 * math.cos(a1), 2.6 + d / 2 * .7 * math.sin(a1)), (-w / 2 - .1, -d / 2 * math.cos(a1), 2.6 + d / 2 * .7 * math.sin(a1))], H('#7a4a5a'), .03)
    for s in (-1, 1): quad(B, F, [(s * w / 2, -d / 2 * math.cos(a), 2.6 + d / 2 * .7 * math.sin(a)) for a in [math.pi * k / n for k in range(n + 1)]], H('#c8a880'), .03)
    box(B, F, -2.0, 2.0, d / 2, d / 2 + .25, 0, 3.4, H('#e8d0a8'), .03)                               # façade
    prism_x(B, F, -2.1, 2.1, d / 2 - .05, d / 2 + .35, 3.4, .7, H('#b86a4a'))
    for u in (-1.6, -.8, .8, 1.6): box(B, F, u - .12, u + .12, d / 2 + .25, d / 2 + .5, 0, 2.6, BLANC, .02)
    quad(B, F, [(-.5, d / 2 + .26, 0), (.5, d / 2 + .26, 0), (.5, d / 2 + .26, 1.5), (0, d / 2 + .26, 1.9), (-.5, d / 2 + .26, 1.5)], H('#4a2a24'), .02)
    box(B, F, -1.8, 1.8, d / 2 + .25, d / 2 + 1.1, 1.8, 1.92, H('#b84a4a'), .02)                       # marquise
    quad(B, F, [(-1.3, d / 2 + .27, 2.3), (1.3, d / 2 + .27, 2.3), (1.3, d / 2 + .27, 3.0), (-1.3, d / 2 + .27, 3.0)], H('#f0d070'), .02)   # enseigne vierge
    for k in range(5): box(B, F, -2.3 + k * .05, 2.3 - k * .05, d / 2 + 1.1 + k * .22, d / 2 + 1.32 + k * .22, -.4, .3 - k * .06, H('#d8ccb8'), .02)
    return 4.4


def base_marine(T, x, y, z0, rnd):
    """[C : base de la Marine au grove 66] enceinte blanche, bâtiment principal à toits bleus, tour carrée, mât sans drapeau ni emblème [forme I]"""
    B = T
    F = Frame(x, y, z0, math.pi / 2)
    for (u0, u1, v0, v1) in ((-2.6, 2.6, -2.6, -2.35), (-2.6, 2.6, 2.35, 2.6), (-2.6, -2.35, -2.6, 2.6), (2.35, 2.6, -2.6, 2.6)):
        if v0 > 2: box(B, F, u0, -.7, v0, v1, -.3, .8, BLANC, .02); box(B, F, .7, u1, v0, v1, -.3, .8, BLANC, .02); continue
        box(B, F, u0, u1, v0, v1, -.3, .8, BLANC, .02)
    box(B, F, -1.8, 1.8, -1.8, .6, -.3, 2.2, BLANC, .03)
    for e in range(2):
        for u in (-1.3, -.65, 0, .65, 1.3): quad(B, F, [(u - .14, .62, e * 1 + .5), (u + .14, .62, e * 1 + .5), (u + .14, .62, e * 1 + .95), (u - .14, .62, e * 1 + .95)], VITRE, .02)
    hip(B, F, -1.95, 1.95, -1.95, .75, 2.2, .8, BLEU_M)
    box(B, F, 1.0, 2.0, .9, 1.9, -.3, 4.2, BLANC, .03); hip(B, F, .9, 2.1, .8, 2.0, 4.2, .7, BLEU_M)
    quad(B, F, [(1.2, 1.91, 3.4), (1.8, 1.91, 3.4), (1.8, 1.91, 3.9), (1.2, 1.91, 3.9)], VITRE, .02)
    vs = C.bm_cyl(B.bm, F.p(-1.6, 1.6, 0), F.p(-1.6, 1.6, 5.5), .06, .05, 5); B.paint(vs, H('#c8c8c8'), .02)
    return 5.9


def pont_planches(B, a, b, z, w=1.1):
    """[C : ponts entre les racines] passerelle de planches sur pilotis, garde-corps"""
    ax, ay = a; bx, by = b; L_ = math.hypot(bx - ax, by - ay); ang = math.atan2(by - ay, bx - ax)
    F = Frame((ax + bx) / 2, (ay + by) / 2, 0, ang)
    box(B, F, -w / 2, w / 2, -L_ / 2, L_ / 2, z - .14, z, BOIS, .05, True, True)
    n = int(L_ / .9)
    for k in range(n + 1):
        v = -L_ / 2 + k * L_ / n
        for u in (-w / 2 + .05, w / 2 - .05):
            box(B, F, u - .05, u + .05, v - .05, v + .05, -1.0, z + .45, BOIS2, .02)
    for u in (-w / 2 + .05, w / 2 - .05): box(B, F, u - .04, u + .04, -L_ / 2, L_ / 2, z + .4, z + .47, BOIS2, .02)


def mangrove(B, x, y, z, s, rnd):
    """[I] petite mangrove de lagune : racines échasses, boule de feuillage"""
    for k in range(5):
        a = k / 5 * 2 * math.pi; vs = C.bm_tube(B.bm, [G(x + math.cos(a) * .7 * s, y + math.sin(a) * .7 * s, -.6), G(x + math.cos(a) * .35 * s, y + math.sin(a) * .35 * s, .5 * s), G(x, y, 1.0 * s)], lambda t: .07 * s, 4)
        B.paint(vs, ECORCE[3], .03)
    vs = C.bm_cyl(B.bm, G(x, y, .9 * s), G(x, y, 1.7 * s), .1 * s, .08 * s, 5); B.paint(vs, ECORCE[1], .03)
    vs = C.bm_ico(B.bm, G(x, y, 2.0 * s), .9 * s, 1, (1, 1, .7), .15, rnd.random() * 9); B.paint(vs, FEUILLE[rnd.randrange(4)], .05)


def palmier(B, x, y, z, s, rnd):
    vs = C.bm_tube(B.bm, [G(x, y, z - .2), G(x + .15 * s, y, z + 1.0 * s), G(x + .3 * s, y, z + 1.9 * s)], lambda t: .08 * s, 5); B.paint(vs, H('#9a7a54'), .03)
    for k in range(6):
        a = k / 6 * 2 * math.pi; tip = G(x + .3 * s + math.cos(a) * 1.0 * s, y + math.sin(a) * 1.0 * s, z + 1.5 * s)
        vs = C.bm_tube(B.bm, [G(x + .3 * s, y, z + 1.95 * s), tip], lambda t: .16 * s * (1 - t) + .02, 3); B.paint(vs, H('#4a9a3a'), .04)
