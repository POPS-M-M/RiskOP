"""Zou — scène Blender détaillée (refonte du prototype dans la DA actuelle, 08/12/2026), kit rk_zou.py, plan zu_plan.py.
Canon [C] / [C?] / [I] : voir zu_plan.py et art/data/fiches/zou.json.
Exclus : personnages (Minks, Gardiens), inscriptions et emblèmes, navires identifiables, copie de tout décor officiel.
Usage : python3 build_zou.py → art/blender/islands/zou.blend   (puis export_island.py zou)
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, rk_lib as L, rk_ile as RI, rk_zou as Q
import zu_plan as P

T0 = time.time(); rnd = random.Random(1912)
M, LV, B = RI.scene('ZU'); H = C.hexc; DECOR = LV[1]; SOL = C.coll('RK_SOL')
BZ = L.Batch('ZU_zunesha', SOL, M['peint'], False)                    # corps facetté (ombrage plat)
BS = L.Batch('ZU_sol', SOL, M['peint'], False)                        # dessus du dos (sol peint)
BM = L.Batch('ZU_monuments', DECOR, M['peint'], False); BV = L.Batch('ZU_vegetation', DECOR, M['peint'], False)
BE = L.Batch('ZU_eau', DECOR, M['peint'], False); BX = L.Batch('ZU_escalier', DECOR, M['peint'], False)
zg = P.height


def couleur(x, y, h, z_, f):
    n = .5 + .5 * math.sin(x * 1.1 + y * .7) * math.cos(y * .9 - x * .4)
    if z_ == 'muraille': return C.mix(H('#b4aa94'), H('#a09884'), n)
    if z_ in ('kurau', 'porte'):
        if P.aqueduc_d(x, y) < .8: return H('#c8d4d8')
        return C.mix(H('#d4c8aa'), H('#c4b898'), n)
    if z_ == 'gardiens': return C.mix(H('#d8c48e'), H('#c8b47e'), n)
    if z_ == 'marais': return C.mix(H('#4a5a3a'), H('#3a4a30'), n)
    if z_ == 'baleine': return C.mix(H('#4a8a3e'), H('#3e7a36'), n)
    if z_ == 'foret_droite': return C.mix(H('#4a8a40'), H('#3a7a3a'), n)
    if z_ == 'foret_baleine': return C.mix(H('#5a9a44'), H('#4a8a3e'), n)
    return C.mix(H('#6aa64c'), H('#5a9644'), n)


# ------------------------------------------------------------------ Zunesha [C]
Q.dos(BS, P, couleur)
Q.flancs(BZ, P)
for x, y in P.PATTES: Q.patte(BZ, x, y, P.VENTRE + 1.6, P.R_PATTE)
Q.tete(BZ, P)
for s in (-1, 1): Q.oreille(BZ, s, P)
Q.queue(BZ, P)

# ------------------------------------------------------------------ muraille, Porte d'entrée et tours de guet [C]
ao = math.atan2((P.PORTE[1] - P.DOS[1]) / P.DOS[3], (P.PORTE[0] - P.DOS[0]) / P.DOS[2])
Q.muraille(BM, P, [ao]); Q.porte(BM, P); C.mark('DRAPEAU_porte', P.PORTE[0] + 4, P.PORTE[1] + .6, zg(*P.PORTE) + 9)
for a in (.9, 2.25, -.9, -2.25):                                                   # tours d'angle de la muraille [I]
    x, y = P.DOS[0] + math.cos(a) * P.DOS[2] * .955, P.DOS[1] + math.sin(a) * P.DOS[3] * .955
    Q.tour_guet(B[2] if a > 0 else B[3], x, y, zg(x, y), 3.2, .85)

# ------------------------------------------------------------------ la Baleine et sa forêt [C], quartier des Gardiens
bx, by = P.BALEINE; top = Q.baleine(BM, BV, bx, by, zg(bx, by), rnd); C.mark('DRAPEAU_baleine', bx, by, top[2] + 7)

# ------------------------------------------------------------------ Kurau : place, bassin, aqueducs [C]
kx, ky, kr = P.KURAU; Q.fontaine(BM, BE, kx, ky, zg(kx, ky))
for k, pts in enumerate(P.AQUEDUCS): Q.aqueduc(BM if k == 0 else B[k + 1], BE if k == 0 else B[k + 1], RI.dense(pts, 1.6) if False else pts, zg)

# ------------------------------------------------------------------ marais [C] : mares sombres, roseaux
mx, my, mr = P.MARAIS
for k in range(9):
    a = k / 9 * 2 * math.pi + .3; d = mr * (.25 + .45 * (k % 3) / 2); x, y = mx + math.cos(a) * d, my + math.sin(a) * d
    if math.hypot(x - P.BADGE3D[0], y - P.BADGE3D[1]) < 3: continue
    RI.disque(BE, x, y, 1.0 + .5 * (k % 2), zg(x, y) + .06, Q.EAU_M, 10, .7 + .3 * (k % 3) / 2)
    Q.roseaux(BV, x + 1.2, y, zg(x + 1.2, y), rnd)

# ------------------------------------------------------------------ maisons
nb = 0; cnt = {}
for b in P.batiments():
    x, y = b['x'], b['y']; z = zg(x, y)
    if b['type'] == 'hutte': Q.hutte(B[b['niveau']], x, y, z, .55 * max(b['w'], b['d']), rnd)
    else: Q.maison_roc(B[b['niveau']], x, y, z, b['ang'], b['w'], b['d'], b['etages'], rnd)
    nb += 1; cnt[b['type']] = cnt.get(b['type'], 0) + 1
for x, y, s, kind, lv in P.arbres(): (Q.saule if kind == 'saule' else Q.arbre_boule)(BV, x, y, zg(x, y), s, rnd)

# ------------------------------------------------------------------ montée par la patte avant droite [C? ; forme I], ponton
lx, ly = P.PATTES[0]; Q.escalier_patte(BX, lx, ly, P.R_PATTE, .3, P.VENTRE + 1.2)
Q.echelle_flanc(BX, P, math.atan2((ly + 1.5 - P.DOS[1]) / P.DOS[3], (lx - 3.0 - P.DOS[0]) / P.DOS[2]))
pa = P.K.isl.get('ponton') or 1.95; dx, dy = math.cos(pa), math.sin(pa); px, py = lx + dx * 6.4, ly + dy * 6.4
from rk_port import Frame, box
for k in range(8):
    F = Frame(px + dx * k * 1.5, py + dy * k * 1.5, 0, pa); box(BX, F, -1.2, 1.2, -.8, .8, .1, .4, Q.BOIS if k % 2 else Q.BOIS2, .04)
    if k % 2 == 0:
        for sg in (-1, 1): box(BX, F, sg * 1.1 - .15, sg * 1.1 + .15, -.15, .15, -1.6, .9, Q.BOIS2, .02)
C.mark('PONTON', px + dx * 12, py + dy * 12, 0); C.mark('DRAPEAU_ponton', px + dx * 12.5, py + dy * 12.5, 2.6)

RI.finir('zou', list(B.values()) + [BZ, BS, BM, BV, BE, BX], 'ZOU', nb, cnt, T0)
