"""Jaya — scène Blender détaillée (île 39), plan jy_plan.py, kit rk_jaya.py ; cabanes de rk_aimant, forêts de rk_lib et rk_ruines.
Canon [C] / [I] : voir jy_plan.py et art/data/fiches/jaya.json.
Exclus : personnages, animaux et insectes identifiables, emblèmes, inscriptions, navires identifiables.
Usage : python3 build_jaya.py → art/blender/islands/jaya.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_jaya as JY, rk_aimant as AI, rk_ruines as RU, rk_anglais as A
from rk_port import barque
import jy_plan as P

T0 = time.time(); rnd = random.Random(3939)
M, LV, B = RI.scene('JY'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('JY_vegetation', DECOR, M['peint']); BR = L.Batch('JY_chemins', DECOR, M['peint'], False)
zg = P.height
GREENS = [H('#2f7a34'), H('#3a8a3a'), H('#24662c')]


def couleur(x, y, h, z_, q):
    if z_ in ('ville', 'port'): return C.mix(H('#e4d4ac'), H('#d4c098'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'cricket': return H('#b8a878')
    if z_ == 'rivage': return C.mix(H('#e8d8a8'), H('#a89c78'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'jungle': return C.mix(H('#2e5a2a'), H('#3a6a30'), .5 + .5 * math.sin(x * .8 + y * .6))
    return C.mix(H('#6a9a48'), H('#7aa452'), .5 + .5 * math.sin(x * .5 + y * .45))


RI.sol('JY_sol', P, couleur, 33.0)
cx, cy = P.at_coast(P.CRICKET_A, .86)
top = JY.maison_cricket(B[4], cx, cy, zg(cx, cy), P.CRICKET_A, rnd)
mx, my, mr = P.MOCK
RI.ruban(BR, RI.dense([P.at_coast(P.PORT_A, .9), (mx, my), (mx + 4, my + 6), (0, 8), (8, 9), (16, 4), (cx - 2, cy)]), 1.0, .06, H('#d8c8a0'), zg, lambda x, y: P.zone(x, y) not in ('mer',))
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .12; x, y = P.at_coast(a, .93); A.jetee(B[1], x, y, a, 3.0)
for k in range(5):
    a = P.PORT_A + (k - 2) * .07; x, y = P.at_coast(a, 1.04); barque(B[1], x, y, .1, a + math.pi / 2, 1.3)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0); C.mark('DRAPEAU_mock', mx, my, zg(mx, my) + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'mock': JY.maison(lv, x, y, z, b['ang'], b['w'], b['d'], rnd, b['etages'])
    elif t == 'taverne': JY.taverne(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: AI.cabane(lv, x, y, z, b['ang'], b['w'] / 2, rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'palmier': L.palm(BV, C.g2b(x, y, z - .1), s * .5, H('#4a9a3a'), rnd)
    elif kind == 'geant': RU.arbre_geant(BV, x, y, z, s * 1.5, rnd)
    else: L.jungle_tree(BV, C.g2b(x, y, z), s * .42, GREENS, rnd=rnd)
RI.finir('jaya', list(B.values()) + [BV, BR], 'JAYA', nb, cnt, T0)
