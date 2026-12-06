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
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.0   # même espace que le jeu
c = bpy.data.collections.get('UL_MER')
if c: c.hide_render = True
# le ciel garde son éclairage d'ambiance mais l'image doit rester claire comme les couleurs du jeu (pas de brume, pas de vignettage)
cam = bpy.data.cameras.new('UL_CamSol'); cam.type = 'ORTHO'; cam.ortho_scale = 2 * ext; cam.clip_start = 1; cam.clip_end = 2000
co = bpy.data.objects.new('UL_CamSol', cam); sc.collection.objects.link(co); co.location = (0, 0, 800); co.rotation_euler = (0, 0, 0); sc.camera = co
png = os.path.join(out, 'sol_ultra.png'); sc.render.filepath = png
t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
from PIL import Image
im = Image.open(png); webp = os.path.join(out, 'sol_ultra.webp'); im.save(webp, 'WEBP', quality=Q, method=6, alpha_quality=60)
man['ultra'] = {'sol': {'fichier': 'sol_ultra.webp', 'ext': ext, 'px': PX, 'octets': os.path.getsize(webp), 'rendu_s': round(dt, 1),
                        'echantillons': S, 'note': 'vue de dessus Cycles de la scène Ultra (sans mer) ; ligne 0 = nord (y jeu = -ext)'}}
json.dump(man, open(man_p, 'w', encoding='utf-8'), ensure_ascii=False)
print('SOL ULTRA', slug, PX, 'px', round(dt), 's', os.path.getsize(webp), 'octets →', webp)
