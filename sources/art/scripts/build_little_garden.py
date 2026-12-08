"""Little Garden — scène Blender détaillée (île 40), plan lgd_plan.py, kit rk_jardin.py ; lave de rk_hazard, arbres de rk_lib et rk_ruines.
Canon [C] / [I] : voir lgd_plan.py et art/data/fiches/little_garden.json.
Exclus : personnages, dinosaures et animaux vivants, armes des géants, emblèmes, inscriptions, navires identifiables.
Usage : python3 build_little_garden.py → art/blender/islands/little_garden.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_jardin as JA, rk_hazard as HZ, rk_ruines as RU, rk_anglais as A
from rk_port import barque
import lgd_plan as P

T0 = time.time(); rnd = random.Random(4040)
M, LV, B = RI.scene('LGD'); H = C.hexc; DECOR = LV[1]
BS = L.Batch('LGD_volcans', DECOR, M['peint'], False); BV = L.Batch('LGD_vegetation', DECOR, M['peint']); BO = L.Batch('LGD_cranes', DECOR, M['peint'])
zg = P.height
GREENS = [H('#2a7030'), H('#358038'), H('#226028')]


def couleur(x, y, h, z_, q):
    if z_ == 'mont': return C.mix(H('#7a6a5a'), H('#5e5246'), .5 + .5 * math.sin(h * 1.4 + x))
    if z_ == 'cratere': return H('#3a2a24')
    if z_ == 'volcan': return C.mix(H('#5a4a40'), H('#4a6a3a'), ss_(h))
    if z_ in ('duel', 'camp'): return C.mix(H('#9a8a5a'), H('#8a7a50'), .5 + .5 * math.sin(x * 1.5 + y))
    if z_ in ('rivage', 'port'): return C.mix(H('#e0d0a0'), H('#a89c78'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#3a6a2a'), H('#4a7a32'), .5 + .5 * math.sin(x * .7 + y * .6))


def ss_(h): return max(0, min(1, (6 - h) / 5))


RI.sol('LGD_sol', P, couleur, 33.0)
for c in [P.VOLCAN] + P.VOLCANS:
    HZ.volcan_lave(BS, c[0], c[1], zg(c[0], c[1]) + .15, c[2] * .2, rnd)
JA.fumee(BS, P.VOLCAN[0], P.VOLCAN[1], zg(*P.VOLCAN[:2]) + 1, rnd, 6)
JA.fumee(BS, P.VOLCANS[0][0], P.VOLCANS[0][1], zg(*P.VOLCANS[0][:2]), rnd, 3)
for c in P.MONTS:                                                          # éboulis au pied des Sea Mountains [I]
    for k in range(10):
        a = rnd.uniform(0, 6.28); rr = c[2] * rnd.uniform(.95, 1.3); x, y = c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr
        if P.zone(x, y) in ('jungle', 'camp'): L.rock(BS, C.g2b(x, y, zg(x, y)), .5 + .5 * rnd.random(), H('#6e6256'), rnd=rnd)
JA.arene(B[4], P.DUEL[0], P.DUEL[1], P.DUEL[2] - .4, zg, rnd)
for x, y, a in P.CRANES: JA.crane(BO, x, y, zg(x, y), a, .9, rnd)
for kk in (-1, 1):
    a = P.PORT_A + kk * .08; x, y = P.at_coast(a, .93); A.jetee(B[2], x, y, a, 2.6)
x, y = P.at_coast(P.PORT_A, 1.04); barque(B[2], x, y, .1, P.PORT_A + math.pi / 2, 1.2)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0); C.mark('DRAPEAU_duel', P.DUEL[0], P.DUEL[1], zg(*P.DUEL[:2]) + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'hutte_geant': JA.hutte_geant(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'cire': JA.maison_cire(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'reserve': JA.reserve(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: JA.abri(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'geant': RU.arbre_geant(BV, x, y, z, s * 1.6, rnd)
    elif kind == 'fougere':
        vs = C.bm_cyl(BV.bm, C.g2b(x, y, z - .2), C.g2b(x, y, z + 1.2 * s), .1 * s, .08 * s, 5); BV.paint(vs, H('#5a4a30'), .04)
        L.fern(BV, C.g2b(x, y, z + 1.1 * s), s * 1.2, H('#4a9a3a'))
    else: L.jungle_tree(BV, C.g2b(x, y, z), s * .45, GREENS, rnd=rnd)
RI.finir('little_garden', list(B.values()) + [BS, BV, BO], 'LITTLE GARDEN', nb, cnt, T0)
