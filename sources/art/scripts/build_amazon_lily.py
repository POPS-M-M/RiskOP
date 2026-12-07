"""Amazon Lily — scène Blender détaillée (île 32), kit rk_kuja.py, plan al_plan_amazon.py.
Canon [C] / [C?] / [I] : voir al_plan_amazon.py et art/data/fiches/amazon_lily.json.
Exclus : personnages, serpents et autres animaux, emblèmes, inscriptions, navires identifiables, copie de tout décor officiel.
Usage : python3 build_amazon_lily.py → art/blender/islands/amazon_lily.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_kuja as Q, rk_g1 as G1, rk_retrofutur as RF
from rk_port import navire, entrepot
import al_plan_amazon as P

T0 = time.time(); rnd = random.Random(3232)
M, LV, B = RI.scene('AL'); H = C.hexc; DECOR = LV[1]
BC = L.Batch('AL_chateau', DECOR, M['peint'], False); BV = L.Batch('AL_jungle', DECOR, M['peint']); BR = L.Batch('AL_rues', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'falaise': return C.mix(H('#8a7a62'), H('#a89878'), .5 + .5 * math.sin(h * 1.3 + x * .8)) if h < 9 else C.mix(H('#5a8a4a'), H('#8a7a62'), .4)
    if z_ in ('village', 'arene', 'breche', 'port'): return C.mix(H('#d8c8a0'), H('#c8b890'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ == 'plage': return C.mix(H('#efe0b0'), H('#d8c898'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#2e7a34'), H('#3e8a3a'), .5 + .5 * math.sin(x * .7 + y * .6))


RI.sol('AL_sol', P, couleur, 35.0, .45)
vx, vy = P.VILLAGE
ca = P.CHATEAU_A; cx, cy = vx + math.cos(ca) * (P.RI_ - .6), vy + math.sin(ca) * (P.RI_ - .6)
top = Q.chateau_suspendu(BC, cx, cy, ca + math.pi, 1.5, 9.5, rnd); C.mark('DRAPEAU_chateau', cx, cy, top)
ax, ay, ar = P.ARENE; Q.arene(BC, ax, ay, zg(ax, ay), ar, rnd)
bx, by = vx + math.cos(P.PORTE_A) * (P.RE_ + .5), vy + math.sin(P.PORTE_A) * (P.RE_ + .5); Q.portique(BC, bx, by, zg(bx, by), P.PORTE_A)
RI.ruban(BR, [(vx - k * .5, vy) for k in range(int(P.RE_ * 2 + 6))], 1.2, .07, H('#e8d8b0'), zg, ok=lambda x, y: P.zone(x, y) in ('village', 'breche', 'port', 'jungle', 'plage'))
gx, gy = P.at_coast(P.GUET_A, .88); Q.pagode(B[4], gx, gy, zg(gx, gy), rnd)
for kk in (-1, 0, 1):
    a = P.PORTE_A + kk * .12; x, y = P.at_coast(a, .93); G1.quai(B[1], x, y, a, 3.0, 1.0)
x, y = P.at_coast(P.PORTE_A + .08, 1.14); navire(B[1], x, y, P.PORTE_A + math.pi / 2, 4.2, rnd, voiles=H('#f0e0c8'), coque_col=H('#a8503a'), mats=2)
C.mark('PONTON', *P.at_coast(P.PORTE_A, 1.1), 0)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'maison': Q.pavillon(lv, x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    else: entrepot(lv, x, y, z, b['ang'], b['w'], b['d'], 1.0, H('#f4ecdc'), H('#3e8a5a'), rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
import rk_lib as LB
for x, y, s, kind, lv in P.arbres():
    if kind == 'palmier': RF.palmier(BV, x, y, zg(x, y), s, rnd)
    else: RF.arbre_tropical(BV, x, y, zg(x, y), s, rnd)
RI.finir('amazon_lily', list(B.values()) + [BC, BV, BR], 'AMAZON LILY', nb, cnt, T0)
