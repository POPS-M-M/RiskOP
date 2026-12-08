"""RISK OP — kit ZOU (refonte 08/12/2026, DA actuelle : volumes facettés, couleurs franches, pièces lisibles à distance).
[C] Zunesha, éléphant géant qui marche dans la mer : pattes très hautes, oreilles déchirées, yeux enfoncés, peau fragile ; trompe qui
aspire l'eau de mer ; muraille qui entoure le pays, Porte d'entrée près de la queue avec tours de guet et cloches d'accueil ;
arbre « la Baleine » au tronc en forme de baleine à fanons courbée vers le haut ; bâtiments anciens encastrés dans la roche ;
Kurau conçue pour la pluie d'éruption (drains, aqueducs) ; arbres aux feuillages en boules d'écailles
(One Piece Wiki, « Zou », consulté le 08/12/2026).
[I] formes, couleurs, proportions, détails. Aucun personnage, aucune inscription, aucun emblème, aucune copie de décor officiel.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
from mathutils import Vector, noise
import rk_common as C
from rk_port import Frame, box, quad, prism_x
from rk_retrofutur import revolve, coupole

H = C.hexc
G = C.g2b
PEAU, PEAU2, PEAU3, PEAU_C = H('#8f8a9c'), H('#6e6a7e'), H('#a8a2b2'), H('#c4bccb')
IVOIRE, ONGLE, OEIL = H('#f2e8d0'), H('#e6dcc4'), H('#1c1a22')
ROC, ROC2, PIERRE, PIERRE2 = H('#b8ae98'), H('#9a907c'), H('#d8ccb0'), H('#c2b494')
ECORCE, ECORCE2, VENTRE_B = H('#7a6a5c'), H('#5e5048'), H('#c8bca8')
FEUILLES = [H('#4f9a48'), H('#3f8a44'), H('#68aa4c'), H('#2f7a46'), H('#7ab452')]
CHAUME, CHAUME2, BOIS, BOIS2 = H('#d8b060'), H('#c09048'), H('#8a6440'), H('#6b4a30')
EAU, EAU_M, OR = H('#5aa8d8'), H('#3a4a3a'), H('#e8b830')
TOITS = [H('#c86a3a'), H('#3a8a9a'), H('#d8a040'), H('#8a5aa0'), H('#4a7ab8')]


def peau(co):
    """[C : peau fragile] gris mauve, craquelures plus sombres (bruit), dessous plus foncé"""
    w = abs(noise.noise(co * .45)); k = 1 - min(1, w * 4.0)
    c = C.mix(PEAU, PEAU2, .6 * k)
    return C.mix(c, PEAU3, .25 * max(0, noise.noise(co * .15 + Vector((3, 1, 0)))))


def loft(B, rings, col, cap_top=False, cap_bot=False, var=.05):
    """surface entre anneaux de points Blender de même taille"""
    R_ = [[B.bm.verts.new(p) for p in r] for r in rings]; n = len(rings[0])
    for i in range(len(R_) - 1):
        for k in range(n): B.bm.faces.new((R_[i][k], R_[i][(k + 1) % n], R_[i + 1][(k + 1) % n], R_[i + 1][k]))
    if cap_top: B.bm.faces.new(R_[-1])
    if cap_bot: B.bm.faces.new(list(reversed(R_[0])))
    vs = [v for r in R_ for v in r]; B.paint(vs, col, var); return vs


def tube(B, pts, rf, col, seg=10, var=.05, sq=1.0):
    """tube facetté le long d'une polyligne (points du jeu) ; sq : aplatissement vertical de la section"""
    P = [Vector(G(*p)) for p in pts]; N = len(P); rings = []
    for i, p in enumerate(P):
        T = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized(); U = Vector((0, 0, 1)) if abs(T.z) < .9 else Vector((1, 0, 0))
        S = T.cross(U).normalized(); V = T.cross(S).normalized(); r = rf(i / (N - 1))
        rings.append([p + (S * math.cos(a) + V * math.sin(a) * sq) * r for a in [k / seg * 2 * math.pi for k in range(seg)]])
    return loft(B, rings, col, True, True, var)


def courbe(pts, n=5):
    return [tuple(v) for v in C.catmull([Vector(p) for p in pts], n)]


# ------------------------------------------------------------------ Zunesha
def flancs(B, P, NA=96):
    """flancs du dos jusqu'au ventre : anneaux elliptiques (même découpe angulaire que le sol du dos)"""
    cx, cy, ax, ay = P.DOS; rings = []
    prof = [(1.0, None), (1.07, -2.2), (1.1, -4.6), (1.06, -7.2), (.94, -9.6), (.72, -10.6), (.38, -11.0)]
    for f, dz in prof:
        ring = []
        for k in range(NA):
            a = k / NA * 2 * math.pi; x, y = cx + math.cos(a) * ax * f, cy + math.sin(a) * ay * f
            xe, ye = cx + math.cos(a) * ax * .999, cy + math.sin(a) * ay * .999; ze = P.height(xe, ye)
            ring.append(G(x, y, ze if dz is None else ze + dz * (1 + .04 * math.sin(a * 5))))
        rings.append(ring)
    return loft(B, rings, peau, False, True, .04)


def dos(B, P, couleur, NA=96, NR=34):
    """dessus du dos (sol peint) : maillage polaire elliptique, raccordé exactement aux flancs"""
    cx, cy, ax, ay = P.DOS; colL = B.bm.verts.layers.float_color.get('Col') or B.col
    rings = []
    for j in range(1, NR + 1):
        f = (j / NR) ** .8 * .999; ring = []
        for k in range(NA):
            a = k / NA * 2 * math.pi; x, y = cx + math.cos(a) * ax * f, cy + math.sin(a) * ay * f; h = P.height(x, y)
            v = B.bm.verts.new(G(x, y, h)); v[B.col] = couleur(x, y, h, P.zone(x, y), f); ring.append(v)
        rings.append(ring)
    c = B.bm.verts.new(G(cx, cy, P.height(cx, cy))); c[B.col] = couleur(cx, cy, 0, P.zone(cx, cy), 0)
    for k in range(NA): B.bm.faces.new((c, rings[0][k], rings[0][(k + 1) % NA]))
    for i in range(NR - 1):
        for k in range(NA): B.bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][(k + 1) % NA], rings[i][(k + 1) % NA]))


def patte(B, x, y, z_haut, r):
    """[C : pattes très hautes] colonne facettée, genou, pied évasé et ongles"""
    prof = [(r * 1.32, -2.2), (r * 1.3, .6), (r * 1.08, 1.8), (r * .98, 4.5), (r * 1.06, 6.4), (r * .98, 8.0), (r * 1.08, z_haut)]
    revolve(B, x, y, prof, peau, 12, False, False, .04)
    for k in range(3):
        a = math.pi / 2 + (k - 1) * .42; px, py = x + math.cos(a) * r * 1.28, y + math.sin(a) * r * 1.28
        B.paint(C.bm_ico(B.bm, G(px, py, .1), 1, 1, (.85, .55, .75)), ONGLE, .03)


def tete(B, P):
    """tête, front, yeux enfoncés [C], défenses, trompe qui plonge dans la mer [C : aspire l'eau de mer]"""
    x, y, z = P.TETE
    B.paint(C.bm_ico(B.bm, G(x, y - 3.5, z + .5), 1, 2, (8.0, 5.5, 6.2), .05, 4), peau)          # cou
    B.paint(C.bm_ico(B.bm, G(x, y, z), 1, 2, (8.6, 6.4, 7.6), .05, 2), peau)                      # crâne
    B.paint(C.bm_ico(B.bm, G(x, y + 2.6, z + 3.4), 1, 2, (6.8, 4.2, 4.0), .04, 7), peau)          # front bombé
    for s in (-1, 1):
        B.paint(C.bm_ico(B.bm, G(s * 4.6, y + 5.2, z + 1.8), 1, 1, (1.9, 1.0, 1.4)), PEAU2, .02)  # orbite enfoncée
        B.paint(C.bm_ico(B.bm, G(s * 4.5, y + 5.7, z + 1.8), 1, 1, (.75, .4, .6)), OEIL, .0)
        t = courbe([(s * 3.4, y + 5.0, z - 3.4), (s * 4.6, y + 8.0, z - 5.6), (s * 4.4, y + 10.6, z - 4.4), (s * 3.6, y + 11.6, z - 2.2)], 3)
        tube(B, t, lambda u: 1.15 - .85 * u, IVOIRE, 8, .03)
    tr = courbe([(0, y + 5.6, z - 1.2), (0, y + 8.6, z - 4.8), (0, y + 10.4, z - 10.0), (0, y + 11.0, z - 15.0), (0, y + 11.2, z - 19.2)], 4)
    tube(B, tr, lambda u: 2.6 - 1.3 * u, lambda co: C.mix(peau(co), PEAU3, .35 * (math.sin(co.z * 3.2) > .6)), 12, .03)
    B.paint(C.bm_ico(B.bm, G(0, y + 6.4, z - 4.6), 1, 1, (2.6, 1.2, 1.1)), H('#5a3a42'), .02)        # bouche


def oreille(B, s, P):
    """[C : oreilles déchirées] grande oreille plate, bord inférieur en lambeaux, intérieur rosé"""
    x0, y0, z0 = s * 6.8, P.TETE[1] - 1.2, P.TETE[2] + 4.5
    out = [(0, 0), (4, 2.2), (9, 1.6), (12.2, -1.5), (12.8, -6), (11.6, -9.5), (10.4, -8.6), (9.6, -11.6), (8.0, -10.4), (6.6, -13.6),
           (5.0, -11.8), (3.6, -13.0), (2.2, -10.2), (.6, -9.2)]                                     # dents = déchirures
    def pt(u, w, e):
        return G(x0 + s * u * math.cos(.35), y0 + u * math.sin(.35) * .6 + e, z0 + w)
    for e, col in ((0.0, PEAU), (.7, H('#c49aa6'))):
        vs = [B.bm.verts.new(pt(u * (1 if e == 0 else .86) + (0 if e == 0 else .7), w * (1 if e == 0 else .86) - (0 if e == 0 else .8), e)) for u, w in out]
        B.bm.faces.new(vs if s > 0 else list(reversed(vs))); B.paint(vs, col if e else peau, .05)
    back = [B.bm.verts.new(pt(u, w, -.6)) for u, w in out]; B.bm.faces.new(list(reversed(back)) if s > 0 else back); B.paint(back, PEAU2, .05)


def queue(B, P):
    y = P.DOS[1] - P.DOS[3]
    tube(B, courbe([(0, y + .8, 16.4), (0, y - 1.6, 13.0), (0, y - 2.4, 9.0), (0, y - 2.2, 6.2)], 3), lambda u: .9 - .45 * u, peau, 8)
    B.paint(C.bm_ico(B.bm, G(0, y - 2.2, 5.4), 1, 1, (.9, .9, 1.5), .3, 5), H('#3a3440'), .05)


# ------------------------------------------------------------------ pays sur le dos
def muraille(B, P, ouverture):
    """[C : muraille qui entoure le pays] mur de pierre crénelé sur le pourtour du dos, ouvert à la Porte"""
    cx, cy, ax, ay = P.DOS; n = 120
    for k in range(n):
        a0, a1 = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi
        if any(min(abs(a - o), 2 * math.pi - abs(a - o)) < .09 for a in (a0, a1) for o in ouverture): continue
        p0 = (cx + math.cos(a0) * ax * .955, cy + math.sin(a0) * ay * .955); p1 = (cx + math.cos(a1) * ax * .955, cy + math.sin(a1) * ay * .955)
        xm, ym = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; L_ = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        F = Frame(xm, ym, P.height(xm, ym), ang - math.pi / 2)
        box(B, F, -L_ / 2 - .03, L_ / 2 + .03, -.3, .3, -.6, 1.15, PIERRE if k % 2 else PIERRE2, .05)
        if k % 2 == 0: box(B, F, -L_ / 4, L_ / 4, -.34, .34, 1.15, 1.5, PIERRE2, .04)


def tour_guet(B, x, y, z0, h, r):
    """[C : tours de guet de la Porte, cloches d'accueil] tour ronde, galerie, toit conique, cloche dorée"""
    revolve(B, x, y, [(r * 1.1, z0 - .5), (r, z0 + h * .3), (r * .92, z0 + h)], PIERRE, 10, True)
    revolve(B, x, y, [(r * 1.25, z0 + h), (r * 1.25, z0 + h + .25)], BOIS2, 10, True)
    for k in range(4):
        a = k / 4 * 2 * math.pi + .4; revolve(B, x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05, [(.1, z0 + h + .25), (.1, z0 + h + 1.5)], BOIS2, 4, True)
    revolve(B, x, y, [(r * 1.4, z0 + h + 1.5), (0, z0 + h + 3.2)], H('#b8583a'), 10, False)
    revolve(B, x, y, [(.12, z0 + h + 1.45), (.45, z0 + h + .75), (.5, z0 + h + .6)], OR, 8, False)


def porte(B, P):
    """[C : Porte d'entrée près du bord de la croupe, à côté de la queue] arche de pierre, vantaux de bois, deux tours"""
    x, y = P.PORTE; z = P.height(x, y); F = Frame(x, y, z, -math.pi / 2)
    box(B, F, -2.6, -1.3, -.6, .6, -.6, 4.2, PIERRE); box(B, F, 1.3, 2.6, -.6, .6, -.6, 4.2, PIERRE)
    box(B, F, -2.6, 2.6, -.65, .65, 3.2, 4.6, PIERRE2)
    prism_x(B, F, -2.9, 2.9, -.9, .9, 4.6, 1.2, H('#b8583a'))
    box(B, F, -1.3, -.05, .05, .2, -.2, 3.0, BOIS); box(B, F, .05, 1.3, .05, .2, -.2, 3.0, BOIS)
    for s in (-1, 1): tour_guet(B, x + s * 4.0, y + .6, P.height(x + s * 4.0, y + .6), 5.2, 1.15)


def maison_roc(B, x, y, z0, ang, w, d, etages, rnd):
    """[C : bâtiments anciens encastrés dans la roche ; drains pour la pluie d'éruption] façade taillée dans un bloc rocheux"""
    F = Frame(x, y, z0, ang); h = .95 * etages + .5
    p = F.p(0, -d * .2, h * .35)
    B.paint(C.bm_ico(B.bm, p, 1, 1, (w * .78, d * .78, h * .72), .22, x * 3 + y), lambda co: C.mix(ROC, ROC2, .5 + .5 * noise.noise(co * .8)), .05)
    box(B, F, -w * .42, w * .42, d * .05, d * .42, -.3, h * .78, PIERRE, .04)
    box(B, F, -w * .48, w * .48, d * .0, d * .48, h * .78, h * .86, PIERRE2, .03)            # terrasse
    for e in range(etages):
        for u in ((-w * .2, w * .2) if w > 1.2 else (0,)):
            if e == 0 and abs(u) < .1: continue
            quad(B, F, [(u - .15, d * .425, e * .95 + .25), (u + .15, d * .425, e * .95 + .25), (u + .15, d * .425, e * .95 + .62), (u - .15, d * .425, e * .95 + .62)], H('#2a3442'), .02)
    quad(B, F, [(-.18, d * .425, 0), (.18, d * .425, 0), (.18, d * .425, .62), (0, d * .425, .74), (-.18, d * .425, .62)], BOIS2, .02)
    box(B, F, w * .3, w * .38, d * .42, d * .7, h * .78, h * .84, H('#6a8aa0'), .02)            # gargouille (drain)
    if rnd.random() < .5: box(B, F, -w * .25, w * .1, -d * .2, d * .3, h * .86, h * .86 + .7, TOITS[rnd.randrange(5)], .04)


def _pt(F, u, v, z):
    p = F.p(u, v, z); return (p.x, -p.y)


def hutte(B, x, y, z0, s, rnd):
    """[I] maison des Gardiens : soubassement de pierre, murs de bois, toit de chaume conique"""
    revolve(B, x, y, [(s * 1.0, z0 - .4), (s * 1.0, z0 + .35)], PIERRE2, 8, False)
    revolve(B, x, y, [(s * .92, z0 + .35), (s * .9, z0 + 1.3)], BOIS if rnd.random() < .6 else H('#e8d8b0'), 8, False)
    revolve(B, x, y, [(s * 1.32, z0 + 1.2), (s * .5, z0 + 1.9), (0, z0 + 2.4)], CHAUME if rnd.random() < .6 else CHAUME2, 8, False)


def aqueduc(B, Be, pts, zg, z_off=1.4):
    """[C : aqueducs de Kurau] canal sur arches, eau visible ; pente douce vers les bords du dos"""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L_ = math.hypot(bx - ax, by - ay); n = max(1, int(L_ / 1.6)); ang = math.atan2(by - ay, bx - ax)
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n; x0, y0 = ax + (bx - ax) * t0, ay + (by - ay) * t0; x1, y1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; zt = max(zg(x0, y0), zg(x1, y1)) + z_off
            F = Frame(xm, ym, 0, ang - math.pi / 2); l2 = L_ / n / 2
            box(B, F, -l2, l2, -.42, .42, zt, zt + .32, PIERRE, .04)
            box(B, F, -l2, l2, -.42, -.3, zt + .32, zt + .55, PIERRE2, .03); box(B, F, -l2, l2, .3, .42, zt + .32, zt + .55, PIERRE2, .03)
            box(Be, F, -l2, l2, -.3, .3, zt + .32, zt + .45, EAU, .03)
            zb = zg(xm, ym); box(B, F, -.22, .22, -.36, .36, zb - .3, zt, PIERRE2 if k % 2 else PIERRE, .04)


def fontaine(B, Be, x, y, z):
    """place centrale de Kurau : bassin collecteur de la pluie [C : drains] (forme I)"""
    revolve(B, x, y, [(1.7, z - .2), (1.7, z + .45), (1.45, z + .45), (1.45, z + .2)], PIERRE, 16, False)
    revolve(Be, x, y, [(1.46, z + .3), (0, z + .3)], EAU, 16, False)
    revolve(B, x, y, [(.35, z), (.3, z + 1.4), (.6, z + 1.6), (.62, z + 1.75)], PIERRE2, 10, True)


def arbre_boule(B, x, y, z, s, rnd):
    """[C : arbres aux feuillages en boules d'écailles] tronc fin, deux ou trois boules facettées"""
    revolve(B, x, y, [(.16 * s, z - .3), (.11 * s, z + 1.9 * s)], ECORCE, 5, False)
    n = 1 + rnd.randrange(3)
    for k in range(n):
        a = rnd.uniform(0, 6.28); d = .0 if k == 0 else .55 * s; zz = z + (1.9 + .55 * k) * s
        B.paint(C.bm_ico(B.bm, G(x + math.cos(a) * d, y + math.sin(a) * d, zz), (.85 - .15 * k) * s, 1, (1, 1, 1), .18, x + y + k),
                FEUILLES[rnd.randrange(5)], .12)


def saule(B, x, y, z, s, rnd):
    """[I] arbre du marais : tronc tordu, houppier sombre retombant"""
    revolve(B, x, y, [(.2 * s, z - .3), (.13 * s, z + 1.6 * s)], ECORCE2, 5, False)
    B.paint(C.bm_ico(B.bm, G(x, y, z + 1.6 * s), .95 * s, 1, (1.1, 1.1, .75), .25, x * y), H('#3e5a38'), .08)


def baleine(B, Bf, x, y, z0, rnd):
    """[C : arbre « la Baleine », tronc en forme de baleine à fanons courbée vers le haut] tronc ovale qui sort du sol vers le nord
    puis se dresse ; gorge plissée claire ; nageoires-branches ; queue en éventail au sommet ; houppier en boules d'écailles"""
    axe = courbe([(x + .4, y + 3.2, z0 - .8), (x, y + .6, z0 + 2.4), (x - .4, y - 1.0, z0 + 7.0), (x - .2, y - 1.4, z0 + 11.5), (x + .2, y - .8, z0 + 15.0)], 5)
    def prof(t):                                                                     # tête massive, ventre, pédoncule fin
        if t < .22: return 2.5 + 3.0 * t
        return max(.55, 3.16 * (1 - ((t - .22) / .78) ** 1.15))
    def col(co):
        sud = co.y < -y - .4                                                         # Blender y = -y du jeu : gorge vers le sud
        plis = math.sin(co.z * 4.2) > -.1
        return C.mix(C.mix(ECORCE, ECORCE2, .5 + .5 * noise.noise(co * .6)), VENTRE_B, .85 if (sud and plis) else 0)
    tube(B, axe, prof, col, 14, .04, .8)
    top = axe[-1]
    zh = axe[3][2]
    for s in (-1, 1):
        p = axe[len(axe) // 3]                                                       # nageoires pectorales devenues branches
        tube(B, [p, (p[0] + s * 3.6, p[1] + .8, p[2] - .6), (p[0] + s * 5.4, p[1] + 1.0, p[2] + .8)], lambda u: .85 - .6 * u, ECORCE, 6, .04, .45)
        B.paint(C.bm_ico(B.bm, G(p[0] + s * 5.8, p[1] + 1.0, p[2] + 2.0), 1.7, 1, (1, 1, .85), .2, s + 9), FEUILLES[(s + 2) % 5], .1)
        # queue en éventail (lobe plat, élargi, relevé) au sommet du tronc
        lobe = [(0, 0), (1.8, .5), (3.8, 1.6), (5.4, 2.8), (5.0, 1.2), (4.2, .2), (2.6, -.5)]
        vs = [B.bm.verts.new(G(top[0] + s * u * 1.5, top[1] + .2 * w, top[2] + w * 1.3 + u * .35)) for u, w in lobe]
        vb = [B.bm.verts.new(G(top[0] + s * u * 1.5, top[1] + .2 * w - .35, top[2] + w * 1.3 + u * .35)) for u, w in lobe]
        B.bm.faces.new(vs if s > 0 else list(reversed(vs))); B.bm.faces.new(list(reversed(vb)) if s > 0 else vb)
        n_ = len(lobe)
        for i in range(n_): B.bm.faces.new((vs[i], vs[(i + 1) % n_], vb[(i + 1) % n_], vb[i]))
        B.paint(vs + vb, ECORCE, .04)
    for k in range(9):
        a = k / 9 * 2 * math.pi; r = 3.6 + 1.2 * (k % 2)
        Bf.paint(C.bm_ico(Bf.bm, G(top[0] + math.cos(a) * r, top[1] + math.sin(a) * r, top[2] + 4.2 + (k % 3) * .8), 2.2 + .4 * (k % 2), 1, (1, 1, .85), .22, k),
                 FEUILLES[k % 5], .1)
    Bf.paint(C.bm_ico(Bf.bm, G(top[0], top[1], top[2] + 6.0), 3.2, 1, (1, 1, .8), .2, 31), FEUILLES[2], .1)
    return top


def roseaux(B, x, y, z, rnd):
    for k in range(4):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0, .5); px, py = x + math.cos(a) * d, y + math.sin(a) * d
        revolve(B, px, py, [(.05, z - .1), (.02, z + .8 + rnd.random() * .4)], H('#6a7a3a'), 3, False)


def escalier_patte(B, x, y, r, z0, z1, tours=2.3, n=70):
    """[C? : montée par une patte avant ; forme I] escalier de bois en colimaçon autour de la patte, rampe de corde"""
    for k in range(n):
        t = k / n; a = t * tours * 2 * math.pi + 2.0; z = z0 + (z1 - z0) * t; rr = r * 1.32 + .9
        F = Frame(x + math.cos(a) * rr, y + math.sin(a) * rr, z, a)
        box(B, F, -.6, .6, -.85, .85, -.12, .1, BOIS if k % 2 else BOIS2, .04)
        if k % 3 == 0: box(B, F, -.05, .05, .78, .86, .1, 1.0, BOIS2, .02)


def echelle_flanc(B, P, a, n=26):
    """[I] échelle de corde qui monte du haut de l'escalier, le long du flanc, jusqu'à la muraille"""
    cx, cy, ax, ay = P.DOS
    prof = [(1.06, -7.2), (1.1, -4.6), (1.07, -2.2), (1.0, 0.0), (.95, .3)]
    pts = []
    for f, dz in prof:
        xe, ye = cx + math.cos(a) * ax * .999, cy + math.sin(a) * ay * .999; ze = P.height(xe, ye)
        pts.append((cx + math.cos(a) * ax * (f + .025), cy + math.sin(a) * ay * (f + .025), ze + dz * (1 + .04 * math.sin(a * 5)) + (.6 if dz == .3 else 0)))
    pts = courbe(pts, 6); N = len(pts); t = (-math.sin(a), math.cos(a))
    for s in (-1, 1): tube(B, [(p[0] + t[0] * s * .5, p[1] + t[1] * s * .5, p[2]) for p in pts], lambda u: .07, H('#c8a868'), 4, .02)
    for k in range(0, N, 1):
        p = pts[k]; tube(B, [(p[0] - t[0] * .5, p[1] - t[1] * .5, p[2]), (p[0] + t[0] * .5, p[1] + t[1] * .5, p[2])], lambda u: .06, BOIS, 4, .02)
