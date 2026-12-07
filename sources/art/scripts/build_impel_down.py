"""Impel Down — scène Blender détaillée (île 24), kit rk_prison.py (+ Portes de la Justice de rk_justice), plan id_plan.py.
Canon [C] / [C?] / [I] : voir id_plan.py et art/data/fiches/impel_down.json.
Exclus : personnages, Rois des mers, emblème du Gouvernement mondial, navires identifiables, copie de tout décor officiel.
Usage : python3 build_impel_down.py → art/blender/islands/impel_down.blend   (puis export_island.py impel_down)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_prison as Q, rk_justice as J
import id_plan as P

T0 = time.time(); rnd = random.Random(2424)
M, LV, B = RI.scene('ID'); H = C.hexc; DECOR = LV[1]
BT = L.Batch('ID_tour', DECOR, M['peint']); BM = L.Batch('ID_enceinte', DECOR, M['peint'])
BP = L.Batch('ID_porte', DECOR, M['peint'], False)
BV = L.Batch('ID_vegetation', DECOR, M['peint']); BR = L.Batch('ID_chemins', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ in ('canal',): return H('#3a5a6a')
    if z_ in ('quai', 'parvis'): return C.mix(H('#9a968c'), H('#8a867c'), .5 + .5 * math.sin(x * 1.7 + y * 1.3))
    if z_ == 'tour': return H('#6a6e76')
    if z_ == 'roche' or q > .87: return C.mix(H('#5a5e62'), H('#74767a'), .5 + .5 * math.sin(x * 2.1 + y * 1.6))
    return C.mix(H('#7a7a72'), H('#86847a'), .5 + .5 * math.sin(x * .8 + y * .6))


RI.sol('ID_sol', P, couleur, 33.0)

# tour et porte des navires [C?]
tx, ty = P.TOUR; z0 = P.SOCLE_Z
top = Q.tour_prison(BT, tx, ty, z0, P.TOUR_R0, P.TOUR_R1, P.TOUR_H, rnd)
Q.porte_navires(BP, tx, ty, -.6, P.TOUR_R0, 0.0, 3.6, 4.2)
C.mark('DRAPEAU_tour', tx, ty, top + .3)

# chemins [I] : chemin de ronde intérieur, allées vers la tour
RI.ruban(BR, [(tx + math.cos(a) * 14.0, ty + math.sin(a) * 14.0) for a in [k / 120 * 2 * math.pi for k in range(121)]], 1.2, .06, H('#a8a498'), zg,
         ok=lambda x, y: P.zone(x, y) == 'garnison')
for a in (math.pi / 2, math.pi, -math.pi / 2):
    RI.ruban(BR, [(tx + math.cos(a) * r, ty + math.sin(a) * r) for r in [P.TOUR_R0 + .2 + k * .5 for k in range(14)]], 1.4, .07, H('#a8a498'), zg,
             ok=lambda x, y: P.zone(x, y) in ('garnison', 'parvis'))

# mur d'enceinte [I] et tours de guet [I]
pts = [P.at_coast(a, .87) for a in [k / 160 * 2 * math.pi for k in range(161)]]
Q.mur(BM, pts, zg, ok=lambda x, y: P.zone(x, y) not in ('canal', 'quai') and math.hypot(x - P.BADGE25[0], y - P.BADGE25[1]) > 2.8 and abs(y - P.CANAL_Y) > P.CANAL_W + 3)
for x, y in P.tours_guet(): Q.tour_guet(BM, x, y, zg(x, y), rnd)
for x, y in P.CHEMINEES: Q.cheminee(BM, x, y, zg(x, y), rnd)

# quais du canal et navires [C : navires de guerre en défense ; modèle I]
from rk_port import box, Frame, bitte
for s in (-1, 1):
    y = P.CANAL_Y + s * (P.CANAL_W + .3)
    for x in [P.TOUR[0] + P.TOUR_R0 + 1 + k * 2.2 for k in range(9)]:
        if P.zone(x, y - s * .2) != 'quai' and P.zone(x, y + s * .6) != 'quai': continue
        bitte(B[1], x, y, zg(x, y + s * .5))
x0 = P.TOUR[0] + P.TOUR_R0 + 6.0
Q.cuirasse(B[1], x0, P.CANAL_Y, 0.0, 5.0, rnd)
for a in (math.radians(25), math.radians(-30)):
    x, y = P.at_coast(a, 1.16); Q.cuirasse(B[1], x, y, a + math.pi / 2, 5.5, rnd)
C.mark('PONTON', *P.at_coast(0.0, 1.1), 0)

# Portes de la Justice (niveau 4) [C : au bord de la Calm Belt ; position I]
gx, gy = P.at_coast(P.PORTES, 1.22); J.portes_justice(B[4], gx, gy, -.5, P.PORTES, rnd, 11.0, 8.0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']
    if t == 'caserne': Q.garde(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'bloc': Q.bloc(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    else: Q.entrepot(B[b['niveau']], x, y, z, b['ang'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): Q.buisson(BV, x, y, zg(x, y), s, rnd)
RI.finir('impel_down', list(B.values()) + [BT, BP, BM, BV, BR], 'IMPEL DOWN', nb, cnt, T0)
