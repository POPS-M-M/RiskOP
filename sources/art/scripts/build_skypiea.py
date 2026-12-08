"""Skypiea — scène Blender détaillée (île 23), kit rk_ciel.py (+ nuages de rk_retrofutur), plan sk_plan.py.
Canon [C] / [C?] / [I] : voir sk_plan.py et art/data/fiches/skypiea.json.
Exclus : personnages, animaux géants identifiables, navire Maxim, copie de tout décor officiel.
Usage : python3 build_skypiea.py → art/blender/islands/skypiea.blend   (puis export_island.py skypiea)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_ciel as Q
import sk_plan as P

T0 = time.time(); rnd = random.Random(2323)
M, LV, B = RI.scene('SK'); H = C.hexc; DECOR = LV[1]
BN = L.Batch('SK_nuages', DECOR, M['peint']); BT = L.Batch('SK_haricot', DECOR, M['peint']); BF = L.Batch('SK_feuilles', DECOR, M['peint'])
BO = L.Batch('SK_or', DECOR, M['brillant']); BV = L.Batch('SK_jungle', DECOR, M['peint']); BM = L.Batch('SK_monuments', DECOR, M['peint'])
BR = L.Batch('SK_route', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ in ('upper', 'autel'): return C.mix(H('#6a8a3a'), H('#8a7a4a'), .5 + .5 * math.sin(x * .7 + y * .9))
    if z_ == 'shandora': return C.mix(H('#b8a07a'), H('#8a8a4a'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ in ('anges', 'shandia', 'route'): return C.mix(H('#ffffff'), H('#eef2f8'), .5 + .5 * math.sin(x * 2 + y))
    if h > P.MER_Z + .3 and z_ not in ('mer_blanche', 'bord'): return H('#8a7a5a')
    return C.mix(H('#e4eef8'), H('#d4e2f0'), .5 + .5 * math.sin(x * .9 + y * 1.1))       # mer blanche


RI.sol('SK_sol', P, couleur, 33.0)
# bourrelets de nuages : bords de l'île des Anges, du village, de la mer blanche
for (cx, cy, r), z in ((P.ANGES, P.NUAGE_Z), (P.SHANDIA, P.NUAGE_Z)):
    Q.bourrelet(BN, [(cx + math.cos(a) * r * .98, cy + math.sin(a) * r * .98) for a in [k / int(r * 3) * 2 * math.pi for k in range(int(r * 3))]], z, rnd, .8)
Q.bourrelet(BN, [P.at_coast(a, .95) for a in [k / 70 * 2 * math.pi for k in range(70)]], P.MER_Z - .1, rnd, 1.4)
# nuages d'île épars sur la mer blanche [C : nuages ; I : disposition]
for k in range(40):
    a = rnd.uniform(0, 2 * math.pi); x, y = P.at_coast(a, rnd.uniform(.35, .9))
    if P.zone(x, y) == 'mer_blanche' and math.hypot(x - P.BADGE25[0], y - P.BADGE25[1]) > 3: Q.boule_nuage(BN, x, y, P.MER_Z, .6 + .7 * rnd.random(), rnd, .45)
# route lactée [C]
ax, ay = P.ANGES[0] - 5, P.ANGES[1] - 4; bx, by = P.UPPER[0] + 9, P.UPPER[1] + 8
RI.ruban(BR, [(ax + (bx - ax) * t / 40, ay + (by - ay) * t / 40) for t in range(41)], 1.6, .06, H('#fffbe8'), zg)

# Giant Jack, cloche, ruines, autel [C]
jx, jy = P.JACK; top = Q.haricot((BT, BF), jx, jy, zg(jx, jy), 30.0, rnd)
Q.cloche((BN, BO), jx + 2.6, jy - 2.6, top - 1.0, rnd); C.mark('DRAPEAU_cloche', jx + 2.6, jy - 2.6, top + 4)
ax_, ay_ = P.AUTEL; Q.autel(BM, ax_, ay_, zg(ax_, ay_), rnd)
# Porte du Ciel (niveau 4) [C]
gx, gy = P.at_coast(P.PORTE, .86); Q.porte_ciel(B[4], gx, gy, zg(gx, gy), P.PORTE + math.pi, rnd)
C.mark('PONTON', *P.at_coast(math.pi / 2, 1.08), 0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']
    if t == 'maison_nuage': Q.maison_nuage(B[b['niveau']], x, y, z, b['ang'], b['w'] / 2 / .85, b['etages'], rnd)
    elif t == 'tipi': Q.tipi(B[b['niveau']], x, y, z, b['ang'], b['w'] / 2 / .85, rnd)
    else: Q.ruine(B[b['niveau']], x, y, z, b['ang'], b['w'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
sx, sy, sr = P.SHANDIA
for k in range(5):
    a = k / 5 * 2 * math.pi; x, y = sx + math.cos(a) * sr * .3, sy + math.sin(a) * sr * .45; Q.totem(B[2], x, y, zg(x, y), rnd)
for x, y, s, kind, lv in P.arbres(): (Q.arbre_geant if kind == 'geant' else Q.palmier)(BV, x, y, zg(x, y), s, rnd)
RI.finir('skypiea', list(B.values()) + [BN, BT, BF, BO, BV, BM, BR], 'SKYPIEA', nb, cnt, T0)
