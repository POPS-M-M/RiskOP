"""Nouveau Marineford — scène Blender détaillée (île 20), kit rk_g1.py (+ bulles de rk_sabaody / rk_corail), plan nm_plan.py.
Canon [C] / [C?] / [I] : voir nm_plan.py et art/data/fiches/nouveau_marineford.json.
Exclus : personnages, emblème et inscriptions de la Marine, navires identifiables, copie de tout décor officiel.
Usage : python3 build_nouveau_marineford.py → art/blender/islands/nouveau_marineford.blend   (puis export_island.py nouveau_marineford)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_g1 as Q, rk_sabaody as SB, rk_corail as CO
import nm_plan as P

T0 = time.time(); rnd = random.Random(2020)
M, LV, B = RI.scene('NM'); H = C.hexc; DECOR = LV[1]
BF = L.Batch('NM_forteresse', DECOR, M['peint']); BV = L.Batch('NM_vegetation', DECOR, M['peint']); BR = L.Batch('NM_routes', DECOR, M['peint'], False)
B3 = L.Batch('NM_anneaux_bulles', DECOR, M['brillant'])
zg = P.height


def couleur(x, y, h, z_, q):
    if z_ in ('ville', 'lande') and P.route_d(x, y) < 1.0: return H('#ece6d6')
    if z_ in ('fort', 'glacis'): return C.mix(H('#9cb07a'), H('#c8c4b8'), .7 if z_ == 'fort' else .2)
    if z_ == 'ville': return C.mix(H('#d0cec4'), H('#c4c2b8'), .5 + .5 * math.sin(x * 1.1 + y * .9))
    if z_ == 'manoeuvre': return C.mix(H('#d8c49a'), H('#ccb88e'), .5 + .5 * math.sin(x * 2 + y))
    if z_ == 'chantier': return H('#a89880')
    if z_ in ('port', 'quai_nord'): return H('#c8c4b8')
    if z_ == 'roche' or q > .9: return C.mix(H('#8a8680'), H('#a09a90'), .5 + .5 * math.sin(x * 2.3 + y * 1.7))
    return C.mix(H('#7aa05a'), H('#8aac64'), .5 + .5 * math.sin(x * .6 + y * .5))


RI.sol('NM_sol', P, couleur, 36.0)

# forteresse [C], arches [C], tour-pagode [C]
fx, fy = P.FORT; z0 = zg(fx, fy)
ztop = Q.forteresse(BF, fx, fy, z0, P.TIERS, rnd)
for s in (-1, 1): Q.arche(BF, fx, fy, zg(fx + s * 11.5, fy), fx + s * 11.5, fx + s * 5.4, ztop + 3.6, rnd)
top = Q.pagode(BF, fx, fy, ztop, rnd, 6, 4.6)
C.mark('DRAPEAU_qg', fx, fy, top + .3)
# bulles dans l'air [C]
pts = SB.bulles(None, fx, fy, z0 + 2, top + 6, 70, 16.0, rnd, .25, .7)
SB.bulles_verre(DECOR, 'NM_bulles_verre', pts, CO.mat_bulle()); SB.bulles_3d(B3, pts[:22])

# routes [I]
yp = P.at_coast(P.PORT_A, .86)[1]
RI.ruban(BR, [(0, y) for y in [-9 + i * .5 for i in range(int((yp + 9) / .5))]], 2.0, .08, H('#ece6d6'), zg)
RI.ruban(BR, [(math.cos(a) * 14.5, 6 + math.sin(a) * 14.5) for a in [math.radians(-15 + k * 2.1) for k in range(101)]], 1.6, .07, H('#ece6d6'), zg)

# champ de manœuvre [I] : piste, mâts
mx, my, mr = P.MANOEUVRE
RI.ruban(BR, [(mx + math.cos(a) * (mr - .6), my + math.sin(a) * (mr - .6)) for a in [k / 60 * 2 * math.pi for k in range(61)]], .7, .06, H('#b8a47a'), zg)
for k in range(4):
    a = k / 4 * 2 * math.pi + .4; vs = C.bm_cyl(B[1].bm, C.g2b(mx + math.cos(a) * 1.5, my + math.sin(a) * 1.5, zg(mx, my)), C.g2b(mx + math.cos(a) * 1.5, my + math.sin(a) * 1.5, zg(mx, my) + 2.4), .05, .04, 5); B[1].paint(vs, H('#c8c8c8'), .02)

# casernes, blocs, entrepôts [I]
nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y); t = b['type']
    if t == 'caserne': Q.caserne(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    elif t == 'bloc': Q.bloc(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    else: Q.entrepot(B[b['niveau']], x, y, z, b['ang'], rnd)
    nb += 1; cnt[t] = cnt.get(t, 0) + 1

# ports [I] : quais et navires génériques
for kk in (-2, -1, 0, 1, 2):
    a = P.PORT_A + kk * .12; x, y = P.at_coast(a, .93); Q.quai(B[1], x, y, a, 4.0)
for kk in (-1, 1):
    a = P.PORT_A + kk * .06; x, y = P.at_coast(a, 1.12); Q.cuirasse(B[1], x, y, a, 5.5, rnd)
for kk in (-1, 0, 1):
    a = P.ENTREE_A + kk * .12; x, y = P.at_coast(a, .95); Q.quai(B[1], x, y, a, 3.0)
C.mark('PONTON', *P.at_coast(P.PORT_A, 1.12), 0)

# chantier naval (niveau 4) [I]
cx, cy = P.CHANTIER
for k in range(3):
    from rk_port import coque, grue
    coque(B[4], cx - 1.6 + k * 1.6, cy, zg(cx, cy) + .6, -math.pi / 2 + .0, 4.0, 1.2, .9, .55 + .2 * k, H('#e0ded8'))
grue(B[4], cx + 2.6, cy - 2.0, zg(cx, cy), math.pi, 6.0, 3.0, H('#3a62a8'))

for x, y, s, kind, lv in P.arbres(): (Q.pin if kind == 'pin' else Q.arbre_rond)(BV, x, y, zg(x, y), s, rnd)
RI.finir('nouveau_marineford', list(B.values()) + [BF, BV, BR, B3], 'NOUVEAU MARINEFORD', nb, cnt, T0)
