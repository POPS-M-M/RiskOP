"""Weatheria — scène Blender détaillée (île 42), plan we_plan.py, kit rk_meteo.py ; maisons rondes et nuages de rk_ciel.
Canon [C] / [I] : voir we_plan.py et art/data/fiches/weatheria.json.
Exclus : personnages, animaux, emblèmes, inscriptions, navires identifiables.
Usage : python3 build_weatheria.py → art/blender/islands/weatheria.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_meteo as ME, rk_ciel as CI, rk_g1 as G1
import we_plan as P

T0 = time.time(); rnd = random.Random(4242)
M, LV, B = RI.scene('WE'); H = C.hexc; DECOR = LV[1]
BN = L.Batch('WE_nuages', DECOR, M['peint']); BV = L.Batch('WE_vegetation', DECOR, M['peint']); BR = L.Batch('WE_chemins', DECOR, M['peint'], False)
BJ = L.Batch('WE_jardin', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'nuage': return C.mix(H('#f4f6fa'), H('#dce4ee'), .5 + .5 * math.sin(x + y))
    if z_ == 'jardin': return C.mix(H('#7aaa5a'), H('#6a9a4a'), (int(x * 1.3) % 2) * .7)
    if z_ in ('centre', 'quai'): return H('#dcd8cc')
    if z_ == 'village': return C.mix(H('#c8d8a0'), H('#d8dcb8'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#9ac46a'), H('#a8cc78'), .5 + .5 * math.sin(x * .6 + y * .5))


RI.sol('WE_sol', P, couleur, 31.0)
# socle de nuages tout autour [I]
n = 70
CI.bourrelet(BN, [P.at_coast(k / n * 2 * math.pi, .97) for k in range(n)], 1.4, rnd, 1.5)
CI.bourrelet(BN, [P.at_coast(k / 50 * 2 * math.pi + .05, 1.0) for k in range(50)], .2, rnd, 1.7)
cx, cy = P.CENTRE; top = ME.centre(B[4], cx, cy, zg(cx, cy), rnd)
for x, y, kind in P.plants(): ME.boule(BJ, x, y, zg(x, y), kind, rnd)
for mx, my in P.MATS: ME.mat_anemo(B[3], mx, my, zg(mx, my), rnd)
vx, vy, vr = P.VILLAGE
RI.ruban(BR, RI.dense([(vx, vy), (cx - 2, cy + 3)]), 1.0, .06, H('#e8e0c8'), zg)
RI.ruban(BR, RI.dense([(vx, vy), (P.JARDIN[0] + 4, P.JARDIN[1] + 2)]), 1.0, .06, H('#e8e0c8'), zg)
RI.ruban(BR, RI.dense([(vx, vy), P.at_coast(P.QUAI_A, .86)]), 1.0, .06, H('#e8e0c8'), zg)
for k in range(3):
    a = P.QUAI_A + (k - 1) * .1; x, y = P.at_coast(a, .99); ME.navire_ballon(B[2], x, y, 1.4, a + math.pi / 2, rnd)
C.mark('PONTON', *P.at_coast(P.QUAI_A, 1.1), 0); C.mark('DRAPEAU_centre', cx, cy, zg(cx, cy) + top + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'ronde': CI.maison_nuage(lv, x, y, z, b['ang'], b['w'] * .7, b['etages'], rnd)
    elif t == 'labo': ME.labo(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: ME.hangar(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): G1.arbre_rond(BV, x, y, zg(x, y), s, rnd)
RI.finir('weatheria', list(B.values()) + [BN, BV, BR, BJ], 'WEATHERIA', nb, cnt, T0)
