"""Shells Town — scène Blender détaillée (île 52), plan st_plan.py, kit rk_base153.py ; maisons de ville de rk_port, arbres ronds de rk_marine.
Canon [C] / [C?] / [I] : voir st_plan.py et art/data/fiches/shells_town.json.
Exclus : personnages, statue, emblèmes de la Marine, inscriptions, navires identifiables.
Usage : python3 build_shells_town.py → art/blender/islands/shells_town.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_base153 as BA, rk_marine as MA
import rk_port as K
from rk_port import barque, navire
import st_plan as P

T0 = time.time(); rnd = random.Random(5252)
M, LV, B = RI.scene('ST'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('ST_vegetation', DECOR, M['peint'])
zg = P.height
TOITS = [H('#3d64b8'), H('#b5533c'), H('#3c5f9e'), H('#c8603e')]          # aperçu 2.5D : toits bleus et rouges
MURS = [H('#f2ece0'), H('#efe4cf'), H('#e8dcc8'), H('#f6f1e6')]


def couleur(x, y, h, z_, q):
    if z_ == 'anse': return C.mix(H('#4a9ab0'), H('#6ab0c0'), .5)
    if z_ == 'cour': return C.mix(H('#e0d0a8'), H('#d4c49c'), .5 + .5 * math.sin(x * 3))
    if z_ == 'base': return C.mix(H('#c8c4b8'), H('#d8d4c8'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'place': return C.mix(H('#c8bca4'), H('#d8ccb4'), .5 + .5 * math.sin(x * 4) * math.sin(y * 4))
    if z_ == 'plage': return C.mix(H('#ecdcac'), H('#e0d0a0'), .5 + .5 * math.sin(x * 1.7))
    if z_ == 'ville': return C.mix(H('#8ab858'), H('#a8c06c'), .5 + .5 * math.sin(x * .7 + y * .6))
    return C.mix(H('#7ab04c'), H('#94bc5c'), .5 + .5 * math.sin(x * .5 + y * .6))


RI.sol('ST_sol', P, couleur, 29.5)
cx, cy, hw, hh = P.BASE; zb = zg(cx, cy)
BA.enceinte(B[4], cx, cy, hw, hh, zb, -1.5)
BA.batiment(B[4], cx - 2.5, cy - 1.6, zb, math.pi / 2, 6.5, 2.4, 3)
top = BA.tour(B[4], P.TOUR[0], P.TOUR[1], zb)
BA.caserne(B[3], cx + 4.6, cy + 1.8, zb, math.pi, 3.2, 1.4)
BA.poteau(B[3], P.POTEAU[0], P.POTEAU[1], zb)
for k in range(4): BA.canon(B[3], cx - hw + 1.2 + k * 1.1, cy + hh - .9, zb, math.pi / 2)
for a, b in P.JETEES: MA.jetee(B[2], a[0], a[1], math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2, math.hypot(b[0] - a[0], b[1] - a[1]), rnd)
navire(B[3], 20.5, 19.5, .6, 5.0, rnd)
for k in range(4): barque(B[2], 15.5 + k * 1.4, 17.5 - k * .6, .1, .6 + k * .3, 1.1)
RI.ruban(B[1], RI.dense([P.PLACE, (0, -4), (cx - 1.5, cy + hh + .6)]), 1.1, .04, H('#c8bca4'), zg, lambda x, y: not P.dans_base(x, y))
RI.ruban(B[1], RI.dense([P.PLACE, (7, 10), P.JETEES[0][0]]), 1.0, .04, H('#c8bca4'), zg, lambda x, y: P.zone(x, y) != 'anse')
C.mark('PONTON', *P.JETEES[0][1], 0); C.mark('DRAPEAU_tour', P.TOUR[0], P.TOUR[1], top + .4)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'entrepot': K.entrepot(lv, x, y, z, b['ang'], b['w'], b['d'], 1.3, H('#c8a070'), H('#6a4a3a'), rnd)
    elif t == 'restaurant':
        K.maison(lv, x, y, z, b['ang'], b['w'], b['d'], 2, 'pignon', H('#f6f1e6'), H('#b5533c'), rnd, volet=H('#3d64b8'), balcon=True)
        for k in range(3): MA.arbre_rond(lv, x - 1 + k, y + 1.4, z, .35, rnd)
    else: K.maison(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd.choice(('pignon', 'pignon', 'croupe')), rnd.choice(MURS), rnd.choice(TOITS), rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): MA.arbre_rond(BV, x, y, zg(x, y), s, rnd)
RI.finir('shells_town', list(B.values()) + [BV], 'SHELLS_TOWN', nb, cnt, T0)
