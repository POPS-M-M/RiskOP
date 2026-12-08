"""Île de Kuraigana — scène Blender détaillée (île 38), plan kg_plan.py, kit rk_kuraigana.py ; tours brisées de rk_ruines,
cabanes de rk_aimant, arbres morts de rk_wano.
Canon [C] / [I] : voir kg_plan.py et art/data/fiches/ile_de_kuraigana.json.
Exclus : personnages, animaux identifiables, emblèmes, inscriptions, croix, navires identifiables.
Usage : python3 build_ile_de_kuraigana.py → art/blender/islands/ile_de_kuraigana.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_kuraigana as KU, rk_ruines as RU, rk_aimant as AI, rk_wano as WA, rk_anglais as A
from rk_port import barque
import kg_plan as P

T0 = time.time(); rnd = random.Random(3838)
M, LV, B = RI.scene('KG'); H = C.hexc; DECOR = LV[1]
BS = L.Batch('KG_volutes', DECOR, M['peint'], False); BV = L.Batch('KG_vegetation', DECOR, M['peint']); BR = L.Batch('KG_chemins', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ in ('chateau', 'butte'): return C.mix(H('#6a6a58'), H('#5a5a4c'), .5 + .5 * math.sin(x * 1.5 + y))
    if z_ == 'volute': return C.mix(H('#4a5a3e'), H('#3e4e36'), .5 + .5 * math.sin(h * 2))
    if z_ == 'ruines': return C.mix(H('#7a7468'), H('#6a665a'), .5 + .5 * math.sin(x * 2 + y * 1.6))
    if z_ == 'potager': return H('#6a5038')
    if z_ in ('rivage', 'port'): return C.mix(H('#8a8478'), H('#6e6a60'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#4e5a40'), H('#5a6248'), .5 + .5 * math.sin(x * .6 + y * .5))       # sol sombre [C lugubre ; I]


RI.sol('KG_sol', P, couleur, 31.0)
bx, by, br, bh = P.BUTTE
top = KU.chateau(B[4], bx, by, zg(bx, by), rnd, math.atan2(P.RUINES[1] - by, P.RUINES[0] - bx))
for c in P.VOLUTES: KU.volute(BS, c[0], c[1], 1.1, c[2], c[3], c[4], rnd)
KU.potager(B[1], *P.POTAGER, zg, rnd)
rx, ry, rr = P.RUINES
RI.ruban(BR, RI.dense([(bx - 3, by + 3), (rx + 3, ry - 2), (rx, ry), (-10, 13), P.at_coast(P.PORT_A, .9)]), .9, .06, H('#8a8070'), zg)
RI.ruban(BR, RI.dense([(bx, by + 3), (P.POTAGER[0] - 2, P.POTAGER[1])]), .8, .06, H('#8a8070'), zg)
for kk in (-1, 1):
    a = P.PORT_A + kk * .1; x, y = P.at_coast(a, .93); A.jetee(B[1], x, y, a, 2.6)
for k in range(2):
    a = P.PORT_A + (k - .5) * .08; x, y = P.at_coast(a, 1.04); barque(B[1], x, y, .1, a + math.pi / 2, 1.2)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0); C.mark('DRAPEAU_chateau', bx, by, zg(bx, by) + top + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'ruine': KU.ruine(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    elif t == 'tour': RU.tour_guet_ruine(lv, x, y, z, rnd)
    else: AI.cabane(lv, x, y, z, b['ang'], b['w'] / 2, rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (WA.arbre_mort if kind == 'mort' else RU.conifere)(BV, x, y, zg(x, y), s * (1.4 if kind == 'mort' else 1.1), rnd)
RI.finir('ile_de_kuraigana', list(B.values()) + [BS, BV, BR], 'ILE DE KURAIGANA', nb, cnt, T0)
