"""Archipel des Sabaody — scène Blender détaillée (île 18), kit rk_sabaody.py (+ rk_port, rk_retrofutur, rk_corail pour le verre
des bulles), plan sb_plan.py. Canon [C] / [C?] / [I] : voir sb_plan.py et art/data/fiches/sabaody.json.
Exclus : personnages, Dragons Célestes, Poissons volants, emblème de la Marine, navires identifiables, copie de tout décor officiel.
Usage : python3 build_sabaody.py → art/blender/islands/sabaody.blend   (puis export_island.py sabaody)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_sabaody as S, rk_corail as CO
from rk_port import navire, barque
import sb_plan as P

T0 = time.time(); rnd = random.Random(1818)
M, LV, B = RI.scene('SB'); H = C.hexc; DECOR = LV[1]
BT = (L.Batch('SB_arbres', DECOR, M['peint']), L.Batch('SB_feuillage', DECOR, M['peint']))
BB = {k: L.Batch('SB_bulles_%d' % k, LV[k], M['brillant']) for k in (1, 2, 4)}
BE = L.Batch('SB_eau', DECOR, M['eau'], False); BV = L.Batch('SB_vegetation', DECOR, M['peint']); BR = L.Batch('SB_ponts', DECOR, M['peint'])
B3 = L.Batch('SB_anneaux_bulles', DECOR, M['brillant'])
zg = P.height
QC = {'encheres': '#c8b08a', 'sans_loi': '#b8a080', 'parc': '#e8c8d4', 'touristique': '#e4d2a4', 'port': '#c8c0ac', 'marine': '#e0e2e4', 'hotels': '#c8dce0'}


# ------------------------------------------------------------------ 1. sol : plateaux de racines, lagune peu profonde [C : forêt sortie de l'océan]
def couleur(x, y, h, z_, q):
    if z_ in QC:
        c = C.mix(H(QC[z_]), H('#a08868'), .15 + .1 * math.sin(x * 1.7 + y * 1.3))
        if (int(math.floor(x * 1.2)) + int(math.floor(y * 1.2))) % 2 == 0: c = C.mix(c, H('#ffffff'), .06)      # pavés
        return c
    if z_ == 'tronc': return H('#7a6a50')
    if z_ in ('racines',) or h > .2: return C.mix(H('#8a6a4a'), H('#6a5038'), .5 + .5 * math.sin(x * 2.3 + y * 1.9))
    return C.mix(H('#6a8a70'), H('#8a9a78'), .5 + .5 * math.sin(x * .9 + y))


RI.sol('SB_sol', P, couleur, 33.0)
vs = [BE.bm.verts.new(C.g2b(*P.at_coast(a, .975), .0)) for a in [k / 96 * 2 * math.pi for k in range(96)]]; BE.bm.faces.new(vs)
BE.paint(vs, H('#58b8c0'), .03)

# ------------------------------------------------------------------ 2. mangroves Yarukiman, numéros, bulles [C]
verre = []; nb = 0; cnt = {}
for g in P.GROVES:
    n, gx, gy, r, q, lv = g; tx, ty = P.tronc(g)
    top = S.yarukiman(BT, tx, ty, P.ZH, n, rnd, h=14.0 + (n % 3) * 1.2)
    C.mark('DRAPEAU_grove_%d' % n, tx, ty + 2.2, P.ZH + 8.5)
    pts = S.bulles(None, tx, ty, P.ZH + .5, top + 3, 45, 5.5, rnd, .25, .7)
    verre += pts; S.bulles_3d(B3, pts[:10])

# ------------------------------------------------------------------ 3. monuments
g = P.grove(33); n, gx, gy, r, q, lv = g
S.grande_roue((B[1], BB[1]), gx + 2.5, gy + 1.0, P.ZH, 0, rnd)
S.montagnes_russes(B[1], gx + 1.0, gy + 2.0, P.ZH, rnd, 4.2)
S.sabao_dome(B[1], gx + 5.0, gy + 3.7, P.ZH, 1.6)
S.tour_chute(B[1], gx - 2.6, gy + 3.2, P.ZH)
g = P.grove(1); S.maison_ventes(B[1], g[1], g[2] + 1.3, P.ZH, math.pi / 2, rnd)
g = P.grove(66); S.base_marine(B[4], g[1], g[2], P.ZH, rnd)
g = P.grove(55)
for k in range(3):
    bx, by, bz, br = S.atelier_enduit((B[2], BB[2]), g[1] + 1.0 + k * 1.5, g[2] + 1.6, P.ZH, math.pi / 2, rnd)
    if k != 1: verre.append((bx, by, bz, br))                     # [C] bulle de résine autour d'une coque (2.5D)
for k in range(3):
    a = P.PORT_A + (k - 1) * .16; x, y = P.at_coast(a, 1.06); navire(B[2], x, y, a + 1.57, 3.0, rnd, mats=1 + k % 2)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.1), 0)

# ------------------------------------------------------------------ 4. ponts entre les racines [C]
for a, b in P.PONTS:
    ga, gb = P.grove(a), P.grove(b); ang = math.atan2(gb[2] - ga[2], gb[1] - ga[1])
    pa = (ga[1] + math.cos(ang) * ga[3] * .9, ga[2] + math.sin(ang) * ga[3] * .9); pb = (gb[1] - math.cos(ang) * gb[3] * .9, gb[2] - math.sin(ang) * gb[3] * .9)
    S.pont_planches(BR, pa, pb, P.ZH + .1)

# ------------------------------------------------------------------ 5. maisons, boutiques, tavernes, hôtels, ateliers, casernes
for b in P.batiments():
    x, y, lv, t = b['x'], b['y'], b['niveau'], b['type']; z = zg(x, y)
    if t == 'stand': S.stand(B[lv], x, y, z, b['ang'], rnd)
    elif t == 'taverne': S.taverne(B[lv], x, y, z, b['ang'], rnd)
    elif t == 'hotel': S.hotel((B[lv], BB[2] if lv < 4 else BB[4]), x, y, z, b['ang'], b['etages'], rnd)
    elif t == 'caserne': S.maison(B[lv], x, y, z, b['ang'], b['w'], b['d'], 2, rnd, 'caserne')
    else: S.maison(B[lv], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd, t)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for k in range(6):                                                                   # barques de la lagune [I]
    a = rnd.uniform(0, 2 * math.pi); x, y = P.at_coast(a, .7)
    if P.zone(x, y) == 'lagune': barque(B[1], x, y, -.05, a, 1.2)

# ------------------------------------------------------------------ 6. végétation, bulles de verre (2.5D seulement)
for x, y, s, kind, lv in P.arbres():
    (S.mangrove if kind == 'mangrove' else S.palmier)(BV, x, y, zg(x, y), s, rnd)
S.bulles_verre(DECOR, 'SB_bulles_verre', verre, CO.mat_bulle())

RI.finir('sabaody', list(B.values()) + list(BT) + list(BB.values()) + [BE, BV, BR, B3], 'SABAODY', nb, cnt, T0)
