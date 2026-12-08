"""Whole Cake Island — scène Blender détaillée (refonte du prototype dans la DA actuelle, 08/12/2026), kit rk_totland.py, plan wc_plan.py.
Canon [C] / [C?] / [I] : voir wc_plan.py et art/data/fiches/whole_cake.json.
Exclus : personnages, homies (objets vivants à visage), lettres et emblèmes, navires identifiables, copie de tout décor officiel.
Usage : python3 build_whole_cake.py → art/blender/islands/whole_cake.blend   (puis export_island.py whole_cake)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_totland as T
import wc_plan as P
from rk_port import Frame, box

T0 = time.time(); rnd = random.Random(1611)
M, LV, B = RI.scene('WC'); H = C.hexc; DECOR = LV[1]
BM = L.Batch('WC_monuments', DECOR, M['peint'], False); BL = L.Batch('WC_bougies', DECOR, M['peint'], False)
BV = L.Batch('WC_vegetation', DECOR, M['peint'], False); BE = L.Batch('WC_jus', DECOR, M['peint'], False)
BX = L.Batch('WC_port', DECOR, M['peint'], False); BR = L.Batch('WC_rues', DECOR, M['peint'], False)
zg = P.height


def nappe(Bt, cx, cy, r, z, col, seg=40, nr=4):
    """disque horizontal en anneaux concentriques, normales vers le haut (évite les n-gones et les éventails étirés)"""
    c = Bt.bm.verts.new(C.g2b(cx, cy, z)); rings = [[Bt.bm.verts.new(C.g2b(cx + math.cos(k / seg * 2 * math.pi) * r * j / nr, cy + math.sin(k / seg * 2 * math.pi) * r * j / nr, z)) for k in range(seg)] for j in range(1, nr + 1)]
    for k in range(seg): Bt.bm.faces.new((c, rings[0][(k + 1) % seg], rings[0][k]))
    for a, b in zip(rings, rings[1:]):
        for k in range(seg): Bt.bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    Bt.paint([c] + [v for r_ in rings for v in r_], col, .03)


def couleur(x, y, h, z_, q):
    n = .5 + .5 * math.sin(x * 1.3 + y * .6) * math.cos(y * 1.1 - x * .5)
    if z_ == 'mer' or h < -.4: return C.mix(H('#f0d0a8'), H('#e8c49c'), n)
    if z_ == 'lac': return T.JUS['lac']
    if z_.startswith('riv_'): return T.JUS[z_[4:]]
    if z_ == 'meringue': return C.mix(H('#fff6ea'), H('#f4e4cc'), n)
    if z_ == 'corail': return C.mix(H('#f8c8b0'), H('#f4b8a0'), n)
    if z_ in ('plage', 'port'): return C.mix(H('#f8dcc0'), H('#f0ccaa'), n)
    if z_ in ('chateau', 'parvis'): return C.mix(H('#fbe6ee'), H('#f6d8e4'), n)
    if z_ == 'bois': return C.mix(H('#5aae74'), H('#4a9e6a'), n)
    if z_ == 'city':
        if P.rue_d(x, y) < .55: return H('#fff0dc')
        return C.mix(H('#f6dcb8'), H('#f0cfa6'), n)
    if z_ == 'colline':                                                       # collines-gâteaux : couches de génoise et de crème [I]
        return [H('#f0c8a0'), H('#fff2e2'), H('#f6a8c8'), H('#fff2e2')][int(h * 2.2) % 4]
    return C.mix(H('#a4dc8c'), H('#92d07e'), n)


RI.sol('WC_sol', P, couleur, 36.0, .55)

# ------------------------------------------------------------------ jus : rivières et lac Aprico [C] (surface au-dessus du lit)
for kind, pts in (('jus', P.RIV_JUS), ('melon', P.RIV_MELON), ('lac', P.RIV_LAC)):
    w = 1.9 if kind != 'lac' else 2.5
    pts = [(x, y) for x, y in RI.dense(pts, .5) if math.hypot(x - P.LAC[0], y - P.LAC[1]) > P.LAC[2] - .4]   # pas de recouvrement avec le lac
    RI.ruban(BE, pts, w, 0, T.JUS[kind], zg, lambda x, y: P.K.pol(x, y)[2] < .985, plat=.07)
nappe(BE, P.LAC[0], P.LAC[1], P.LAC[2] + .15, .07, T.JUS['lac'], 40)

# ------------------------------------------------------------------ Whole Cake Chateau [C] (bougies au sommet), escalier vers Sweet City
cx, cy, cr = P.CHATEAU; face = math.atan2(P.CITY[1] - cy, P.CITY[0] - cx)
top = T.chateau(BM, BL, cx, cy, zg(cx, cy), cr * .82, face); C.mark('DRAPEAU_chateau', cx, cy, top + 1)

# ------------------------------------------------------------------ Sweet City [C] : rues de crème, ponts de biscuit sur la rivière de jus
S = P.CITY; rues = []
for a in (20, 110, 200, 290):
    t = math.radians(a); rues.append([(S[0] + math.cos(t) * d, S[1] + math.sin(t) * d) for d in [1.8 + k * .5 for k in range(int((S[2] - 1.8) / .5) + 1)]])
rues.append([(S[0] + math.cos(k / 120 * 2 * math.pi) * 5.5, S[1] + math.sin(k / 120 * 2 * math.pi) * 5.5) for k in range(121)])
rues.append(RI.dense([(S[0], S[1]), (cx + math.cos(face) * (cr + .5), cy + math.sin(face) * (cr + .5))], .5))
ponts = []
dans = lambda x, y: P.zone(x, y) in ('city', 'parvis', 'pres', 'colline')
for pts in rues:
    RI.ruban(BR, pts, 1.05, .06, H('#fff4e4'), zg, dans)
    run = []
    for k, (x, y) in enumerate(pts + [(1e3, 1e3)]):
        if P.zone(x, y).startswith('riv_'): run.append(k)
        elif run:
            a, b = max(run[0] - 2, 0), min(run[-1] + 2, len(pts) - 1); m = pts[(a + b) // 2]
            if any(math.hypot(m[0] - u, m[1] - v) < 2.2 for u, v in ponts): run = []; continue
            ponts.append(m); RI.ruban(BX, pts[a:b + 1], 1.2, 0, T.BISCUIT2, zg, plat=.45); run = []
# place centrale : fontaine de jus [I]
from rk_retrofutur import revolve
FX, FY = S[0] + 2.2, S[1] - 1.6; z = zg(FX, FY); revolve(BM, FX, FY, [(1.4, z - .2), (1.4, z + .35), (1.2, z + .35), (1.2, z + .2), (0, z + .2)], T.ROSE, 16, False)
nappe(BE, FX, FY, 1.15, z + .28, T.JUS['jus'], 16); T.etage(BM, FX, FY, z + .2, .35, 1.0, T.CREME2, T.ROSE, 8)

# ------------------------------------------------------------------ maisons de Sweet City et des prés [C : bonbons et biscuits]
sx, sy = P.at_coast(P.SOMBRE_A, .80)
nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y)
    if math.hypot(x - sx, y - sy) < 4.2 or math.hypot(x - FX, y - FY) < 2.0: continue
    if b['type'] == 'gateau': T.maison_gateau(B[b['niveau']], x, y, z, .5 * max(b['w'], b['d']), rnd)
    elif b['type'] == 'biscuit': T.maison_biscuit(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    else: T.maison_bonbon(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    nb += 1; cnt[b['type']] = cnt.get(b['type'], 0) + 1

# ------------------------------------------------------------------ Seducing Woods, sucettes, barbes à papa, sucres d'orge
F = {'foret': T.arbre_bois, 'sucette': T.sucette, 'barbe': T.barbe, 'sucre_orge': T.sucre_orge}
for x, y, s, kind, lv in P.arbres(): F[kind](BV, x, y, zg(x, y), s, rnd)

# ------------------------------------------------------------------ cascade de jus de pomme [C] et maison de Brûlée [C]
x0, y0 = P.CASCADE[0] - 1.6, P.CASCADE[1] - 2.0
T.cascade(BE, x0, y0, zg(x0, y0) + .1, P.CASCADE[0], P.CASCADE[1], .1, 1.6, T.JUS['pomme'])
bx, by = P.BRULEE; T.moulin(BM, bx, by, zg(bx, by), math.atan2(P.CASCADE[1] - by, P.CASCADE[0] - bx) + math.pi / 2, rnd)

# ------------------------------------------------------------------ collines-gâteaux [C : collines rondes ; formes I] : crème et fraise au sommet
for hx, hy, hr in P.COLLINES:
    if P.zone(hx, hy) != 'colline': continue
    z = zg(hx, hy)
    for k in range(7):
        a = k / 7 * 2 * math.pi; BV.paint(C.bm_ico(BV.bm, C.g2b(hx + math.cos(a) * .9, hy + math.sin(a) * .9, zg(hx + math.cos(a) * .9, hy + math.sin(a) * .9) + .15), .3, 1), T.CREME, .03)
    BV.paint(C.bm_ico(BV.bm, C.g2b(hx, hy, z + .55), 1, 1, (.5, .5, .62)), T.FRAISE, .04)

# ------------------------------------------------------------------ rive de meringue (sud-ouest) [C], coraux de la baie de l'est [C]
a0, a1 = P.MERINGUE; n = int((a1 - a0) / math.radians(3.2))
for k in range(n):
    a = a0 + (k + .5) * (a1 - a0) / n
    for f in (.95, .91) if k % 2 else (.93,):
        x, y = P.at_coast(a + rnd.uniform(-.01, .01), f); T.meringue(BV, x, y, zg(x, y), .9 + .5 * rnd.random())
for k in range(16):
    a = P.CORAIL_A + rnd.uniform(-.26, .26); x, y = P.at_coast(a, rnd.uniform(.94, 1.03)); T.corail(BV, x, y, max(zg(x, y), -.5), .9 + .6 * rnd.random(), rnd)

# ------------------------------------------------------------------ grand bâtiment-gâteau sombre (nord-ouest) [C]
T.gateau_sombre(BM, sx, sy, zg(sx, sy), 2.6)

# ------------------------------------------------------------------ port du lac [C : port ; formes I] : jetée en gaufrette, ponton du jeu
pa = P.PORT_A + .09; px, py = P.at_coast(pa, .97); dx, dy = math.cos(pa), math.sin(pa)
for k in range(8):
    Fr = Frame(px + dx * k * 1.5, py + dy * k * 1.5, 0, pa)
    box(BX, Fr, -1.1, 1.1, -.78, .78, .1, .42, T.BISCUIT if k % 2 else T.BISCUIT2, .04)
    for u in (-.55, 0, .55): box(BX, Fr, u - .06, u + .06, -.78, .78, .42, .46, T.BISCUIT2, .0)
    if k % 2 == 0:
        for sg in (-1, 1): T.bougie(BX, *(lambda p: (p.x, -p.y))(Fr.p(sg * 1.0, 0, 0)), -1.4, 2.0, .14, [T.ROSE2, T.CIEL][(k // 2) % 2])
C.mark('PONTON', px + dx * 12, py + dy * 12, 0); C.mark('DRAPEAU_ponton', px + dx * 12.5, py + dy * 12.5, 2.6)

import bmesh


def done_plat(Bt):
    def f():
        o = C.mk_obj(Bt.name, Bt.bm, Bt.coll, Bt.mat, Bt.smooth); o.data.color_attributes.active_color = o.data.color_attributes['Col']
        if Bt is BE: o['rk_lod_fixe'] = 1   # lac et rivières : pas de réduction de polygones à l'export
        return o
    return f


for Bt in (BE, BR):                                                         # nappes de jus et rues : normales vers le haut
    for f in Bt.bm.faces:
        f.normal_update()
        if f.normal.z < -.2: f.normal_flip()
    Bt.done = done_plat(Bt)
RI.finir('whole_cake', list(B.values()) + [BM, BL, BV, BE, BX, BR], 'WHOLE CAKE', nb, cnt, T0)
