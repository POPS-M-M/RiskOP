"""Long Ring Long Land — scène Blender détaillée (île 51), plan ll_plan.py, kit rk_longring.py ; tentes de rk_ruines, buissons de rk_desert.
Canon [C] / [C?] / [I] : voir ll_plan.py et art/data/fiches/long_ring_long_land.json.
Exclus : personnages, animaux (aucune bête allongée), emblèmes, pavillons, inscriptions.
Usage : python3 build_long_ring_long_land.py → art/blender/islands/long_ring_long_land.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_longring as LR, rk_ruines as RU, rk_desert as DS
from rk_port import barque
import ll_plan as P

T0 = time.time(); rnd = random.Random(5151)
M, LV, B = RI.scene('LL'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('LL_vegetation', DECOR, M['peint'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'gue': return C.mix(H('#e8d8a8'), H('#d8c8a0'), .5 + .5 * math.sin(x * 2 + y))   # [C] chemin qui n'émerge qu'une fois par an
    if z_ == 'plage': return C.mix(H('#ecdcac'), H('#e0d0a0'), .5 + .5 * math.sin(x * 1.7))
    if z_ in ('lagon', 'eau'): return C.mix(H('#6ab4b0'), H('#8ac4bc'), .5)
    return C.mix(H('#9ac460'), H('#b4cc70'), .5 + .5 * math.sin(x * .6 + y * .5))              # [C] grandes plaines


RI.sol('LL_sol', P, couleur, 29.5)
px, py = P.POTEAU; top = LR.maison_poteau(B[4], px, py, zg(px, py), rnd)
cx, cy = P.CAMP; LR.piste(B[3], cx, cy, zg)
RU.feu_de_camp(B[3], cx, cy, zg(cx, cy))
for k in range(6):                                                          # barques au bord du lagon [I]
    a = -math.pi / 2 + (k * 1.7 + .3) * 2 * math.pi / P.N; r = P.RAYON - P.DEMI_L - .8
    barque(B[2], P.CENTRE[0] + math.cos(a) * r, P.CENTRE[1] + math.sin(a) * r, .1, a, 1.1)
C.mark('PONTON', *P.centre_ile(0, -4.6), 0); C.mark('DRAPEAU_poteau', px, py, top)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'tente': RU.tente(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'yourte': LR.yourte(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: LR.abri(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'peuplier': LR.peuplier(BV, x, y, z, s, rnd)
    elif kind == 'herbe': LR.herbe(BV, x, y, z, s, rnd)
    else: DS.buisson(BV, x, y, z, s, rnd)
RI.finir('long_ring_long_land', list(B.values()) + [BV], 'LONG_RING_LONG_LAND', nb, cnt, T0)
