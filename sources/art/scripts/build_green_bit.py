"""Green Bit — scène Blender détaillée (île 50), plan gb_plan.py, kit rk_greenbit.py ; grandes fleurs de rk_boin.
Canon [C] / [C?] / [I] : voir gb_plan.py et art/data/fiches/green_bit.json.
Exclus : personnages (aucun nain), animaux, emblèmes, inscriptions, navire identifiable.
Usage : python3 build_green_bit.py → art/blender/islands/green_bit.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_greenbit as GB, rk_boin as BO
import gb_plan as P

T0 = time.time(); rnd = random.Random(5050)
M, LV, B = RI.scene('GB'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('GB_vegetation', DECOR, M['peint']); BG = L.Batch('GB_geants', DECOR, M['peint'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'crique': return C.mix(H('#3a7a6a'), H('#4a8a7a'), .5)
    if z_ == 'rive': return C.mix(H('#6a7a4a'), H('#8a8a5a'), .5 + .5 * math.sin(x * 1.3 + y))
    return C.mix(H('#2e6a2a'), H('#4a8a3a'), .5 + .5 * math.sin(x * .8 + y * .7) * math.cos(x * .3))


RI.sol('GB_sol', P, couleur, 29.5)
GB.pont_fer(B[4], P.PONT_A, P.PONT_B, P.PONT_Z, zg)
ex, ey, ec = P.EPAVE; GB.epave(B[3], ex, ey, zg(ex, ey), ec)
C.mark('PONTON', *P.PONT_A, 0); C.mark('DRAPEAU_pont', P.PONT_A[0], P.PONT_A[1], P.PONT_Z + 2)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'entree': GB.entree(lv, x, y, z, b['ang'], rnd)
    else: GB.appentis(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'geant': GB.geant(BG, x, y, z, s, rnd)
    elif kind == 'feuille': GB.feuille(BV, x, y, z, s, rnd)
    elif kind == 'fougere': GB.fougere(BV, x, y, z, s, rnd)
    else: BO.fleur(BV, x, y, z, s, rnd)
RI.finir('green_bit', list(B.values()) + [BV, BG], 'GREEN_BIT', nb, cnt, T0)
