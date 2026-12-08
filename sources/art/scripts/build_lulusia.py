"""Lulusia — scène Blender détaillée (île 31, montrée avant sa destruction), kit rk_lulusia.py, plan lu_plan.py.
Canon [C] / [I] : voir lu_plan.py et art/data/fiches/lulusia.json.
Exclus : personnages, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Usage : python3 build_lulusia.py → art/blender/islands/lulusia.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_lulusia as Q, rk_g1 as G1, rk_goa as GO, rk_toscane as T
from rk_port import navire, entrepot
import lu_plan as P

T0 = time.time(); rnd = random.Random(3131)
M, LV, B = RI.scene('LU'); H = C.hexc; DECOR = LV[1]
BP = L.Batch('LU_palais', DECOR, M['peint'], False); BM = L.Batch('LU_paliers', DECOR, M['peint'], False)
BV = L.Batch('LU_arbres', DECOR, M['peint']); BR = L.Batch('LU_routes', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'riviere': return H('#3a6a8a')
    if z_.startswith('terrasse') or z_ in ('palais', 'port'): return C.mix(H('#d8d0bc'), H('#c8c0aa'), .5 + .5 * math.sin(x * 1.5 + y))
    if z_ == 'talus': return H('#8aa060')
    if z_ == 'rivage': return C.mix(H('#e0d4a8'), H('#b8b090'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'foret': return C.mix(H('#3e7a3a'), H('#4a8a42'), .5 + .5 * math.sin(x * .7 + y * .6))
    return C.mix(H('#8ab05a'), H('#a0b864'), .5 + .5 * math.sin(x * .5 + y * .45))


RI.sol('LU_sol', P, couleur, 35.0)
cx, cy, cr = P.COLLINE
top = Q.palais(BP, cx, cy, P.TERRASSES[-1][1], rnd); C.mark('DRAPEAU_palais', cx, cy, top)
for (r, z), (r2, z2) in zip(P.TERRASSES, [(None, 1.0)] + P.TERRASSES[:-1]):
    Q.mur_palier(BM, cx, cy, r, z2 if r2 else 1.0, z, lambda x, y: abs(y - cy) > .9 or x > cx)
for (r_out, z_lo), (r_in, z_hi) in zip(P.TERRASSES[:-1], P.TERRASSES[1:]):                # grand escalier ouest
    Q.escalier(BM, cx - r_out - .3, cy, cx - r_in + .3, cy, z_lo, z_hi, 1.4)
Q.escalier(BM, cx - cr - 1.8, cy, cx - cr + .3, cy, 1.0, P.TERRASSES[0][1], 1.6)
# routes [I]
def ligne(a, b, w=1.2):
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / .5) + 1
    RI.ruban(BR, [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n + 1)], w, .07, H('#e0d4b0'), zg, ok=lambda x, y: P.zone(x, y) not in ('riviere', 'mer'))
ligne((cx - cr - 1.8, cy), (-8, 2)); ligne((cx, cy - cr - .5), P.at_coast(P.PORT_A, .86)); ligne((-8, 2), P.at_coast(P.FORT_A, .86), 1.0)
# pont sur la rivière [I]
from rk_port import pont_arche
for xx in [k * .5 - 30 for k in range(60)]:
    if P.riviere(xx, -6 + .9 * (-xx - 4) + 2.5 * math.sin(xx * .25)) and abs(xx + 14) < .3: pont_arche(BM, xx, -6 + .9 * (-xx - 4) + 2.5 * math.sin(xx * .25), .9, 2.4, 1.0, 1.4, -.6)
# port, fort (niveau 4) [I]
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .13; x, y = P.at_coast(a, .93); G1.quai(B[1], x, y, a, 3.0, 1.0)
x, y = P.at_coast(P.PORT_A + .1, 1.13); navire(B[1], x, y, P.PORT_A + math.pi / 2, 3.8, rnd)
fx, fy = P.at_coast(P.FORT_A, .88); Q.fort(B[4], fx, fy, zg(fx, fy), P.FORT_A, rnd)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'maison': Q.maison(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'ferme': GO.ferme(lv, x, y, z, b['ang'], b['w'] * .7, b['d'] * .8, rnd)
    else: entrepot(lv, x, y, z, b['ang'], b['w'], b['d'], 1.0, H('#e4dccb'), H('#3e7a6a'), rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
from rk_port import cypres
for x, y, s, kind, lv in P.arbres():
    if kind == 'feuillu': GO.feuillu(BV, x, y, zg(x, y), s, rnd)
    else: cypres(BV, x, y, zg(x, y), s)
RI.finir('lulusia', list(B.values()) + [BP, BM, BV, BR], 'LULUSIA', nb, cnt, T0)
