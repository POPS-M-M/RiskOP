"""Lodestar — scène Blender détaillée (île 25), kit rk_aimant.py, plan ls_plan.py.
Canon [C] / [I] : voir ls_plan.py et art/data/fiches/lodestar.json (décor entièrement [I] : l'œuvre ne montre pas l'île).
Exclus : personnages, Jolly Roger, navires identifiables, copie de tout décor officiel.
Usage : python3 build_lodestar.py → art/blender/islands/lodestar.blend   (puis export_island.py lodestar)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_aimant as Q
from rk_port import navire, entrepot, bitte
import rk_g1 as G1
import ls_plan as P

T0 = time.time(); rnd = random.Random(2525)
M, LV, B = RI.scene('LS'); H = C.hexc; DECOR = LV[1]
BA = L.Batch('LS_magnetite', DECOR, M['peint'], False); BM = L.Batch('LS_monuments', DECOR, M['peint'])
BV = L.Batch('LS_foret', DECOR, M['peint']); BR = L.Batch('LS_routes', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ in ('ville', 'place', 'port') and P.route_d(x, y) < .9: return H('#c8b890')
    if z_ in ('piton', 'eboulis'):
        v = math.sin(x * 1.9 + y * 1.3 + h * .8)
        base = C.mix(H('#3a3c42'), H('#5a5a5e'), .5 + .5 * math.sin(x * .8 - y * .6))
        if z_ == 'eboulis': base = C.mix(base, H('#6a7a4a'), .35)
        return C.mix(base, H('#9a4a2a'), .7) if v > .86 else base
    if z_ == 'ville': return C.mix(H('#a8a078'), H('#9a9a6c'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ in ('port', 'place'): return H('#b8ae98')
    if z_ == 'cap': return H('#8a9a6a')
    if z_ == 'rivage': return C.mix(H('#c8b890'), H('#8a8a70'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#4a7a40'), H('#5a8a4a'), .5 + .5 * math.sin(x * .7 + y * .5))


RI.sol('LS_sol', P, couleur, 33.0)

# aiguilles de magnétite sur le piton [I]
px, py, pr, ph = P.PITON
Q.aiguille(BA, px, py, zg(px, py) - 2.0, 7.0, 1.8, rnd)
for k in range(26):
    a = rnd.uniform(0, 2 * math.pi); rr = pr * rnd.uniform(.15, .95); x, y = px + math.cos(a) * rr, py + math.sin(a) * rr
    if P.zone(x, y) not in ('piton', 'eboulis') or math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) < 3.2: continue
    Q.aiguille(BA, x, y, zg(x, y), 1.5 + 4.0 * (1 - rr / pr) * rnd.random() + 1.0, .5 + .5 * rnd.random(), rnd)
C.mark('DRAPEAU_piton', px, py, zg(px, py) + 5.2)
# mines [I]
for mx, my in P.MINES:
    a = math.atan2(my - py, mx - px); Q.mine(BM, mx, my, zg(mx, my), a, rnd)

# routes [I]
plx, ply, plr = P.PLACE
hx, hy = P.at_coast(P.PORT_A, .84); cx, cy = P.at_coast(P.OBS_A, .78)
for (ax, ay), (bx, by) in (((plx, ply), (hx, hy)), ((plx, ply), (P.MINES[0][0], P.MINES[0][1] + 3)), ((plx, ply), (cx, cy))):
    n = int(math.hypot(bx - ax, by - ay) / .5) + 1
    RI.ruban(BR, [(ax + (bx - ax) * t / n, ay + (by - ay) * t / n) for t in range(n + 1)], 1.4, .07, H('#c8b890'), zg)
RI.ruban(BR, [(plx + math.cos(a) * 9.0, ply + math.sin(a) * 9.0) for a in [k / 120 * 2 * math.pi for k in range(121)]], 1.2, .07, H('#c8b890'), zg,
         ok=lambda x, y: y > -3 and P.zone(x, y) in ('ville', 'port'))
# place à rose des vents [I] et fontaine
Q.rose_des_vents(BM, plx, ply, zg(plx, ply) + .05, plr)
# observatoire du cap (niveau 4) [I]
ox, oy = P.at_coast(P.OBS_A, .86); Q.observatoire(B[4], ox, oy, zg(ox, oy), P.OBS_A, rnd)

# port [I]
for kk in (-2, -1, 0, 1, 2):
    a = P.PORT_A + kk * .11; x, y = P.at_coast(a, .93); G1.quai(B[1], x, y, a, 3.6, 1.0)
for kk, L_ in ((-1.5, 4.0), (.5, 3.4), (2.0, 4.4)):
    a = P.PORT_A + kk * .1; x, y = P.at_coast(a, 1.14); navire(B[1], x, y, a + math.pi / 2, L_, rnd, mats=2 + (L_ > 4))
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'maison': Q.maison(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'auberge': Q.auberge(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'cabane': Q.cabane(lv, x, y, z, b['ang'], b['w'] / 2, rnd)
    else: entrepot(lv, x, y, z, b['ang'], b['w'], b['d'], 1.1, H('#c8b8a0'), H('#7a4a34'), rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (Q.pin if kind == 'pin' else Q.arbre_rond)(BV, x, y, zg(x, y), s, rnd)
RI.finir('lodestar', list(B.values()) + [BA, BM, BV, BR], 'LODESTAR', nb, cnt, T0)
