"""Baratie — scène Blender détaillée (île 44), plan ba_plan.py, kit rk_restaurant.py ; palmiers de rk_lib.
Refonte du 08/12/2026 (demande de l'utilisateur : « pas fidèle à One Piece ») : le restaurant-navire en forme de poisson
(rk_restaurant.baratie_poisson), présent dès le niveau 1 et au centre du territoire ; tête de poisson en proue [C].
Canon [C] / [C?] / [I] : voir ba_plan.py, rk_restaurant.py et art/data/fiches/baratie.json.
Exclus : personnages, animaux, emblèmes, inscriptions (pas d'enseigne), autres navires identifiables.
Usage : python3 build_baratie.py → art/blender/islands/baratie.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_restaurant as RS
from rk_port import barque
import ba_plan as P

T0 = time.time(); rnd = random.Random(4444)
M, LV, B = RI.scene('BA'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('BA_vegetation', DECOR, M['peint']); BP = L.Batch('BA_pontons', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'ilot': return C.mix(H('#e8d8a8'), H('#a8c878'), .5 + .5 * math.sin(x * .9 + y * .8))
    if z_ == 'plage': return C.mix(H('#f0e2b8'), H('#e4d4a4'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#e2d6a8'), H('#c8bc90'), .5 + .5 * math.sin(x * .5 + y * .6))           # fond sableux du lagon


RI.sol('BA_sol', P, couleur, 31.0)
bx, by, bc = P.BARATIE
top = RS.baratie_poisson(B, bx, by, bc, rnd, niveau_fin=4)                     # niveau 1 : le restaurant ; niveau 4 : ailerons déployés [C?]
for k, (du, dv) in enumerate(((-6.8, -5.0), (6.6, -7.5))):                    # deux annexes amarrées le long des flancs [C] (niveau 2)
    ax = bx + du * -math.sin(bc) + dv * math.cos(bc); ay = by + du * math.cos(bc) + dv * math.sin(bc)
    RS.annexe(B[2], ax, ay, bc + .05 * (k * 2 - 1), rnd, RS.TOIT2[k])
for k in (0, 2, 3, 4, 5):                                                     # pontons des îlots vers le lagon [I]
    cx, cy, cr = P.ILOTS[k]; a = math.atan2(by - cy, bx - cx)
    RS.ponton(BP, (cx + math.cos(a) * cr * .8, cy + math.sin(a) * cr * .8), (cx + math.cos(a) * (cr + 3), cy + math.sin(a) * (cr + 3)))
for k in range(6):
    cx, cy, cr = P.ILOTS[k % len(P.ILOTS)]; a = rnd.uniform(0, 6.28)
    barque(B[2], cx + math.cos(a) * (cr + 1.2), cy + math.sin(a) * (cr + 1.2), .1, a + math.pi / 2, 1.2)
C.mark('PONTON', bx + 6.6, by + 4, 0); C.mark('DRAPEAU_baratie', bx, by, top + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    (RS.reserve if t == 'reserve' else RS.cabane)(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): L.palm(BV, C.g2b(x, y, zg(x, y) - .1), s * .5, H('#4a9a3a'), rnd)
RI.finir('baratie', list(B.values()) + [BV, BP], 'BARATIE', nb, cnt, T0)
