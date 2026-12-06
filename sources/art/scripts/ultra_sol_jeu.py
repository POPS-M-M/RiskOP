"""Texture « sol Ultra » pour le monde 3D du jeu : vue de dessus orthographique de la scène Ultra (sans la mer), éclairée par le
soleil du jeu, rendue par Cycles. Le jeu la projette sur les faces tournées vers le haut de l'île (sol, toits, terrasses) à la place
des couleurs de sommets : on y retrouve le grain du sable, les ondulations, les strates, les cailloux, l'herbe, les ombres
de contact et l'occlusion calculées par Cycles. Les murs gardent l'éclairage du jeu.
Cadre : carré de côté 2·ext centré sur l'île (ext = cadre du manifeste) ; ligne 0 de l'image = nord (y jeu = −ext).
Usage : python3.11 ultra_sol_jeu.py <slug> [px=4096] [s=128] [q=84] → art/out/<slug>/sol_ultra.webp (+ entrée « ultra » du manifeste)
"""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, ultra_lib as U

args = sys.argv[1:]; slug = args[0]
PX = next((int(a[3:]) for a in args if a.startswith('px=')), 4096)
S = next((int(a[2:]) for a in args if a.startswith('s=')), 128)
Q = next((int(a[2:]) for a in args if a.startswith('q=')), 84)
out = os.path.join(C.ART, 'out', slug); man_p = os.path.join(out, 'manifest.json')
man = json.load(open(man_p, encoding='utf-8')); ext = man['cadre']['ext']
bpy.ops.wm.open_mainfile(filepath=os.path.join(U.ULTRA_DIR, slug + '_ultra.blend'))
sc = U.cycles_ultra(S, PX, PX, transparent=True)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -.35   # même espace que le jeu ; -0,35 IL : sable au niveau du rendu standard (mesuré)
c = bpy.data.collections.get('UL_MER')
if c: c.hide_render = True
# SOL SEUL : le jeu choisit le niveau de ville en cours de partie ; une image qui contiendrait les maisons des niveaux 2 à 4
# les « peindrait » au sol au niveau 1. Les constructions des niveaux 2 à 4 sont donc retirées ; celles du niveau 1 (RK_DECOR :
# monuments, palmiers, maisons de départ) restent pour l'ombre qu'elles portent au sol, mais invisibles de la caméra.
for n in ('RK_VILLE_2', 'RK_VILLE_3', 'RK_VILLE_4'):
    if bpy.data.collections.get(n): bpy.data.collections[n].hide_render = True
for o in C.coll('RK_DECOR').all_objects: o.visible_camera = False
# hauteur du sol du jeu (maillage AR_sol = glTF) sous chaque pixel → canal alpha : le jeu n'applique la texture qu'aux faces
# situées à cette hauteur (le sol), jamais aux toits, terrasses ou ponts au-dessus.
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
sol_src = next(o for o in C.coll('RK_SOL').all_objects if o.type == 'MESH' and not o.name.startswith('UL_'))
mw = sol_src.matrix_world; me_ = sol_src.data                     # (objet masqué au rendu Ultra : arbre construit depuis le maillage)
bvh = BVHTree.FromPolygons([mw @ v.co for v in me_.vertices], [tuple(p.vertices) for p in me_.polygons])
HZ = np.full((PX, PX), -3.0, np.float32); px_u = 2 * ext / PX; t0h = time.time()
for j in range(PX):
    yb = ext - (j + .5) * px_u                                   # ligne j (du haut) : Blender Y = +ext → y jeu = −ext
    for i in range(PX):
        hit = bvh.ray_cast(Vector((-ext + (i + .5) * px_u, yb, 500.0)), Vector((0, 0, -1)))
        if hit[0] is not None: HZ[j, i] = hit[0].z
Z0, Z1 = float(HZ.min()), float(HZ.max()) + .01
print('hauteurs du sol : %.2f → %.2f, %.0f s' % (Z0, Z1, time.time() - t0h))
# le ciel garde son éclairage d'ambiance mais l'image doit rester claire comme les couleurs du jeu (pas de brume, pas de vignettage)
cam = bpy.data.cameras.new('UL_CamSol'); cam.type = 'ORTHO'; cam.ortho_scale = 2 * ext; cam.clip_start = 1; cam.clip_end = 2000
co = bpy.data.objects.new('UL_CamSol', cam); sc.collection.objects.link(co); co.location = (0, 0, 800); co.rotation_euler = (0, 0, 0); sc.camera = co
png = os.path.join(out, 'sol_ultra.png'); sc.render.filepath = png
t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
from PIL import Image
im = Image.open(png).convert('RGBA'); a = np.asarray(im).copy()
a[..., 3] = np.clip(np.round((HZ - Z0) / (Z1 - Z0) * 255), 0, 255).astype(np.uint8)     # alpha = hauteur du sol (8 bits)
im = Image.fromarray(a, 'RGBA'); webp = os.path.join(out, 'sol_ultra.webp')
im.save(webp, 'WEBP', quality=Q, method=6, alpha_quality=100, exact=True)
man['ultra'] = {'sol': {'fichier': 'sol_ultra.webp', 'ext': ext, 'px': PX, 'h': [round(Z0, 4), round(Z1, 4)], 'octets': os.path.getsize(webp), 'rendu_s': round(dt, 1),
                        'echantillons': S, 'note': 'RVB : vue de dessus Cycles du sol Ultra (sans mer ni constructions) ; A : hauteur du sol entre h[0] et h[1] ; ligne 0 = nord (y jeu = -ext)'}}
json.dump(man, open(man_p, 'w', encoding='utf-8'), ensure_ascii=False)
print('SOL ULTRA', slug, PX, 'px', round(dt), 's', os.path.getsize(webp), 'octets →', webp)
