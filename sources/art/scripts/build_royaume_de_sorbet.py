"""Royaume de Sorbet — scène Blender détaillée (île 30), pièces de rk_toscane et rk_anglais avec une palette propre, plan so_plan.py.
Canon [C] / [C?] / [I] : voir so_plan.py et art/data/fiches/royaume_de_sorbet.json (décor presque entièrement [I]).
Exclus : personnages, symboles religieux, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Usage : python3 build_royaume_de_sorbet.py → art/blender/islands/royaume_de_sorbet.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_toscane as T, rk_anglais as A, rk_g1 as G1
from rk_port import navire, entrepot
from rk_retrofutur import revolve
import so_plan as P

T0 = time.time(); rnd = random.Random(3030)
M, LV, B = RI.scene('SO'); H = C.hexc; DECOR = LV[1]
BP = L.Batch('SO_palais', DECOR, M['peint'], False); BV = L.Batch('SO_campagne', DECOR, M['peint']); BR = L.Batch('SO_routes', DECOR, M['peint'], False)
zg = P.height
SORBET = [H('#f2a0b4'), H('#f6e08a'), H('#b8e6c8'), H('#f8c08a'), H('#d8c0f0'), H('#fbe8d8')]   # [I] framboise, citron, menthe, abricot, cassis, vanille


def couleur(x, y, h, z_, q):
    if z_ in ('capitale', 'village', 'port') and math.hypot(x - P.CAPITALE[0], y - P.CAPITALE[1]) < 1.8: return H('#e8dcc4')
    if z_ in ('capitale', 'village', 'port', 'palais', 'eglise'): return C.mix(H('#d8c8a4'), H('#c8b894'), .5 + .5 * math.sin(x * 1.2 + y))
    if z_ == 'vignes': return C.mix(H('#8aa04a'), H('#a0aa58'), .5 + .5 * math.sin(x * 2.6))
    if z_ == 'rivage': return C.mix(H('#e8d8a8'), H('#c8b888'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#9ab85a'), H('#b0c068'), .5 + .5 * math.sin(x * .5 + y * .4))


RI.sol('SO_sol', P, couleur, 35.0)
px, py, pr = P.PALAIS
T.palazzo(BP, px, py, zg(px, py), math.pi / 2, 6.0, 4.0, 3, SORBET[5], T.TUILES[0], rnd, loggia=True, alt=True)
for s in (-1, 1):
    tx, ty = px + s * 3.6, py + 2.4; revolve(BP, tx, ty, [(.8, zg(tx, ty) - .4), (.8, zg(tx, ty) + 5.0)], SORBET[0], 12, False); revolve(BP, tx, ty, [(1.0, zg(tx, ty) + 5.0), (0, zg(tx, ty) + 6.6)], H('#7a5ab0'), 12)
C.mark('DRAPEAU_palais', px, py, zg(px, py) + 6.5)
ex, ey = P.EGLISE; A.chapelle(BP, ex, ey, zg(ex, ey), math.pi / 2, rnd)
A.cottage(BP, ex + 2.4, ey + .4, zg(ex + 2.4, ey + .4), math.pi, 1.6, 1.1, rnd, 'tuile')                       # maison d'enfants [C? ; I]
cx, cy = P.CAPITALE[:2]; revolve(BP, cx, cy, [(1.0, zg(cx, cy) - .2), (1.0, zg(cx, cy) + .45), (.3, zg(cx, cy) + .45), (.25, zg(cx, cy) + 1.2), (0, zg(cx, cy) + 1.3)], H('#e0d8c8'), 16)
# routes [I]
def ligne(a, b, w=1.2):
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / .5) + 1
    RI.ruban(BR, [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n + 1)], w, .07, H('#e0d0a8'), zg)
ligne((cx, cy), (px, py + pr)); ligne((cx, cy), (ex + 1, ey + 2)); ligne((cx, cy), P.at_coast(P.PORT_A, .86)); ligne((ex, ey + 2), P.VILLAGES[0][:2], 1.0); ligne((cx - 2, cy - 3), P.VILLAGES[1][:2], 1.0)
# vignes [I]
for k in range(40):
    x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
    if P.zone(x, y) == 'vignes' and P.zone(x + 1.5, y) == 'vignes' and math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) > 3 and math.hypot(x - P.BADGE25[0], y - P.BADGE25[1]) > 3: T.vigne(BV, x, y, zg, .4, 2.2)
# port et phare (niveau 4) [I]
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .13; x, y = P.at_coast(a, .93); G1.quai(B[1], x, y, a, 3.0, 1.0)
for kk, L_ in ((-.8, 3.6), (.8, 3.0)):
    a = P.PORT_A + kk * .1; x, y = P.at_coast(a, 1.13); navire(B[1], x, y, a + math.pi / 2, L_, rnd, voiles=H('#fbe8d8'))
hx, hy = P.at_coast(P.PHARE_A, .92); T.phare(B[4], hx, hy, zg(hx, hy))
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'casa': T.casa(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], SORBET[rnd.randrange(6)], T.TUILES[rnd.randrange(5)], rnd)
    elif t == 'ferme': T.ferme(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: entrepot(lv, x, y, z, b['ang'], b['w'], b['d'], 1.0, SORBET[5], T.TUILES[1], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (T.olivier if kind == 'olivier' else T.pin_parasol)(BV, x, y, zg(x, y), s, rnd)
for k in range(6):
    a = k / 6 * 2 * math.pi; A.chene(BV, ex + math.cos(a) * 3.4, ey + math.sin(a) * 3.0, zg(ex + math.cos(a) * 3.4, ey + math.sin(a) * 3.0), .7, rnd)
RI.finir('royaume_de_sorbet', list(B.values()) + [BP, BV, BR], 'ROYAUME DE SORBET', nb, cnt, T0)
