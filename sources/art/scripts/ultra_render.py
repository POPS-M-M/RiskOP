"""Rendus de présentation « Ultra » d'une île (Cycles) depuis art/blender/islands_ultra/<slug>_ultra.blend.
Usage : python3.11 ultra_render.py <slug> [rapide] [s=<échantillons>] [w=<largeur>] [vues…]
Sortie : art/out/<slug>/ultra/ultra_<vue>.png (brut Cycles) et ultra_<vue>.jpg (étalonné) ; $RK_OUT pour un autre dossier.
Les vues reprennent celles des planches validées (render_vues_ile.py) pour une comparaison avant / après au même cadrage,
plus des plans « cinéma » rasants propres à l'Ultra."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import rk_common as C, ultra_lib as U

args = [a for a in sys.argv[1:]]
slug = args[0]; rapide = 'rapide' in args
S = next((int(a[2:]) for a in args if a.startswith('s=')), 24 if rapide else 384)
Wd = next((int(a[2:]) for a in args if a.startswith('w=')), 800 if rapide else 1600)


from ultra_render_vues import vues


V = vues(slug)
bpy.ops.wm.open_mainfile(filepath=os.path.join(U.ULTRA_DIR, slug + '_ultra.blend'))
OUT = os.environ.get('RK_OUT') or os.path.join(C.ART, 'out', slug, 'ultra'); os.makedirs(OUT, exist_ok=True)
H_ = int(Wd * 10 / 16)
U.cycles_ultra(S, Wd, H_)
only = [a for a in args[1:] if a in V]
for nm, (tg, (az, el), dist, foc, fs) in V.items():
    if only and nm not in only: continue
    U.camera_view(tg, az, el, dist, foc, dof=fs > 0, fstop=fs or 8)
    png = os.path.join(OUT, 'ultra_%s.png' % nm); bpy.context.scene.render.filepath = png
    t = time.time(); bpy.ops.render.render(write_still=True)
    U.post(png, png[:-4] + '.jpg')
    print('VUE ULTRA', nm, '%.0f s' % (time.time() - t), png, flush=True)
