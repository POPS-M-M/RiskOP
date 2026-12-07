"""Royaume de Germa — scène Blender détaillée (île 37), plan gm_plan.py, kit rk_germa.py.
Canon [C] / [I] : voir gm_plan.py et art/data/fiches/royaume_de_germa.json.
Exclus : personnages, animaux identifiables (pas d'escargot visible), emblèmes, inscriptions, navires identifiables.
Usage : python3 build_royaume_de_germa.py → art/blender/islands/royaume_de_germa.blend
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_germa as GE, rk_g1 as G1
import gm_plan as P

T0 = time.time(); rnd = random.Random(3737)
M, LV, B = RI.scene('GM'); H = C.hexc; DECOR = LV[1]
BS = L.Batch('GM_plateformes', DECOR, M['peint'], False); BV = L.Batch('GM_vegetation', DECOR, M['peint']); BP = L.Batch('GM_passerelles', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ == 'interstice': return H('#3a4a52')
    if z_ == 'chateau': return C.mix(H('#b8a68c'), H('#a8967c'), .5 + .5 * math.sin(x * 2.2) * math.cos(y * 2.2))
    if z_ == 'labo': return C.mix(H('#9aa4ac'), H('#8a949c'), .5 + .5 * math.sin(x * 3 + y * 3))
    return C.mix(H('#a89480'), H('#9a8670'), .5 + .5 * math.sin(x * 2.5) * math.cos(y * 2.5))   # pavés de brique et planches [I]


RI.sol('GM_sol', P, couleur, 36.0)
for k, (cx, cy) in enumerate(P.CELLS): GE.plateforme(BS, cx, cy, P.RP, P.ZP, rnd)
GE.plateforme(BS, P.CHATEAU[0], P.CHATEAU[1], P.CHATEAU[2], P.ZP, rnd)
top = GE.chateau(B[4], P.CHATEAU[0], P.CHATEAU[1], P.ZP, P.CHATEAU[2], rnd)
for a, b in P.passerelles(): GE.passerelle(BP, a, b, P.ZP)
for k, (cx, cy) in enumerate(P.CELLS):
    if P.role(k) == 'mats': GE.mat_abaisse(B[3], cx - .2, cy - 2.2, P.ZP, rnd.choice((0, math.pi / 2)), rnd)
C.mark('PONTON', *P.at_coast(math.radians(120), 1.05), 0); C.mark('DRAPEAU_chateau', P.CHATEAU[0], P.CHATEAU[1], top + .5)

nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = P.ZP; t = b['type']; lv = B[b['niveau']]
    if t == 'maison': GE.maison(lv, x, y, z, b['ang'], b['w'], b['d'], rnd, b['etages'])
    elif t == 'labo': GE.labo(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    else: GE.caserne(lv, x, y, z, b['ang'], b['w'], b['d'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1
for x, y, s, kind, lv in P.arbres():
    vs = C.bm_cyl(BV.bm, C.g2b(x, y, P.ZP - .05), C.g2b(x, y, P.ZP + .3), .25, .22, 8); BV.paint(vs, GE.BRIQUE[2], .03)
    G1.arbre_rond(BV, x, y, P.ZP + .3, s, rnd)
RI.finir('royaume_de_germa', list(B.values()) + [BS, BV, BP], 'ROYAUME DE GERMA', nb, cnt, T0)
