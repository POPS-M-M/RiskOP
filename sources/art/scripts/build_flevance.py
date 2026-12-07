"""Flevance — scène Blender détaillée (île 41), plan fl_plan.py, kit rk_flevance.py ; château de rk_drum (palette blanche, toits
gris-bleu pâle), entrées de mine de rk_aimant.
Canon [C] / [I] : voir fl_plan.py et art/data/fiches/flevance.json.
Exclus : personnages, emblèmes, inscriptions, symboles religieux, navires identifiables.
Usage : python3 build_flevance.py → art/blender/islands/flevance.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_flevance as FV, rk_drum as DR, rk_aimant as AI, rk_anglais as A
from rk_port import barque
import fl_plan as P

T0 = time.time(); rnd = random.Random(4141)
M, LV, B = RI.scene('FL'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('FL_vegetation', DECOR, M['peint']); BR = L.Batch('FL_chemins', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'colline': return C.mix(H('#e8eaf0'), H('#d4d8e0'), .5 + .5 * math.sin(h * 1.3 + x))
    if z_ in ('ville', 'port', 'hopital', 'palais'): return C.mix(H('#f6f6f8'), H('#e2e4ea'), (int(x * 2) + int(y * 2)) % 2 * .6)   # carreaux blancs [C]
    if z_ == 'rivage': return C.mix(H('#eceef2'), H('#b8bcc4'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#f4f5f8'), H('#e6e9ef'), .5 + .5 * math.sin(x * .6 + y * .5))       # herbe blanche [C]


RI.sol('FL_sol', P, couleur, 33.0)
px, py, pr, ph = P.PALAIS
DR.BLEU[:] = FV.TOIT                                    # même château que Drum, toits gris-bleu pâle de Flevance [I]
top = DR.chateau(B[4], px, py, zg(px, py), rnd, math.atan2(P.VILLE[1] - py, P.VILLE[0] - px))
cx, cy, cr, ch = P.COLLINE
for a in P.MINES:
    x, y = cx + math.cos(a) * cr * .78, cy + math.sin(a) * cr * .78; AI.mine(B[3], x, y, zg(x, y), a, rnd)
vx, vy, vr = P.VILLE
RI.ruban(BR, RI.dense([(vx, vy), (px + 2, py + 3)]), 1.2, .06, H('#ffffff'), zg)
RI.ruban(BR, RI.dense([(vx, vy), (cx - 4, cy + 6)]), 1.0, .06, H('#ffffff'), zg)
RI.ruban(BR, RI.dense([(vx, vy), P.at_coast(P.PORT_A, .9)]), 1.2, .06, H('#ffffff'), zg)
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .12; x, y = P.at_coast(a, .93); A.jetee(B[2], x, y, a, 3.0)
for k in range(3):
    a = P.PORT_A + (k - 1) * .08; x, y = P.at_coast(a, 1.04); barque(B[2], x, y, .1, a + math.pi / 2, 1.3)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0); C.mark('DRAPEAU_palais', px, py, top + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'hopital': FV.hopital(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'maison': FV.maison(lv, x, y, z, b['ang'], b['w'], b['d'], rnd, b['etages'])
    else: FV.ferme(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): FV.arbre_blanc(BV, x, y, zg(x, y), s * 1.2, rnd)
RI.finir('flevance', list(B.values()) + [BV, BR], 'FLEVANCE', nb, cnt, T0)
