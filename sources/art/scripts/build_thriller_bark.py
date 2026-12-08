"""Thriller Bark — scène Blender détaillée (île 34), plan th_plan.py, kit rk_thriller.py.
Canon [C] / [I] : voir th_plan.py et art/data/fiches/thriller_bark.json.
Exclus : personnages, zombies, emblèmes, inscriptions, figure de proue, navires identifiables, symboles religieux.
Usage : python3 build_thriller_bark.py → art/blender/islands/thriller_bark.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_thriller as TB, rk_ruines as RU, rk_wano as WA, rk_hazard as HZ
from rk_port import barque
import th_plan as P

T0 = time.time(); rnd = random.Random(3434)
M, LV, B = RI.scene('TH'); H = C.hexc; DECOR = LV[1]
BS = L.Batch('TH_structures', DECOR, M['peint'], False); BV = L.Batch('TH_vegetation', DECOR, M['peint']); BR = L.Batch('TH_chemins', DECOR, M['peint'], False)
BC = L.Batch('TH_chaines', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'douve': return H('#3a4440')
    if z_ in ('cour', 'pont', 'mur'): return C.mix(H('#6e6a62'), H('#7c766a'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ == 'cimetiere': return C.mix(H('#5e6448'), H('#6a6a50'), .5 + .5 * math.sin(x * 2 + y * 1.4))
    if z_ == 'rempart': return H('#4e443c')
    if z_ == 'entree': return H('#6a6052')
    return C.mix(H('#4e4a3c'), H('#5c5a44'), .5 + .5 * math.sin(x * .7 + y * .55))   # forêt morte : terre grise [C brouillard ; I]


RI.sol('TH_sol', P, couleur, 33.0)
ex, ey, er = P.ENCEINTE
# mur intérieur en ruine à tours [C], ouvert dans l'axe du pont de douve
n = 28
ring = [(ex + math.cos(P.PONT_DOUVE + .11 + k / n * (2 * math.pi - .22)) * er, ey + math.sin(P.PONT_DOUVE + .11 + k / n * (2 * math.pi - .22)) * er) for k in range(n + 1)]
for a_, b_ in zip(ring, ring[1:]): RU.mur_ligne(BS, a_, b_, zg, 2.2, .55, rnd, TB.PIERRE[1])
for k in range(0, n + 1, 4):
    tx, ty = ring[k]
    if math.hypot(tx - P.BADGE3D[0], ty - P.BADGE3D[1]) > 3: TB.tour_ruine(BS, tx, ty, zg(tx, ty), rnd) if k % 8 == 0 else TB.tourelle(BS, tx, ty, zg(tx, ty), .75, 3.2, rnd)
# pont sur la douve [I]
a = P.PONT_DOUVE; F0 = (ex + math.cos(a) * (P.DOUVE[0] - .6), ey + math.sin(a) * (P.DOUVE[0] - .6)); F1 = (ex + math.cos(a) * (P.DOUVE[1] + .6), ey + math.sin(a) * (P.DOUVE[1] + .6))
RI.ruban(BR, RI.dense([F0, F1]), 2.0, .25, H('#5a5048'), lambda x, y: max(.9, zg(x, y)))
# rempart extérieur [C] le long de la côte, ouvert à la porte
m = 120; pts = []
for k in range(m + 1):
    t = k / m * 2 * math.pi
    if RI.angd(t, P.PORTE_A) < .1: pts.append(None); continue
    x, y = P.at_coast(t, .965); pts.append((x, y, zg(x, y)))
seg = []
for p in pts + [None]:
    if p is None:
        if len(seg) > 1: TB.rempart(BS, seg)
        seg = []
    else: seg.append(p)
px, py = P.at_coast(P.PORTE_A, .965); TB.porte(B[2], px, py, zg(px, py), P.PORTE_A + math.pi, rnd)
# manoir, tour-mât, pont-jardin [C]
mx, my = P.MANOIR; TB.manoir(B[1], mx, my, zg(mx, my), math.pi / 2 - .15, rnd)      # façade vers le sud
tx, ty = P.MAT; zh = TB.mat(B[4], tx, ty, zg(tx, ty), rnd)
ax, ay = mx + 3.6, my - 1.0; bx, by = tx - 2.3, ty + .9
TB.pont_mat(BS, (ax, ay), (bx, by), zg(tx, ty), zg(tx, ty) + 5.0, rnd)
# quatre chaînes du mur extérieur au mât [C]
for ca in P.CHAINES:
    cx, cy = P.at_coast(ca, .965); d = math.hypot(cx - tx, cy - ty)
    a0 = (tx + (cx - tx) / d * 1.9, ty + (cy - ty) / d * 1.9, zh + .1)
    TB.chaine(BC, a0, (cx, cy, zg(cx, cy) + 3.1), n=max(18, int(d / .9)))
# allée de la porte à la douve, cour [I]
RI.ruban(BR, RI.dense([P.at_coast(P.PORTE_A, .93 - k * .03) for k in range(6)] + [F1]), 1.6, .06, H('#6a6052'), zg)
RI.ruban(BR, RI.dense([F0, (mx + .5, my + 4.6)]), 1.4, .06, H('#7a7468'), zg)
# cimetière [C] : grille, tombes [I]
cx, cy, cr = P.CIMETIERE
g = [(cx + math.cos(k / 36 * 2 * math.pi) * (cr - .2), cy + math.sin(k / 36 * 2 * math.pi) * (cr - .2)) for k in range(37)]
TB.grille(BS, [(x, y, zg(x, y)) for x, y in g if P.zone(x, y) == 'cimetiere'])
for x, y, an, kind in P.tombes(): TB.tombe(B[3], x, y, zg(x, y), an + math.pi / 2, kind, rnd)
for k in range(3):
    a = P.PORTE_A + (k - 1) * .09; x, y = P.at_coast(a, 1.05); barque(B[2], x, y, .1, a + math.pi / 2, 1.3)
C.mark('PONTON', *P.at_coast(P.PORTE_A, 1.1), 0); C.mark('DRAPEAU_mat', tx, ty, zh + 8)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'dependance': TB.dependance(lv, x, y, z, b['ang'], b['w'], b['d'], rnd, b['etages'])
    elif t == 'masure': TB.masure(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: TB.loge(lv, x, y, z, b['ang'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (WA.arbre_mort if kind == 'mort' else HZ.tronc_calcine)(BV, x, y, zg(x, y), s * 1.6, rnd)
RI.finir('thriller_bark', list(B.values()) + [BS, BV, BR, BC], 'THRILLER BARK', nb, cnt, T0)
