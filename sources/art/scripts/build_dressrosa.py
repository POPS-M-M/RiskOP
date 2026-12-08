"""Dressrosa — scène Blender détaillée (île 22), kit rk_dressrosa.py, plan dr_plan.py.
Canon [C] / [C?] / [I] : voir dr_plan.py et art/data/fiches/dressrosa.json.
Exclus : personnages, jouets vivants, nains, emblème des Donquixote, navires identifiables, copie de tout décor officiel.
Usage : python3 build_dressrosa.py → art/blender/islands/dressrosa.blend   (puis export_island.py dressrosa)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_dressrosa as Q
from rk_port import navire, barque
import dr_plan as P

T0 = time.time(); rnd = random.Random(2222)
M, LV, B = RI.scene('DR'); H = C.hexc; DECOR = LV[1]
BM = L.Batch('DR_monuments', DECOR, M['peint']); BV = L.Batch('DR_vegetation', DECOR, M['peint']); BR = L.Batch('DR_rues', DECOR, M['peint'], False)
BF = L.Batch('DR_tournesols', DECOR, M['peint'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'ville' and P.rue_d(x, y) < 1.0: return H('#f6ead2')
    if z_ in ('ville', 'parvis'): return C.mix(H('#e8d0a8'), H('#dcc098'), .5 + .5 * math.sin(x * 1.3 + y * .9))
    if z_ == 'fleurs': return C.mix(H('#e8c030'), H('#6a9a3a'), .35 + .15 * math.sin(x * 3 + y * 2))
    if z_ == 'carta': return C.mix(H('#6a9a48'), H('#7aa858'), .5 + .5 * math.sin(x + y))
    if z_ == 'rochers' or h > 3.5: return C.mix(H('#a07a5a'), H('#8a6648'), .5 + .5 * math.sin(x * 2.1 + y * 1.7 + h))
    if z_ == 'colisee': return H('#d8c4a4')
    if z_ in ('plage', 'port') or q > .9: return C.mix(H('#f0dcb0'), H('#e4cc9c'), .5 + .5 * math.sin(x * 3 + y))
    return H('#a08868')


RI.sol('DR_sol', P, couleur, 36.0)

# avenues et rocade [I]
px, py, pr, ph = P.PLATEAU
for a in list(P.PORTS.values()):
    RI.ruban(BR, [(px + math.cos(a) * d, py + math.sin(a) * d) for d in [pr + 2.8 + i * .5 for i in range(int((P.K.coast_r(a) * .9 - pr - 2.8) / .5))]], 1.6, .07, H('#f6ead2'), zg, lambda x, y: P.zone(x, y) in ('ville', 'parvis', 'carta'))
RI.ruban(BR, [(px + math.cos(t) * 15.0, py + math.sin(t) * 15.0) for t in [k / 160 * 2 * math.pi for k in range(161)]], 1.4, .06, H('#f6ead2'), zg, lambda x, y: P.zone(x, y) == 'ville')

# plateau du Roi, palais, maison des Jouets [C]
zb = zg(px + pr + 1, py); Q.plateau_couronne(BM, px, py, zb, pr, 1.0 + ph - zb, rnd)
zt = 1.0 + ph
top = Q.palais(BM, px, py, zt, rnd); C.mark('DRAPEAU_palais', px, py, zt + top)
Q.maison_jouets(BM, px, py + pr + 1.6, zg(px, py + pr + 2.2), math.pi / 2, rnd)
# colline des Fleurs [C] : tournesols
fx, fy, fr = P.FLEURS
for k in range(240):
    a = rnd.uniform(0, 2 * math.pi); d = fr * .95 * math.sqrt(rnd.random()); x, y = fx + math.cos(a) * d, fy + math.sin(a) * d
    if math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) > 2.6: Q.tournesol(BF, x, y, zg(x, y))
# Colisée [C]
cx, cy, cr = P.COLISEE; Q.colisee(BM, cx, cy, zg(cx, cy), cr, rnd)
# maison de Carta sur sa colline fleurie [C]
hx, hy = P.CARTA[0] + 2, P.CARTA[1] - 3; Q.maison(B[1], hx, hy, zg(hx, hy), math.pi / 2, 1.4, 1.1, 1, rnd)
for k in range(60):
    a = rnd.uniform(0, 6.28); d = rnd.uniform(.9, 2.4); x, y = hx + math.cos(a) * d, hy + math.sin(a) * d
    vs = C.bm_ico(BF.bm, C.g2b(x, y, zg(x, y) + .1), .13, 1, (1, 1, .6)); BF.paint(vs, [H('#f070a0'), H('#fff0f0'), H('#f0c020')][k % 3], .04)
# pont de fer vers Green Bit (niveau 4) [C ; niveau I]
a = P.PONT_A; Q.pont_fer(B[4], P.at_coast(a, .9), P.at_coast(a, 1.18), 1.4)

# maisons, ruines
nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y)
    if b['type'] == 'ruine': Q.ruine(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: Q.maison(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    nb += 1; cnt[b['type']] = cnt.get(b['type'], 0) + 1
# ports
for n, a in P.PORTS.items():
    for kk in (-1, 1):
        x, y = P.at_coast(a + kk * .07, 1.07); navire(B[1] if n in ('acacia', 'sebio') else B[2], x, y, a + 1.57, 2.8, rnd, mats=1 + (kk > 0))
C.mark('PONTON', *P.at_coast(P.PORTS['sebio'], 1.1), 0)
for x, y, s, kind, lv in P.arbres(): (Q.palmier if kind == 'palmier' else Q.oranger)(BV, x, y, zg(x, y), s, rnd)
RI.finir('dressrosa', list(B.values()) + [BM, BV, BR, BF], 'DRESSROSA', nb, cnt, T0)
