"""Enies Lobby — scène Blender détaillée (île 21), kit rk_justice.py, plan el_plan.py.
Canon [C] / [C?] / [I] : voir el_plan.py et art/data/fiches/enies_lobby.json.
Exclus : personnages, emblèmes et inscriptions, navires et train identifiables, copie de tout décor officiel.
Usage : python3 build_enies_lobby.py → art/blender/islands/enies_lobby.blend   (puis export_island.py enies_lobby)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_justice as Q
import el_plan as P

T0 = time.time(); rnd = random.Random(2121)
M, LV, B = RI.scene('EL'); H = C.hexc; DECOR = LV[1]
BM = L.Batch('EL_monuments', DECOR, M['peint']); BE = L.Batch('EL_cascade', DECOR, M['eau']); BF = L.Batch('EL_ecume', DECOR, M['peint'])
BR = L.Batch('EL_rues', DECOR, M['peint'], False); BV = L.Batch('EL_arbres', DECOR, M['peint']); BO = L.Batch('EL_ocean', DECOR, M['eau'], False)
zg = P.height
ss_ = lambda t: t * t * (3 - 2 * t)


def couleur(x, y, h, z_, q):
    if z_ == 'vide' or h < .3: return C.mix(H('#05070c'), H('#1a2630'), ss_(min(P.K.pol(x, y)[2] / P.TROU, 1) ** 6))
    if z_ == 'ville' and P.rue_d(x, y) < 1.0: return H('#e6d6ba')
    if z_ == 'ville': return C.mix(H('#c8a47c'), H('#b8946c'), .5 + .5 * math.sin(x * 1.3 + y))
    if z_ in ('justice', 'tribunal'): return C.mix(H('#ecebe4'), H('#dcdcd2'), (int(math.floor(x)) + int(math.floor(y))) % 2)
    if z_ in ('tour', 'pont'): return C.mix(H('#a89c8a'), H('#8a8070'), .5 + .5 * math.sin(x * 2))
    if z_ == 'ocean': return H('#7ac0d8')
    if h < 2.2: return C.mix(H('#5a544e'), H('#2a2622'), max(0, min(1, (2.2 - h) / 2.2)))     # falaises sous l'île
    return H('#8a8070')


RI.sol('EL_sol', P, couleur, 33.0)
# anneau d'océan (eau) au bord du trou
n = 120
for k in range(n):
    a0, a1 = k / n * 2 * math.pi, (k + 1) / n * 2 * math.pi
    q = [BO.bm.verts.new(C.g2b(*P.at_coast(a, kk), P.RIM_Z + .03)) for a, kk in ((a0, P.TROU), (a1, P.TROU), (a1, .97), (a0, .97))]
    if P.pont_ok(*P.at_coast((a0 + a1) / 2, (P.TROU + 1) / 2)): continue
    BO.bm.faces.new(q); BO.paint(q, H('#5ab4d4'), .03)
Q.cascade(BE, BF, None, P, rnd)

# rues [I]
RI.ruban(BR, [(0, y) for y in [P.JUSTICE[1] + 3 + i * .5 for i in range(int((P.PORTE_ILE[1] + 1 - P.JUSTICE[1] - 3) / .5))]], 2.0, .06, H('#e6d6ba'), zg)
RI.ruban(BR, [(x, 2.0) for x in [-12 + i * .5 for i in range(42)]], 1.8, .06, H('#e6d6ba'), zg)
RI.ruban(BR, [(0, y) for y in [P.PORTE_ILE[1] + i * .5 for i in range(int((P.GARE[1] - P.PORTE_ILE[1]) / .5))]], 2.4, .06, H('#c8bca4'), zg)

# monuments [C]
top = Q.palais_justice(BM, *P.JUSTICE, zg(*P.JUSTICE), rnd); C.mark('DRAPEAU_justice', P.JUSTICE[0], P.JUSTICE[1], zg(*P.JUSTICE) + top)
Q.tribunal(BM, *P.TRIBUNAL, zg(*P.TRIBUNAL), rnd)
Q.pont_levis(BM, (P.TRIBUNAL[0] + 3.5, P.TRIBUNAL[1] - 1.6), (P.TOUR[0] - 2.2, P.TOUR[1] + .2), 2.9)
Q.tour_justice(BM, *P.TOUR, zg(*P.TOUR), rnd)
Q.porte(BM, *P.PORTE, zg(*P.PORTE), math.pi / 2, 6.6, 4.2, rnd)
Q.porte(BM, *P.PORTE_ILE, zg(*P.PORTE_ILE), math.pi / 2, 5.0, 3.4, rnd, H('#c0a888'))
Q.gare(B[1], *P.GARE, zg(*P.GARE), math.pi / 2, rnd)
pj = P.PORTES_J; Q.portes_justice(B[4], pj[0], pj[1], 0, math.atan2(pj[1], pj[0]), rnd)
C.mark('PONTON', *P.at_coast(math.pi / 2, 1.08), 0)

# ville d'argile [C]
nb = 0; cnt = {}
for b in P.batiments():
    Q.argile(B[b['niveau']], b['x'], b['y'], zg(b['x'], b['y']), b['ang'], b['w'], b['d'], b['etages'], rnd); nb += 1; cnt['argile'] = cnt.get('argile', 0) + 1
for x, y, s, k, lv in P.arbres():
    vs = C.bm_cyl(BV.bm, C.g2b(x, y, zg(x, y)), C.g2b(x, y, zg(x, y) + .5), .06, .05, 5); BV.paint(vs, H('#6a4a34'), .03)
    vs = C.bm_uvsphere(BV.bm, C.g2b(x, y, zg(x, y) + .9), .4, 8, 5, (1, 1, 1.2)); BV.paint(vs, H('#3f7a46'), .04)

RI.finir('enies_lobby', list(B.values()) + [BM, BE, BF, BR, BV, BO], 'ENIES LOBBY', nb, cnt, T0)
