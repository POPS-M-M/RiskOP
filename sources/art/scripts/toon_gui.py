"""RISK OP — rendu « style animé » des îles DANS le Blender ouvert de l'utilisateur (sous ses yeux) avec sa bibliothèque
(toon_lib.py). Pour chaque île : scène Ultra (ultra_ile.py, sans découper le sol sous l'eau), matériaux animés, puis
1) sol du jeu vu de dessus (EEVEE) → art/out/<slug>/sol_ultra.webp + manifeste (remplace le sol Cycles),
2) vue générale → art/out/<slug>/toon/vue_generale.png.
Enchaînement par minuterie, reprenable (art/out/<slug>/toon/TOON_FINI) ; journal art/out/toon.log ; état art/out/toon_etat.json.
Usage dans Blender : import toon_gui as TG; TG.lancer([...]) ; TG.arreter()."""
import os, sys, json, time, traceback, importlib
import bpy
from bpy.app.handlers import persistent
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
ART = os.path.abspath(os.path.join(HERE, '..'))
LOG = os.path.join(ART, 'out', 'toon.log'); ETAT = os.path.join(ART, 'out', 'toon_etat.json')
G = {'file': [], 'etape': 'arret', 'slug': None, 'rendu': None, 'stop': False, 'PX': 2048, 'V': None, 'ext': None, 'HZ': None,
     'vues': ['generale'], 'sol': True}


def log(*a):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')


def etat(**kw):
    d = {'etape': G['etape'], 'ile': G['slug'], 'reste': len(G['file']), 't': time.strftime('%H:%M:%S')}; d.update(kw)
    json.dump(d, open(ETAT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def preparer(slug):
    """scène Ultra de l'île chargée dans le fichier ouvert, sol gardé entier (plus de bord en marches), matériaux animés"""
    import ultra_sol_gui as GUI, toon_lib as TL
    importlib.reload(TL)
    GUI._blend(slug)
    p = os.path.join(HERE, 'ultra_ile.py'); src = open(p, encoding='utf-8').read().replace('bpy.ops.wm.open_mainfile(filepath=', '_ouvrir(filepath=')
    k = "bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world @ v.co).z < -.06 and not interieur(o.matrix_world @ v.co)], context='VERTS')"
    src = src.replace(k, 'pass')
    a0 = sys.argv; sys.argv = [a0[0], '--', {'water_7': 'water7'}.get(slug, slug), '16', '__aucune_vue__']
    try: exec(compile(src, p, 'exec'), {'__file__': p, '__name__': 'ultra_ile_toon', '_ouvrir': GUI._ouvrir})
    finally: sys.argv = a0
    TL.appliquer()
    pth = os.path.join(HERE, 'render_vues_ile.py'); s2 = open(pth, encoding='utf-8').read()
    sys.argv = [a0[0], '--', slug]
    try:
        ns = {'__file__': pth}; exec(s2[:s2.index('\nV = vues(slug)')], ns)
        try: V = ns['vues'](slug)
        except Exception: V = {'generale': ((0, 0, 3), (100, 40), 130, 45)}
    finally: sys.argv = a0
    G['V'] = V
    return V


def regler_vue(nom, w=1600, h=1000):
    import ultra_lib as U
    sc = bpy.context.scene
    tg, ang, dist, foc = G['V'][nom]; U.camera_view(tg, ang[0], ang[1], dist, foc, dof=False)
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100; sc.render.film_transparent = False
    col = bpy.data.collections.get('UL_MER')
    if col: col.hide_render = False
    for nm in ('RK_VILLE_2', 'RK_VILLE_3', 'RK_VILLE_4'):   # la vue montre la ville au complet (le sol les cache)
        if bpy.data.collections.get(nm): bpy.data.collections[nm].hide_render = False
    sc.render.filepath = os.path.join(ART, 'out', G['slug'], 'toon', 'vue_%s.png' % nom)


def regler_sol(slug, PX=2048):
    """vue de dessus orthographique du sol seul (mêmes règles que ultra_sol_ile.scene_sol), en EEVEE ; ombres du décor gardées"""
    man = json.load(open(os.path.join(ART, 'out', slug, 'manifest.json'), encoding='utf-8')); ext = man['cadre']['ext']
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = PX; sc.render.resolution_percentage = 100; sc.render.film_transparent = True
    col = bpy.data.collections.get('UL_MER')
    if col: col.hide_render = True
    for n in ('RK_VILLE_2', 'RK_VILLE_3', 'RK_VILLE_4'):
        if bpy.data.collections.get(n): bpy.data.collections[n].hide_render = True
    if bpy.data.collections.get('RK_DECOR'):
        for o in bpy.data.collections['RK_DECOR'].all_objects: o.visible_camera = False
    # dômes et bulles de verre (Île des Hommes-Poissons, Sabaody…) : leur ombre noircissait tout le sol vu de dessus
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(k in o.name.lower() for k in ('bulle', 'verre')) and o.visible_shadow:
            o.visible_shadow = False; o['rk_ombre_coupee'] = 1
    cam = bpy.data.cameras.get('UL_CamSol') or bpy.data.cameras.new('UL_CamSol'); cam.type = 'ORTHO'; cam.ortho_scale = 2 * ext; cam.clip_start = 1; cam.clip_end = 2000
    co = bpy.data.objects.get('UL_CamSol') or bpy.data.objects.new('UL_CamSol', cam)
    if co.name not in sc.collection.objects: sc.collection.objects.link(co)
    co.location = (0, 0, 800); co.rotation_euler = (0, 0, 0); sc.camera = co
    sc.render.filepath = os.path.join(ART, 'out', slug, 'sol_ultra.png')
    return ext


def remettre_decor():
    if bpy.data.collections.get('RK_DECOR'):
        for o in bpy.data.collections['RK_DECOR'].all_objects: o.visible_camera = True
    for o in bpy.data.objects:
        if o.get('rk_ombre_coupee'): o.visible_shadow = True; del o['rk_ombre_coupee']


@persistent
def _fin(*_): G['rendu'] = 'fini'


@persistent
def _annule(*_): G['rendu'] = 'annule'


def rendre():
    for hl, f in ((bpy.app.handlers.render_complete, _fin), (bpy.app.handlers.render_cancel, _annule)):
        for h in list(hl):
            if getattr(h, '__name__', '') == f.__name__: hl.remove(h)
        hl.append(f)
    G['rendu'] = 'en cours'; G['t_r'] = time.time()
    bpy.context.preferences.view.render_display_type = 'WINDOW'
    w = bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=w, screen=w.screen):
        bpy.ops.render.render('INVOKE_DEFAULT')


def _montrer():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == 'VIEW_3D':
                sp = a.spaces.active; sp.shading.type = 'MATERIAL'
                try: sp.region_3d.view_perspective = 'CAMERA'
                except Exception: pass
                a.tag_redraw()


def _pas():
    import ultra_sol_ile as S
    try:
        if G['stop']: G['etape'] = 'arret'; etat(); log('ARRÊT'); return None
        e = G['etape']
        if e == 'suivante':
            while G['file'] and os.path.exists(os.path.join(ART, 'out', G['file'][0], 'toon', 'TOON_FINI')): G['file'].pop(0)
            if not G['file']: G['etape'] = 'fini'; etat(); log('TOUT FINI'); return None
            G['slug'] = G['file'][0]; G['t'] = time.time(); G['etape'] = 'preparation'; etat(); return .3
        if e == 'preparation':
            os.makedirs(os.path.join(ART, 'out', G['slug'], 'toon'), exist_ok=True)
            preparer(G['slug']); G['aFaire'] = list(G['vues']); _montrer()
            G['etape'] = 'sol' if G['sol'] else 'vue'; etat(); log('préparée', G['slug']); return .5
        if e == 'sol':
            G['ext'] = regler_sol(G['slug'], G['PX']); G['HZ'] = S.hauteurs(G['ext'], G['PX'])
            rendre(); G['etape'] = 'attente_sol'; etat(); return 1.0
        if e == 'attente_sol':
            if G['rendu'] == 'en cours': return 1.0
            if G['rendu'] == 'annule': G['etape'] = 'arret'; etat(erreur='rendu annulé'); return None
            slug = G['slug']; dt = time.time() - G['t_r']
            png = os.path.join(ART, 'out', slug, 'sol_ultra.png')
            bpy.data.images['Render Result'].save_render(png, scene=bpy.context.scene)
            S.finir(slug, G['ext'], G['HZ'], 0, G['PX'], 88, dt)
            mp = os.path.join(ART, 'out', slug, 'manifest.json'); m = json.load(open(mp, encoding='utf-8'))
            m['ultra']['sol']['moteur'] = 'EEVEE, style animé (toon_lib.py, bibliothèque RiskOP_Bibliotheque.blend)'
            m['ultra']['sol']['note'] = m['ultra']['sol']['note'].replace('vue de dessus Cycles', 'vue de dessus EEVEE en style animé')
            json.dump(m, open(mp, 'w', encoding='utf-8'), ensure_ascii=False)
            remettre_decor(); log('sol', slug, '%.1f s' % dt)
            G['etape'] = 'vue'; etat(); return .5
        if e == 'vue':
            if not G['aFaire']:
                open(os.path.join(ART, 'out', G['slug'], 'toon', 'TOON_FINI'), 'w').write('ok')
                log('OK', G['slug'], 'total %.0f s' % (time.time() - G['t'])); G['file'].pop(0); G['etape'] = 'suivante'; etat(); return .5
            nom = G['aFaire'][0]
            if nom not in G['V']: G['aFaire'].pop(0); return .1
            regler_vue(nom); rendre(); G['etape'] = 'attente_vue'; etat(vue=nom); return 1.0
        if e == 'attente_vue':
            if G['rendu'] == 'en cours': return 1.0
            if G['rendu'] == 'annule': G['etape'] = 'arret'; etat(erreur='rendu annulé'); return None
            nom = G['aFaire'].pop(0)
            bpy.data.images['Render Result'].save_render(bpy.context.scene.render.filepath, scene=bpy.context.scene)
            G['etape'] = 'vue'; return .3
    except Exception as ex:
        log('ERREUR', G['slug'], ex, traceback.format_exc()[-1500:]); etat(erreur=str(ex))
        if G['file']: G['file'].pop(0)
        G['etape'] = 'suivante'; return 1.0
    return None


def lancer(slugs, vues=('generale',), sol=True, px=2048):
    G.update(file=list(slugs), etape='suivante', stop=False, vues=list(vues), sol=sol, PX=px)
    log('DÉBUT', len(slugs), 'îles'); etat()
    if not bpy.app.timers.is_registered(_pas): bpy.app.timers.register(_pas, first_interval=.5, persistent=True)


def arreter(): G['stop'] = True
