"""Tequila Wolf — scène Blender détaillée (île 46), plan tw_plan.py, kit rk_grandpont.py ; maisons, tours de guet et longues
maisons enneigées de rk_nordique, sapins enneigés de rk_wano.
Canon [C] / [C?] / [I] : voir tw_plan.py et art/data/fiches/tequila_wolf.json.
Exclus : personnages (aucun ouvrier ni garde), emblèmes, inscriptions, navires identifiables.
Usage : python3 build_tequila_wolf.py → art/blender/islands/tequila_wolf.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_grandpont as GP, rk_nordique as NO, rk_wano as WA
from rk_port import barque, grue
import tw_plan as P

T0 = time.time(); rnd = random.Random(4646)
M, LV, B = RI.scene('TW'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('TW_vegetation', DECOR, M['peint']); BR = L.Batch('TW_rochers', DECOR, M['peint'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'carriere': return C.mix(H('#7e7a72'), H('#a8a49a'), .5 + .5 * math.sin(x * 1.4 + y))
    if z_ == 'rive': return C.mix(H('#8a8a86'), H('#c8ccd0'), .5 + .5 * math.sin(x * 1.1 + y * .9))
    if z_ in ('neige', 'pont'):
        if h < 0: return C.mix(H('#6a7a84'), H('#8a9aa4'), .5)
        return C.mix(H('#f2f5f8'), H('#dfe6ee'), .5 + .5 * math.sin(x * .7 + y * .6))
    return C.mix(H('#7a8a90'), H('#9aa6ac'), .5 + .5 * math.sin(x * .5 + y * .6))           # haut-fond gris-bleu


RI.sol('TW_sol', P, couleur, 31.5)

# [C] le pont immense en construction ; [I] tracé, arches, bout inachevé
piles = GP.pont(B[4], P.X0, P.X1, P.BY, P.DEMI, P.DECK, zg)
GP.bout_inacheve(B[4], P.X1, P.BY, P.DEMI, P.DECK, P.PILES, zg, rnd)
rx, ry = P.RAMPE; GP.tour_escalier(B[4], rx, ry - .8, zg(rx, ry), P.DECK)
C.mark('DRAPEAU_pont', P.X1 - 4, P.BY, P.DECK + 1.5); C.mark('PONTON', P.ILOTS[1][0], P.ILOTS[1][1], 0)

# [I] carrière : blocs, grue de levage
cx, cy = P.CARRIERE
for k in range(4):
    a = k * 1.6 + .4; GP.blocs(B[1], cx + math.cos(a) * 2.2, cy + math.sin(a) * 2.2, zg(cx + math.cos(a) * 2.2, cy + math.sin(a) * 2.2), 6, rnd)
grue(B[1], cx + 4.6, cy - 1.0, zg(cx + 4.6, cy - 1.0), math.pi, 4.0, 3.0, H('#8a5a36'))
for k in range(3): GP.blocs(B[2], P.RAMPE[0] - 3 + k * 2.6, P.RAMPE[1] + 2.6, zg(P.RAMPE[0] - 3 + k * 2.6, P.RAMPE[1] + 2.6), 5, rnd)
for k in range(5):                                                         # barques de ravitaillement [I]
    a = rnd.uniform(0, 6.28); ix, iy, ir = P.ILOTS[k % len(P.ILOTS)]
    barque(B[2], ix + math.cos(a) * (ir + 1), iy + math.sin(a) * (ir + 1), .1, a + 1.57, 1.2, H('#5a4a3e'))

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; t = b['type']; lv = B[b['niveau']]
    z = P.DECK + .45 if b['zone'] == 'pont' else zg(x, y)
    if t == 'baraque': GP.baraque(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'guet': NO.guet(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: NO.maison(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'sapin': WA.pin_neige(BV, x, y, z, s * 1.2)
    else:
        vs = C.bm_ico(BR.bm, C.g2b(x, y, z), s, 1, (1.2, 1, .7), .2, rnd.random() * 9); BR.paint(vs, H('#8a8a86'), .06)
        for v in vs:
            if v.co.z > z + s * .3: pass
RI.finir('tequila_wolf', list(B.values()) + [BV, BR], 'TEQUILA_WOLF', nb, cnt, T0)
