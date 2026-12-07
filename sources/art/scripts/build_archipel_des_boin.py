"""Archipel des Boin — scène Blender détaillée (île 48), plan bo_plan.py, kit rk_boin.py.
Canon [C] / [I] : voir bo_plan.py et art/data/fiches/archipel_des_boin.json.
Exclus : personnages, animaux, insectes, emblèmes, inscriptions.
Usage : python3 build_archipel_des_boin.py → art/blender/islands/archipel_des_boin.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_boin as BO
import bo_plan as P

T0 = time.time(); rnd = random.Random(4848)
M, LV, B = RI.scene('BO'); H = C.hexc; DECOR = LV[1]
BV = L.Batch('BO_vegetation', DECOR, M['peint']); BF = L.Batch('BO_fleurs', DECOR, M['peint'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'riviere': return C.mix(H('#e8c878'), H('#f4dc98'), .5 + .5 * math.sin(x * 2.2 + y * 1.7))   # [C] rivière de ramen : bouillon
    if z_ == 'berge': return C.mix(H('#e8d8a0'), H('#d0c888'), .5 + .5 * math.sin(x * 1.6))
    if z_ == 'foret': return C.mix(H('#3e8a30'), H('#4f9a38'), .5 + .5 * math.sin(x * .9 + y))
    if z_ == 'coeur': return C.mix(H('#7cc050'), H('#f0a0c0'), .25 + .25 * math.sin(x * 3 + y * 2))
    if z_ == 'canal': return C.mix(H('#5a9a8a'), H('#7ab0a0'), .5)
    base = C.mix(H('#7cc050'), H('#9ad060'), .5 + .5 * math.sin(x * .7 + y * .6))
    d, k = P._fleur(x, y)
    return C.mix(base, H('#c8e080'), .25 * (1 - d))                                                     # cœur de chaque fleur-île plus clair


RI.sol('BO_sol', P, couleur, 29.5)
cx, cy = P.COEUR; BO.fleur_monument(B[4], cx, cy, zg(cx, cy), rnd)
for k in range(1, 5):                                                       # [C] îles-fleurs : une fleur au cœur de chaque petite île [I]
    fx, fy, fr, n, ph = P.FLEURS[k]
    if P.zone(fx, fy) != 'canal': BO.fleur(B[3], fx, fy, zg(fx, fy), 1.6, rnd)
for k in range(10):                                                         # « nouilles » claires dans la rivière [I]
    a, b = P.RIVIERE[k % (len(P.RIVIERE) - 1)], P.RIVIERE[k % (len(P.RIVIERE) - 1) + 1]; t = rnd.random()
    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    vs = C.bm_tube(BF.bm, [C.g2b(x + .4 * math.sin(j * 1.3), y + j * .15 - .4, zg(x, y) + .06) for j in range(6)], lambda t: .05, 4); BF.paint(vs, H('#fff0c0'), .03)
C.mark('DRAPEAU_fleur', cx, cy, zg(cx, cy) + 12)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    {'cabane': BO.cabane, 'abri': BO.abri, 'guet': BO.guet}[t](lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    z = zg(x, y)
    if kind == 'fleur': BO.fleur(BF, x, y, z, s, rnd)
    elif kind == 'bulbe': BO.bulbe(BV, x, y, z, s, rnd)
    elif kind == 'mais': BO.mais(BV, x, y, z, s, rnd)
    elif kind == 'prunier': BO.prunier(BV, x, y, z, s, rnd)
    elif kind == 'pop': BO.pop(BV, x, y, z, s, rnd)
    else: BO.jungle(BV, x, y, z, s, rnd)
for k in range(260):                                                       # tapis de petites fleurs [I]
    x, y = rnd.uniform(-28, 28), rnd.uniform(-28, 28)
    if P.zone(x, y) == 'prairie' and math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) > 2.6 and math.hypot(x - P.BADGE25[0], y - P.BADGE25[1]) > 2.3:
        L.flower_patch(BF, C.g2b(x, y, zg(x, y)), .5, [H('#f05a8a'), H('#f4e040'), H('#f8f4f0'), H('#a05ad8')], rnd)
RI.finir('archipel_des_boin', list(B.values()) + [BV, BF], 'ARCHIPEL_DES_BOIN', nb, cnt, T0)
