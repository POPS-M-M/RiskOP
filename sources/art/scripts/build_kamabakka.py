"""Royaume de Kamabakka — scène Blender détaillée (île 19), kit rk_kamabakka.py, plan km_plan.py.
Canon [C] / [C?] / [I] : voir km_plan.py et art/data/fiches/kamabakka.json.
Exclus : personnages, animaux identifiables, emblème de l'Armée révolutionnaire, copie de tout décor officiel.
Usage : python3 build_kamabakka.py → art/blender/islands/kamabakka.blend   (puis export_island.py kamabakka)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_kamabakka as Q
from rk_port import barque
import km_plan as P

T0 = time.time(); rnd = random.Random(1919)
M, LV, B = RI.scene('KM'); H = C.hexc; DECOR = LV[1]
BL = L.Batch('KM_or', DECOR, M['brillant']); BE = L.Batch('KM_eau', DECOR, M['eau'], False)
BV = L.Batch('KM_vegetation', DECOR, M['peint']); BR = L.Batch('KM_allees', DECOR, M['peint'], False); BF = L.Batch('KM_fleurs', DECOR, M['peint'])
zg = P.height
FL = [H('#f878b8'), H('#ffd860'), H('#fff4f8')]


def couleur(x, y, h, z_, q):
    if z_ == 'fleurs': return C.mix(FL[P.fleurs(x, y)], H('#88b860'), .35)
    if z_ in ('foret',): return C.mix(H('#c890a8'), H('#b07890'), .5 + .5 * math.sin(x * .7 + y * .5))
    if z_ in ('village', 'palais', 'theatre'): return C.mix(H('#f0c4d6'), H('#e8b4ca'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ == 'base': return H('#b0a8a8')
    if z_ in ('lagon', 'rive') and h < .3: return H('#d890b0')
    if z_ in ('plage', 'port') or q > .88: return C.mix(H('#fbe4dc'), H('#f4d4cc'), .5 + .5 * math.sin(x * 3 + y))
    return H('#d8b0c0')


RI.sol('KM_sol', P, couleur, 31.0)
lx, ly, lr = P.LAGON; RI.disque(BE, lx, ly, lr + .5, .02, H('#f08cc0'), 40)

# allées [I]
pts = [P.at_coast(P.PORT_A, .9), (1.0, 12.0), (0.0, 2.0), (-2.0, -7.5), (P.PALAIS[0], P.PALAIS[1] + 4.0)]
lig = []
for (ax, ay), (bx, by) in zip(pts, pts[1:]):
    n = int(math.hypot(bx - ax, by - ay) / .5); lig += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
RI.ruban(BR, lig, 1.4, .08, H('#fff0dc'), zg)
vx, vy, vr = P.VILLAGE
RI.ruban(BR, [(vx + math.cos(a) * 8.0, vy + math.sin(a) * 8.0) for a in [k / 100 * 2 * math.pi for k in range(101)]], 1.1, .07, H('#fff0dc'), zg)

# monuments
px, py, pr = P.PALAIS; top = Q.palais((B[1], BL), px, py, zg(px, py), rnd); C.mark('DRAPEAU_palais', px, py, zg(px, py) + top)
tx, ty, tr = P.THEATRE; Q.theatre(B[2], tx, ty, zg(tx, ty), tr, rnd)
bx, by = P.BASE; Q.base_revolutionnaire(B[4], bx, by, zg(bx, by), rnd)

# cottages, villas, port
nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y)
    if b['type'] == 'villa': Q.villa(B[b['niveau']], x, y, z, b['ang'], rnd)
    else: Q.cottage(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'] if b['type'] != 'caserne' else 1, rnd)
    nb += 1; cnt[b['type']] = cnt.get(b['type'], 0) + 1
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .1; x, y = P.at_coast(a, .95); Q.jetee(B[1], x, y, a, 3.2 - abs(kk) * .5)
for kk in (-1, 1):
    a = P.PORT_A + kk * .05; x, y = P.at_coast(a, 1.04); barque(B[1], x, y, -.05, a + 1.2, 1.3, H('#e070a8'))
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0)

# végétation rose [C], fleurs [I]
for x, y, s, kind, lv in P.arbres(): (Q.palmier_rose if kind == 'palmier' else Q.arbre_boule)(BV, x, y, zg(x, y), s, rnd)
for k in range(2600):
    x, y = rnd.uniform(-29, 29), rnd.uniform(-29, 29)
    if P.zone(x, y) == 'fleurs' and rnd.random() < .5: Q.fleur(BF, x, y, zg(x, y), FL[P.fleurs(x, y)])

RI.finir('kamabakka', list(B.values()) + [BL, BE, BV, BR, BF], 'KAMABAKKA', nb, cnt, T0)
