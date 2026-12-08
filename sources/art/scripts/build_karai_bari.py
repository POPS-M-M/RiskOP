"""Karai Bari — scène Blender détaillée (île 29), kit rk_cirque.py, plan kb_plan.py.
Canon [C] / [C?] / [I] : voir kb_plan.py et art/data/fiches/karai_bari.json.
Exclus : personnages et statues de personnages, Jolly Roger, emblèmes, inscriptions, navires identifiables.
Usage : python3 build_karai_bari.py → art/blender/islands/karai_bari.blend   (puis export_island.py karai_bari)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_cirque as Q, rk_g1 as G1, rk_lib as LB
from rk_port import navire, entrepot, maison, MURS, TOITS
import rk_retrofutur as RF
import kb_plan as P

T0 = time.time(); rnd = random.Random(2929)
M, LV, B = RI.scene('KB'); H = C.hexc; DECOR = LV[1]
BQ = L.Batch('KB_chapiteau', DECOR, M['peint'], False); BA = L.Batch('KB_arene', DECOR, M['peint'], False)
BV = L.Batch('KB_vegetation', DECOR, M['peint']); BR = L.Batch('KB_allees', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'colline': return C.mix(H('#b8603a'), H('#9a4a2e'), .5 + .5 * math.sin(x * 1.1 + y * .8 + h))
    if z_ in ('qg', 'arene', 'port'): return H('#d8c49a')
    if z_ == 'rivage': return C.mix(H('#e0cc9a'), H('#c8a878'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#c8a46a'), H('#b89a62'), .5 + .5 * math.sin(x * .9 + y * .7))


RI.sol('KB_sol', P, couleur, 33.0)
qx, qy, qr = P.QG; top = Q.chapiteau(BQ, qx, qy, zg(qx, qy), qr, rnd); C.mark('DRAPEAU_qg', qx, qy, top)
ax, ay, ar = P.ARENE; Q.arene(BA, ax, ay, zg(ax, ay), ar, rnd)
RI.ruban(BR, [(qx + qr + 1 + k * .5, qy + (ay - qy) * k / 16) for k in range(17)], 1.4, .07, H('#e8d4a8'), zg)
for k in range(6):
    a = k / 6 * 2 * math.pi + .5; x, y = qx + math.cos(a) * (qr + 1.6), qy + math.sin(a) * (qr + 1.6)
    if math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) > 2.8: Q.panneau(BA, x, y, zg(x, y), a)
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .13; x, y = P.at_coast(a, .93); G1.quai(B[1], x, y, a, 3.2, 1.0)
x, y = P.at_coast(P.PORT_A, 1.13); navire(B[1], x, y, P.PORT_A + math.pi / 2, 3.8, rnd, voiles=H('#f0d8d0'), mats=2)
# flotte de la Marine qui encercle l'île (niveau 4) [C : encerclement ; navires génériques I]
for k in range(6):
    a = k / 6 * 2 * math.pi + .3
    if abs(((a - P.PORT_A) + math.pi) % (2 * math.pi) - math.pi) < .4: continue
    x, y = P.at_coast(a, 1.22); G1.cuirasse(B[4], x, y, a + math.pi / 2, 5.0, rnd)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'tente': Q.tente(lv, x, y, z, b['ang'], b['w'] / 2, rnd)
    elif t == 'caserne': G1.bloc(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'maison': maison(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], 'terrasse' if rnd.random() < .5 else 'pignon', [MURS['ocre'], MURS['rose'], MURS['creme']][rnd.randrange(3)], [TOITS['tuile'], H('#a8402e')][rnd.randrange(2)], rnd, hfloor=.85)
    else: entrepot(lv, x, y, z, b['ang'], b['w'], b['d'], 1.0, H('#c8b8a0'), H('#7a4a34'), rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (Q.arbuste_sec if kind == 'sec' else RF.palmier)(BV, x, y, zg(x, y), s, rnd)
RI.finir('karai_bari', list(B.values()) + [BQ, BA, BV, BR], 'KARAI BARI', nb, cnt, T0)
