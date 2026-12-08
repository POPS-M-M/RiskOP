"""RISK OP — images du mode 2.5D (l1, l2, l3, calques de ville 2–4) refaites en « style animé » DANS le Blender ouvert de
l'utilisateur, avec sa bibliothèque (toon_lib.py : RO_Toon, détails PBR, ciel toon) et un trait d'encre Freestyle plus marqué.
Même cadrage que export_island.py (copie cisaillée de la scène, caméra orthographique, cadres lus dans le manifeste : le jeu
place les images exactement comme avant) ; seuls les matériaux, le moteur (EEVEE) et le trait changent. Les glTF, hauteurs et
repères ne sont pas touchés.
Enchaînement par minuterie, rendus dans la fenêtre de rendu, reprenable (art/out/<slug>/toon/T25_FINI) ; journal art/out/toon25.log.
Usage dans Blender : import toon_25d as T5; T5.lancer([...]) ; T5.arreter()."""
import os, sys, json, time, traceback, importlib
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import site
try:
    if site.getusersitepackages() not in sys.path: sys.path.append(site.getusersitepackages())   # Pillow installé --user
except Exception: pass
ART = os.path.abspath(os.path.join(HERE, '..'))
LOG = os.path.join(ART, 'out', 'toon25.log')
G = {'file': [], 'etape': 'arret', 'slug': None, 'stop': False, 'jobs': [], 'fait': {}, 't': 0}
TRAIT = {'l1': .9, 'l2': 1.1, 'l3': 1.4, 'ville': 1.4}
VEG = ('veget', 'arbre', 'foret', 'palm', 'jungle', 'tournesol', 'fleur', 'sapin', 'cactus', 'bambou', 'herbe')


def log(*a):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')


def _bulle():
    m = bpy.data.materials.get('T5_Bulle') or bpy.data.materials.new('T5_Bulle'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (.80, .96, 1.0, 1)
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .14
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    return m


def preparer(slug):
    import ultra_sol_gui as GUI, rk_common as C, toon_lib as TL
    importlib.reload(TL)
    sc = bpy.context.scene
    man = json.load(open(os.path.join(ART, 'out', slug, 'manifest.json'), encoding='utf-8'))
    cols = {n: [o for o in C.coll(n).all_objects if o.type == 'MESH'] for n in ['RK_SOL', 'RK_DECOR', 'RK_VILLE_2', 'RK_VILLE_3', 'RK_VILLE_4']}
    allo = cols['RK_SOL'] + cols['RK_DECOR'] + cols['RK_VILLE_2'] + cols['RK_VILLE_3'] + cols['RK_VILLE_4']
    SEUL25 = {o.name for o in allo if o.get('rk_25d_seul')}
    sol = {o.name for o in cols['RK_SOL']}
    for n in ['RK_SOL', 'RK_DECOR', 'RK_VILLE_2', 'RK_VILLE_3', 'RK_VILLE_4', 'RK_REPERES']: C.coll(n).hide_render = True
    rc, copies = C.sheared_copy(allo, 'RK_RENDU25D')
    lvl = {}
    for o in allo:
        lv = 1
        for k in (2, 3, 4):
            if o in cols['RK_VILLE_%d' % k]: lv = k
        lvl[o.name + '_25d'] = lv
    TL.charger(); MS, MB, MV, MG = TL.mat_sol(), TL.mat_bati(ombre=(.76, .70, .90)), TL.mat_veg(ombre=(.68, .76, .90)), _bulle()   # ombres plus claires : en 2.5D les petits objets virent sinon au sombre
    for c in copies:
        n = c.name[:-4]; nl = n.lower()
        m = MS if (n in sol or nl.endswith('_sol')) else MG if ('bulle' in nl and 'anneau' not in nl) else MV if any(k in nl for k in VEG) else MB
        c.data.materials.clear(); c.data.materials.append(m)
        for p in c.data.polygons: p.material_index = 0
        if m is MS: c.data.shade_smooth()
    C.light_rig(sheared=True); s = bpy.data.lights['RK_Soleil']; s.energy = 3.4; s.angle = .02
    C.render_settings()
    sc.render.engine = 'BLENDER_EEVEE'
    try: sc.eevee.taa_render_samples = 32
    except Exception: pass
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0
    w = bpy.data.worlds.get('RO_Ciel_Toon')
    if w: sc.world = w
    ls = sc.view_layers[0].freestyle_settings.linesets[0].linestyle; ls.color = (.10, .065, .09); ls.alpha = .8
    G.update(sc=sc, man=man, copies=copies, lvl=lvl, SEUL25=SEUL25)
    jobs = [('l1', None), ('l2', None), ('l3', None)] + [('ville%d' % k, k) for k in (2, 3, 4) if str(k) in man.get('ville25d', {})]
    return jobs


def _niveau(only):
    for c in G['copies']:
        lv = G['lvl'].get(c.name, 1)
        if only is None: c.hide_render = lv != 1; c.is_holdout = False
        else: c.hide_render = c.name[:-4] in G['SEUL25']; c.is_holdout = lv != only


def regler(slug, job):
    import rk_common as C
    man = G['man']; nom, k = job; ref = man['images25d']['l3' if k else nom]
    fr = {'ext': man['cadre']['ext'], 'zmax': man['cadre']['zmax'], 'K': ref['K'], 'Wc': ref['Wc'], 'Hc': ref['Hc']}
    C.camera_25d(fr); _niveau(k)
    sc = bpy.context.scene; sc.render.line_thickness = TRAIT['ville' if k else nom]
    sc.render.filepath = os.path.join(ART, 'out', slug, 'toon', nom + '.png')


def finir(slug):
    import rk_common as C
    out = os.path.join(ART, 'out', slug); tdir = os.path.join(out, 'toon'); man = json.load(open(os.path.join(out, 'manifest.json'), encoding='utf-8'))
    items = [(n, man['images25d'][n]) for n in ('l1', 'l2', 'l3')] + [('ville' + k, v) for k, v in man.get('ville25d', {}).items()]
    q = 86
    while True:
        for n, v in items: v['octets'] = C.png_to_webp(os.path.join(tdir, n + '.png'), os.path.join(out, v['fichier']), q)
        if sum(v['octets'] for _, v in items) <= 295000 or q <= 70: break
        q -= 4
    for n, v in items: v['rendu_s'] = round(G['fait'].get(n, 0), 1)
    man['images25d_style'] = {'moteur': 'EEVEE, style animé (toon_lib.py + trait Freestyle), toon_25d.py', 'webp_q': q, 'date': time.strftime('%Y-%m-%d %H:%M')}
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return q, sum(v['octets'] for _, v in items)


def _pas():
    import toon_gui as TG
    try:
        if G['stop']: G['etape'] = 'arret'; log('ARRÊT'); return None
        e = G['etape']
        if e == 'suivante':
            while G['file'] and os.path.exists(os.path.join(ART, 'out', G['file'][0], 'toon', 'T25_FINI')): G['file'].pop(0)
            if not G['file']: G['etape'] = 'fini'; log('TOUT FINI'); return None
            G['slug'] = G['file'][0]; G['t'] = time.time(); G['fait'] = {}; G['etape'] = 'chargement'; return .3
        if e == 'chargement':   # chargement seul : la scène est évaluée par l'interface avant la copie cisaillée (plantages sinon sur certaines îles)
            import ultra_sol_gui as GUI
            GUI._ouvrir(GUI._blend(G['slug'])); log('chargée', G['slug']); G['etape'] = 'preparation'; return 1.5
        if e == 'preparation':
            os.makedirs(os.path.join(ART, 'out', G['slug'], 'toon'), exist_ok=True)
            G['jobs'] = preparer(G['slug']); log('préparée', G['slug'], [j[0] for j in G['jobs']]); G['etape'] = 'rendu'; return .5
        if e == 'rendu':
            if not G['jobs']:
                q, tot = finir(G['slug'])
                open(os.path.join(ART, 'out', G['slug'], 'toon', 'T25_FINI'), 'w').write('ok')
                log('OK', G['slug'], 'webp q', q, tot, 'o', 'total %.0f s' % (time.time() - G['t'])); G['file'].pop(0); G['etape'] = 'suivante'; return .5
            regler(G['slug'], G['jobs'][0]); TG.rendre(); G['etape'] = 'attente'; return 1.0
        if e == 'attente':
            if TG.G['rendu'] == 'en cours': return .5
            if TG.G['rendu'] == 'annule': G['etape'] = 'arret'; log('rendu annulé'); return None
            nom = G['jobs'].pop(0)[0]; G['fait'][nom] = time.time() - TG.G['t_r']
            bpy.data.images['Render Result'].save_render(bpy.context.scene.render.filepath, scene=bpy.context.scene)
            G['etape'] = 'rendu'; return .2
    except Exception as ex:
        log('ERREUR', G['slug'], ex, traceback.format_exc()[-1500:])
        if G['file']: G['file'].pop(0)
        G['etape'] = 'suivante'; return 1.0
    return None


def lancer(slugs):
    G.update(file=list(slugs), etape='suivante', stop=False); log('DÉBUT', len(slugs), 'îles')
    if not bpy.app.timers.is_registered(_pas): bpy.app.timers.register(_pas, first_interval=.5, persistent=True)


def arreter(): G['stop'] = True
