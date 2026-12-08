"""Whisky Peak — scène Blender détaillée (île 49), plan wp_plan.py, kit rk_cactus.py ; maisons de terre et buissons de rk_desert.
Canon [C] / [C?] / [I] : voir wp_plan.py et art/data/fiches/whisky_peak.json.
Exclus : personnages, emblèmes, inscriptions, symboles religieux (stèles sans croix), navires identifiables.
Usage : python3 build_whisky_peak.py → art/blender/islands/whisky_peak.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_cactus as CA, rk_desert as DS
from rk_port import barque, navire
import wp_plan as P

T0 = time.time(); rnd = random.Random(4949)
M, LV, B = RI.scene('WP'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('WP_vegetation', DECOR, M['peint']); BT = L.Batch('WP_tombes', DECOR, M['peint']); BR = L.Batch('WP_rochers', DECOR, M['peint'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'riviere': return C.mix(H('#4a9ab0'), H('#6ab0c0'), .5)
    if z_ == 'ville': return C.mix(H('#dcc08a'), H('#e8d0a0'), .5 + .5 * math.sin(x * 1.1 + y * .9))
    if z_ == 'falaise': return C.mix(H('#b4824e'), H('#c8a070'), .5 + .5 * math.sin(x * 1.5 + y))
    base = C.mix(H('#d4b07a'), H('#c4a06a'), .5 + .5 * math.sin(x * .5 + y * .6))
    return C.mix(base, H('#a8a070'), .3 * (z_ == 'pied'))


RI.sol('WP_sol', P, couleur, 34.5)
for cx, cy, cr, ch in P.CACTUS: CA.montagne(B[4] if ch > 16 else B[3], BT, cx, cy, zg(cx, cy), cr, ch, rnd)
tx, ty = P.TAVERNE; CA.taverne(B[4], tx, ty, zg(tx, ty), math.pi / 2 * 0, rnd)
for k in range(3):                                                         # quais le long de la rivière [I]
    y = 12 + k * 4.5; x = P.RIV[2][0] + (y - 16) * -.06; hw = P.riv_hw(y)
    CA.quai(B[2], (x - hw - 1.2, y), (x - hw + .4, y), .5)
    barque(B[2], x - hw + 1.0, y + .8, .1, 1.57, 1.1)
navire(B[3], P.RIV[1][0], 27.5, 1.6, 4.8, rnd)
for k in range(5):                                                         # guirlandes de lanternes entre maisons [C?]
    a = k * 1.25; x0, y0 = P.VILLE[0] + math.cos(a) * 3, P.VILLE[1] + math.sin(a) * 3; x1, y1 = P.VILLE[0] + math.cos(a + .9) * 6, P.VILLE[1] + math.sin(a + .9) * 6
    CA.lanternes(B[1], [C.g2b(x0, y0, zg(x0, y0) + 1.6), C.g2b(x1, y1, zg(x1, y1) + 1.6)], rnd, 6)
C.mark('PONTON', P.RIV[2][0] - 2, P.RIV[2][1], 0); C.mark('DRAPEAU_taverne', tx, ty, zg(tx, ty) + 4.5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    DS.maison_terre(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'cactus': CA.cactus(BV, x, y, z, s, rnd)
    elif kind == 'buisson': DS.buisson(BV, x, y, z, s, rnd)
    else: L.rock(BR, C.g2b(x, y, z), s * .6, H('#b4824e'), None, rnd)
RI.finir('whisky_peak', list(B.values()) + [BV, BT, BR], 'WHISKY_PEAK', nb, cnt, T0)
