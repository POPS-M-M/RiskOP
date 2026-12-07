"""Onigashima — scène Blender détaillée (île 27), kit rk_oni.py (+ bâtiments, château, torii de rk_wano), plan og_plan.py.
Canon [C] / [C?] / [I] : voir og_plan.py et art/data/fiches/onigashima.json.
Exclus : personnages, Jolly Roger et emblème d'équipage, navires identifiables, copie de tout décor officiel.
Usage : python3 build_onigashima.py → art/blender/islands/onigashima.blend   (puis export_island.py onigashima)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_oni as Q, rk_wano as W
from rk_port import navire, entrepot
import rk_g1 as G1
import og_plan as P

T0 = time.time(); rnd = random.Random(2727)
M, LV, B = RI.scene('OG'); H = C.hexc; DECOR = LV[1]
BC = L.Batch('OG_crane', DECOR, M['peint']); BE = L.Batch('OG_epee', DECOR, M['brillant'], False); BW = L.Batch('OG_wa', DECOR, M['peint'], False)
BV = L.Batch('OG_arbres', DECOR, M['peint']); BR = L.Batch('OG_allees', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'crane': return C.mix(H('#5a544e'), H('#6a625a'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ in ('port', 'port4'): return H('#9a948a')
    if z_ == 'roche' or q > .86: return C.mix(H('#3e3a38'), H('#55504a'), .5 + .5 * math.sin(x * 2.2 + y * 1.5))
    if z_ == 'epee': return H('#6a5a4a')
    return C.mix(H('#7a8a5a'), H('#8a8a6a'), .5 + .5 * math.sin(x * .9 + y * .7))


RI.sol('OG_sol', P, couleur, 27.0, .45)
cx, cy, cr = P.CRANE
top = Q.crane(BC, cx, cy, zg(cx, cy) - .3, cr, rnd)
ct = W.chateau(BW, cx, cy - cr * .15, top - 1.4, rnd, 3); C.mark('DRAPEAU_chateau', cx, cy - cr * .15, ct + .2)
ex, ey = P.EPEE; Q.epee(BE, ex, ey, zg(ex, ey), 20.0, rnd)
# allée de torii vers le port ouest [C? torii ; I]
x0 = cx - cr - 2.0
for k in range(5):
    x = x0 - k * 2.6
    if P.zone(x, cy) not in ('ville', 'port'): break
    W.torii(BW, x, cy, zg(x, cy), 0.0, .9)
RI.ruban(BR, [(x, cy) for x in [x0 + 1 - k * .5 for k in range(40)] if P.zone(x, cy) in ('ville', 'port')], 1.4, .07, H('#c8b890'), zg)
for k in range(14):
    a = k / 14 * 2 * math.pi; x, y = cx + math.cos(a) * (cr + 1.2), cy + math.sin(a) * (cr + 1.2)
    if P.zone(x, y) != 'mer' and math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) > 2.8: W.lanterne(BW, x, y, zg(x, y))

for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .14; x, y = P.at_coast(a, .93); G1.quai(B[1], x, y, a, 3.0, .9)
x, y = P.at_coast(P.PORT_A + .07, 1.14); navire(B[1], x, y, P.PORT_A + math.pi / 2, 3.6, rnd, voiles=H('#d8c8a8'), mats=1)
for kk in (-1, 1):
    a = P.PORT4_A + kk * .1; x, y = P.at_coast(a, .93); G1.quai(B[4], x, y, a, 3.0, .9)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'machiya': W.machiya(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'minka': W.minka(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: entrepot(lv, x, y, z, b['ang'], b['w'], b['d'], 1.0, H('#c8b8a0'), H('#3f4a4c'), rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (W.sakura if kind == 'sakura' else W.pin_jp)(BV, x, y, zg(x, y), s, rnd)
RI.finir('onigashima', list(B.values()) + [BC, BE, BW, BV, BR], 'ONIGASHIMA', nb, cnt, T0)
