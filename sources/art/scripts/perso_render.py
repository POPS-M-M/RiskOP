"""rendus de contrôle : face, trois-quarts, profil, dos (EEVEE, ombrage cel)
usage : python3.11 perso_render.py ace|garp <dossier_sortie>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import perso_lib as L

nom = sys.argv[-2]; out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
mod = __import__('perso_' + nom)
mod.construire()
L.stage()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, nom + '.blend'))
for v, az in (('face', 0), ('trois_quarts', -35), ('profil', -90), ('dos', 180)):
    L.camera('P_cam', az, 8, 7.2, (0, 0, 1.15), lens=85, w=600, h=800)
    L.render(os.path.join(out, '%s_%s.png' % (nom, v)))
