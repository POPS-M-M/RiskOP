"""Île de Winner — scène Blender détaillée (île 33), plan wi_plan.py ; maisons de rk_anglais, phare de rk_toscane.
Canon [C] / [I] : voir wi_plan.py et art/data/fiches/ile_de_winner.json.
Exclus : personnages, sous-marin et navires identifiables, emblèmes, inscriptions, copie de tout décor officiel.
Usage : python3 build_ile_de_winner.py → art/blender/islands/ile_de_winner.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_anglais as A, rk_toscane as T, rk_g1 as G1, rk_aimant as AI, rk_goa as GO
from rk_port import navire, barque
import wi_plan as P

T0 = time.time(); rnd = random.Random(3333)
M, LV, B = RI.scene('WI'); H = C.hexc; DECOR = LV[1]
BM = L.Batch('WI_montagne', DECOR, M['peint'], False); BV = L.Batch('WI_vegetation', DECOR, M['peint']); BR = L.Batch('WI_chemins', DECOR, M['peint'], False)
zg = P.height
ROC, ROC2, COUPE = H('#7a7268'), H('#5e5850'), H('#a89c88')


def couleur(x, y, h, z_, q):
    if z_ == 'coupe': return C.mix(COUPE, H('#bcb09a'), .5 + .5 * math.sin(x * 4 + y * 3))                 # tranche nette, pierre à vif
    if z_ == 'montagne': return C.mix(ROC, H('#6a7a4a'), .5 * (1 - min(1, h / 8)) + .25 * math.sin(x + y))
    if z_ in ('village', 'port'): return H('#c8b890')
    if z_ == 'rivage': return C.mix(H('#d8c898'), H('#8a8676'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'bois': return H('#3e6a3a')
    return C.mix(H('#7a9a52'), H('#8aa45a'), .5 + .5 * math.sin(x * .6 + y * .5))


RI.sol('WI_sol', P, couleur, 33.0)
# sommet tranché couché [C : montagne soulevée puis découpée ; forme I] : tronc de cône renversé sur le flanc
mx, my, mr, mh, mc = P.MONT; sx, sy = P.SOMMET; s0 = zg(sx, sy)
ax = math.atan2(sy - my, sx - mx) - math.pi / 2; ca, sa = math.cos(ax), math.sin(ax)
rb = mr * (1 - (mc / mh) ** (1 / 1.25)) * 1.25 * .95; hcone = (mh - mc) * .85
ring_b, ring_t = [], []
n = 14
for k in range(n):
    t = k / n * 2 * math.pi
    for rr, L_, lst in ((rb, 0.0, ring_b), (rb * .08, hcone, ring_t)):
        u = math.cos(t) * rr; v = math.sin(t) * rr                                          # repère du cône couché : axe horizontal vers ax
        px = sx + ca * (L_ - hcone * .3) - sa * u; py = sy + sa * (L_ - hcone * .3) + ca * u; pz = s0 + rb * .75 + v * .9
        lst.append(BM.bm.verts.new(C.g2b(px, py, pz)))
for k in range(n):
    BM.bm.faces.new((ring_b[k], ring_b[(k + 1) % n], ring_t[(k + 1) % n], ring_t[k]))
f = BM.bm.faces.new(ring_b[::-1]); BM.paint(ring_b, COUPE, .03); BM.paint(ring_t, ROC2, .04)
# rochers fendus [I]
for k in range(14):
    a = rnd.uniform(0, 6.28); rr = mr * rnd.uniform(1.0, 1.7); x, y = mx + math.cos(a) * rr, my + math.sin(a) * rr
    if P.zone(x, y) in ('lande', 'montagne') and math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) > 3.2:
        for s in (-1, 1):
            vs = C.bm_ico(BM.bm, C.g2b(x + s * .25 * math.cos(a), y + s * .25 * math.sin(a), zg(x, y) + .3), .7 + .4 * rnd.random(), 1, (.55, 1, .9), .25, k * 3 + s); BM.paint(vs, ROC, .05)
# chemins, port, phare (niveau 4) [I]
vx, vy, vr = P.VILLAGE
for a in (P.PORT_A, math.atan2(-vy, -vx)):
    n_ = 14; RI.ruban(BR, [(vx + math.cos(a) * k * .55, vy + math.sin(a) * k * .55) for k in range(n_)], 1.0, .06, H('#d8c8a0'), zg)
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .12; x, y = P.at_coast(a, .93); A.jetee(B[1], x, y, a, 3.0)
for k in range(4):
    a = P.PORT_A + (k - 1.5) * .07; x, y = P.at_coast(a, 1.04); barque(B[1], x, y, .1, a + math.pi / 2, 1.3)
hx, hy = P.at_coast(P.PHARE_A, .9); T.phare(B[4], hx, hy, zg(hx, hy))
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0); C.mark('DRAPEAU_mont', mx, my, zg(mx, my) + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'maison': A.cottage(lv, x, y, z, b['ang'], b['w'], b['d'], rnd, 'ardoise' if rnd.random() < .5 else 'chaume')
    elif t == 'cabane': AI.cabane(lv, x, y, z, b['ang'], b['w'] / 2, rnd)
    else: A.ferme(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): (AI.pin if kind == 'pin' else GO.feuillu)(BV, x, y, zg(x, y), s, rnd)
RI.finir('ile_de_winner', list(B.values()) + [BM, BV, BR], 'ILE DE WINNER', nb, cnt, T0)
