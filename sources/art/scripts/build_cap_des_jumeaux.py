"""Cap des Jumeaux — scène Blender détaillée (île 45), plan cj_plan.py, kit rk_jumeaux.py ; palmiers et rochers de rk_lib.
Canon [C] / [C?] / [I] : voir cj_plan.py et art/data/fiches/cap_des_jumeaux.json.
Exclus : personnages, animaux (pas de baleine), emblèmes, inscriptions, navires identifiables.
Usage : python3 build_cap_des_jumeaux.py → art/blender/islands/cap_des_jumeaux.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_jumeaux as J
from rk_port import barque, navire
from rk_restaurant import ponton
import cj_plan as P

T0 = time.time(); rnd = random.Random(4545)
M, LV, B = RI.scene('CJ'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('CJ_vegetation', DECOR, M['peint']); BE = L.Batch('CJ_eau', DECOR, M['peint'], False); BR = L.Batch('CJ_rochers', DECOR, M['peint'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ in ('redline', 'falaise'):                                         # [C] Red Line ; strates [I]
        band = .5 + .5 * math.sin(h * 2.2 + .4 * math.sin(x * .5))
        c = C.mix(H('#a83a28'), H('#c8603e'), band)
        return C.mix(c, H('#7a2a1e'), .35) if z_ == 'falaise' and band < .25 else c
    if z_ == 'cascade':
        return C.mix(H('#8ad0ea'), H('#f4fcff'), .5 + .5 * math.sin(y * 2.1 + x * .6))
    if z_ == 'canal': return C.mix(H('#3a9ab8'), H('#5ab4d0'), .5 + .5 * math.sin(y * .8))
    if z_ == 'roche': return C.mix(H('#b4503a'), H('#d8b890'), .5 + .5 * math.sin(x * 1.7 + y * 1.3))
    if z_ == 'jardin': return C.mix(H('#7cc05a'), H('#9ad070'), .5 + .5 * math.sin(x * 2 + y))
    base = C.mix(H('#94b85a'), H('#b8c070'), .5 + .5 * math.sin(x * .6 + y * .5))
    return C.mix(base, H('#c07a50'), .45 * RI.ss(2.4, 4.2, h))              # croupes rocheuses rougeâtres


RI.sol('CJ_sol', P, couleur, 34.5)

# [C] phare de Crocus, [C?] maisonnette et jardin
px, py = P.PHARE; top = J.phare(B[4], px, py, zg(px, py))
J.maisonnette(B[4], px - 2.6, py - .6, zg(px - 2.6, py - .6), math.atan2(P.JARDIN[1] - py, P.JARDIN[0] - px), rnd)
jx, jy = P.JARDIN; J.jardin(B[4], jx, jy, zg(jx, jy), -.6, rnd)
RI.ruban(BV, RI.dense([(px - 1.5, py - 2.0), (jx + .8, jy + 1.2), (jx - 1.5, jy - 1.0), (jx - 4.0, jy - 5.0)]), .7, .04, H('#d8c8a0'), zg, lambda x, y: P.zone(x, y) not in ('canal', 'mer'))

# [C] descente de Reverse Mountain : bourrelets d'écume sur l'eau en pente
lignes = []
for k in range(18):
    y = -33 + k * .9
    if y > P._mur(P.canal_x(y), y) - 1.5: break
    cx, hw = P.canal_x(y), P.canal_hw(y) * .85
    if P.K.pol(cx, y)[2] < .99: lignes.append((cx - hw, cx + hw, y))
J.bourrelets(BE, lignes, zg)
for k in range(5):                                                                     # remous au pied de la falaise
    y = P.MUR_Y + 1 + k * .7; cx = P.canal_x(y)
    vs = C.bm_ico(BE.bm, C.g2b(cx + rnd.uniform(-1.5, 1.5), y, -.1), rnd.uniform(.4, .7), 1, (1.4, 1, .35)); BE.paint(vs, H('#f4fbff'), .03)

# [I] mouillage du cap ouest : jetée, navires génériques, barques
ponton(B[2], *P.JETEE, z=.55)
navire(B[3], P.canal_x(14) + .5, 15.5, 1.75, 5.5, rnd)
navire(B[3], P.canal_x(22) - .5, 23.5, 1.4, 4.6, rnd, coque_col=H('#6a4a30'))
for k in range(4):
    y = 10 + k * 3.5; barque(B[2], P.canal_x(y) + (-1) ** k * 1.6, y, .1, 1.57 + rnd.uniform(-.4, .4), 1.1)
C.mark('PONTON', *P.JETEE[1], 0); C.mark('DRAPEAU_phare', px, py, top + .3)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    (J.entrepot if t == 'entrepot' else J.maison)(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
RI.ruban(BV, RI.dense([(-14, -4), (-8, 2), P.MOUILLAGE, P.JETEE[0]]), .6, .04, H('#d4c49c'), zg, lambda x, y: P.zone(x, y) == 'cap_ouest')
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'palmier': L.palm(BV, C.g2b(x, y, z - .1), s * .5, H('#4a9a3a'), rnd)
    elif kind == 'rocher': J.rocher_rouge(BR, x, y, z - .15, s, rnd)
    else:
        vs = C.bm_ico(BV.bm, C.g2b(x, y, z + s * .3), s, 1, (1, 1, .7), .15, rnd.random() * 9); BV.paint(vs, H('#5a8a3a'), .08)
RI.finir('cap_des_jumeaux', list(B.values()) + [BV, BE, BR], 'CAP_DES_JUMEAUX', nb, cnt, T0)
