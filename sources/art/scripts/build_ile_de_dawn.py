"""Île de Dawn — scène Blender détaillée (île 26), kit rk_goa.py, plan dw_plan.py.
Canon [C] / [C?] / [I] : voir dw_plan.py et art/data/fiches/ile_de_dawn.json.
Exclus : personnages, Jolly Roger, navires identifiables, emblème du royaume, copie de tout décor officiel.
Usage : python3 build_ile_de_dawn.py → art/blender/islands/ile_de_dawn.blend   (puis export_island.py ile_de_dawn)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_goa as Q
from rk_port import navire, entrepot
import rk_g1 as G1, rk_aimant as AI
import dw_plan as P

T0 = time.time(); rnd = random.Random(2626)
M, LV, B = RI.scene('DW'); H = C.hexc; DECOR = LV[1]
BC = L.Batch('DW_chateau', DECOR, M['peint']); BM = L.Batch('DW_mur', DECOR, M['peint'], False); BG = L.Batch('DW_decharge', DECOR, M['peint'], False)
BV = L.Batch('DW_foret', DECOR, M['peint']); BR = L.Batch('DW_routes', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ in ('haute_ville', 'ville_basse', 'mur'): return C.mix(H('#c8bca4'), H('#b8ac94'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ == 'gray': return C.mix(H('#6a665e'), H('#7e7464'), .5 + .5 * math.sin(x * 2.1 + y * 1.4))
    if z_ in ('fuchsia', 'port_fuchsia', 'port_goa'): return H('#c8b890')
    if z_ == 'champs':
        k = int(math.floor((x * .8 + y * .3) / 2.2)) % 4
        return [H('#c8b45a'), H('#8aaa4a'), H('#a8b860'), H('#b89a5a')][k]
    if z_ == 'rivage': return C.mix(H('#d8c898'), H('#9a9a70'), .5 + .5 * math.sin(x * 2 + y))
    if z_ in ('colubo', 'foret'): return C.mix(H('#3e7a36'), H('#4e8a3e'), .5 + .5 * math.sin(x * .7 + y * .5))
    return C.mix(H('#6aa04a'), H('#7aac52'), .5 + .5 * math.sin(x * .6 + y * .4))


RI.sol('DW_sol', P, couleur, 41.0, .55)

gx, gy = P.GOA
top = Q.chateau(BC, gx, gy, zg(gx, gy), rnd); C.mark('DRAPEAU_chateau', gx, gy, top + .2)
Q.mur(BM, gx, gy, P.MUR_R, zg, 1.6, lambda x, y: not (abs(x - gx) < 1.0 and y > gy) and P.zone(x, y) != 'mer' and P.pol(x, y)[2] < .97, rnd)
Q.mur(BM, gx, gy, P.HAUTE_R, zg, 1.0, lambda x, y: not (abs(x - gx) < .8 and y > gy), rnd)
Q.decharge(BG, P.GRAY[0], P.GRAY[1], zg(*P.GRAY[:2]), P.GRAY[2], rnd)
fx, fy = P.FUCHSIA[0] + 3.5, P.FUCHSIA[1] - 2.5; Q.moulin(BC, fx, fy, zg(fx, fy), rnd)
dx, dy = P.DADAN; Q.cabane_montagne(BC, dx, dy, zg(dx, dy), .8, rnd)
cx, cy = P.CABANE_ARBRE; Q.cabane_arbre(BV, cx, cy, zg(cx, cy), rnd)

# routes [I] : grand-rue de la porte sud, route Goa – Fuchsia, chemin du Colubo
def ligne(a, b, w=1.3):
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / .5) + 1
    RI.ruban(BR, [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n + 1)], w, .07, H('#c8b890'), zg, ok=lambda x, y: P.zone(x, y) not in ('mer', 'gray'))
ligne((gx, gy + 2.8), (gx, gy + P.MUR_R + 1.5)); ligne((gx, gy + P.MUR_R + 1.5), (2, 6)); ligne((2, 6), P.FUCHSIA[:2]); ligne(P.FUCHSIA[:2], (-12, 4), 1.0)
ligne(P.FUCHSIA[:2], P.at_coast(P.FUCHSIA_PORT, .9), 1.2); ligne((gx, gy), P.at_coast(P.GOA_PORT, .88), 1.2)

# ports : Fuchsia (village), port de la capitale (niveau 4) [I]
for kk in (-1, 0, 1):
    a = P.FUCHSIA_PORT + kk * .1; x, y = P.at_coast(a, .95); G1.quai(B[1], x, y, a, 3.0, .9)
x, y = P.at_coast(P.FUCHSIA_PORT + .05, 1.12); navire(B[1], x, y, P.FUCHSIA_PORT + math.pi / 2, 3.2, rnd, mats=1)
for kk in (-1, 0, 1):
    a = P.GOA_PORT + kk * .09; x, y = P.at_coast(a, .94); G1.quai(B[4], x, y, a, 3.6, 1.0)
for kk in (-1, 1):
    a = P.GOA_PORT + kk * .07; x, y = P.at_coast(a, 1.13); navire(B[4], x, y, a + math.pi / 2, 4.0, rnd, mats=2)
C.mark('PONTON', *P.at_coast(P.FUCHSIA_PORT, 1.1), 0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'noble': Q.noble(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'basse': Q.basse(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'village': Q.village(lv, x, y, z, b['ang'], b['w'], b['d'], 1, rnd)
    elif t == 'ferme': Q.ferme(lv, x, y, z, b['ang'], b['w'] * .7, b['d'] * .8, rnd)
    else: entrepot(lv, x, y, z, b['ang'], b['w'], b['d'], 1.1, H('#c8b8a0'), H('#7a4a34'), rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (Q.feuillu if kind == 'feuillu' else AI.pin)(BV, x, y, zg(x, y), s, rnd)
RI.finir('ile_de_dawn', list(B.values()) + [BC, BM, BG, BV, BR], 'ILE DE DAWN', nb, cnt, T0)
