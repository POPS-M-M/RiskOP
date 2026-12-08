"""Île de Drum — scène Blender détaillée (île 36), plan dm_plan.py, kit rk_drum.py ; maisons et tours de guet de rk_nordique,
sapins enneigés de rk_wano.
Canon [C] / [I] : voir dm_plan.py et art/data/fiches/ile_de_drum.json.
Exclus : personnages, animaux identifiables, emblèmes (aucun insigne royal), inscriptions, navires identifiables.
Usage : python3 build_ile_de_drum.py → art/blender/islands/ile_de_drum.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_drum as DR, rk_nordique as NO, rk_wano as WA, rk_anglais as A
from rk_port import barque
import dm_plan as P

T0 = time.time(); rnd = random.Random(3636)
M, LV, B = RI.scene('DM'); H = C.hexc; DECOR = LV[1]
BS = L.Batch('DM_structures', DECOR, M['peint'], False); BV = L.Batch('DM_vegetation', DECOR, M['peint']); BR = L.Batch('DM_chemins', DECOR, M['peint'], False)
zg = P.height
ROC, ROC2 = H('#8a8a96'), H('#6e7080')


def couleur(x, y, h, z_, q):
    if z_ == 'sommet': return C.mix(H('#f6f8fc'), H('#e4eaf2'), .5 + .5 * math.sin(x * .8 + y * .6))
    if z_ == 'roc':
        k = .5 + .5 * math.sin(h * 1.7 + math.atan2(y, x) * 6)                           # strates du flanc ; neige sur les replats [I]
        return C.mix(ROC, ROC2, k) if (h % 3.2) > .5 else H('#eef2f8')
    if z_ == 'eau': return H('#9ab4c4')
    if z_ in ('ville', 'port'): return C.mix(H('#e2e6ec'), H('#c8ccd2'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'rivage': return C.mix(H('#e8ecf2'), H('#a8aab0'), .5 + .5 * math.sin(x * 2 + y))
    return C.mix(H('#f4f6fa'), H('#e2e8f0'), .5 + .5 * math.sin(x * .5 + y * .45))          # neige [C]


RI.sol('DM_sol', P, couleur, 33.0)
# château au sommet de Drum Rock [C]
cx, cy, cr, ch = P.DRUM_ROCK
gx, gy = P.GARE_BAS; face = math.atan2(gy - cy, gx - cx)
top = DR.chateau(B[4], cx, cy, zg(cx, cy), rnd, face + .3)
# téléphérique [C] : gare haute au bord du plateau, gare basse dans la plaine
hx, hy = cx + math.cos(face) * (cr - 1.1), cy + math.sin(face) * (cr - 1.1)
za = DR.gare(B[4], hx, hy, zg(hx, hy), face + math.pi / 2, rnd); zb = DR.gare(B[2], gx, gy, zg(gx, gy), face + math.pi / 2, rnd)
DR.cables(BS, (hx, hy, za), (gx, gy, zb))
# tours de guet sur deux Drum Rockies [I]
for c in P.ROCKIES[:3]:
    NO.guet(B[3], c[0], c[1], zg(c[0], c[1]), rnd.uniform(0, 6), 1.0, 1.0, rnd)
# chemins de traîneau [C traîneaux ; tracés I] entre les villages et la gare
V = P.VILLES
for a_, b_ in (('bighorn', None), ('cocoa_weed', None), ('gyasta', None), ('robelle', None)):
    vx, vy, _ = V[a_]
    mid = ((vx + gx) / 2 + rnd.uniform(-2, 2), (vy + gy) / 2 + rnd.uniform(-2, 2))
    RI.ruban(BR, RI.dense([(vx, vy), mid, (gx, gy)]), .9, .06, H('#c8ccd4'), zg, lambda x, y: P.zone(x, y) in ('neige', 'ville', 'port'))
for kk in (-1, 0, 1):
    a = P.PORT_A + kk * .12; x, y = P.at_coast(a, .93); A.jetee(B[1], x, y, a, 3.0)
for k in range(3):
    a = P.PORT_A + (k - 1) * .08; x, y = P.at_coast(a, 1.04); barque(B[1], x, y, .1, a + math.pi / 2, 1.3)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0); C.mark('DRAPEAU_chateau', cx, cy, top + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']; lv = B[b['niveau']]
    if t == 'longue': NO.longue_maison(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: NO.maison(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres(): WA.pin_neige(BV, x, y, zg(x, y), s * 1.3)
RI.finir('ile_de_drum', list(B.values()) + [BS, BV, BR], 'ILE DE DRUM', nb, cnt, T0)
