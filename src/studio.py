def camera(name,target,vector,width):
    cd=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,cd)
    rig.objects.link(cam)
    cam.location=Vector(target)+Vector(vector)
    cam.rotation_euler=(-Vector(vector)).to_track_quat('-Z','Y').to_euler()
    cd.type='ORTHO'
    cd.ortho_scale=width
    sc.camera=cam
    return cam
def daylight(name,origin,target,energy,size,color):
    ld=bpy.data.lights.new(name,'AREA')
    ld.energy=energy
    ld.shape='DISK'
    ld.size=size
    ld.color=color
    obj=bpy.data.objects.new(name,ld)
    rig.objects.link(obj)
    obj.location=origin
    obj.rotation_euler=(Vector(target)-Vector(origin)).to_track_quat('-Z','Y').to_euler()
    return obj
def sun():
    ld=bpy.data.lights.new('Soleil doux','SUN')
    ld.energy=1.38
    ld.color=(1,.855,.665)
    ld.angle=.16
    obj=bpy.data.objects.new('Soleil doux',ld)
    rig.objects.link(obj)
    obj.location=(8,-2,9)
    obj.rotation_euler=Vector((-4,4,-7)).to_track_quat('-Z','Y').to_euler()
    return obj
def scene_setup():
    sc.render.resolution_x=1700
    sc.render.resolution_y=1700
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.film_transparent=True
    sc.cycles.samples=48
    sc.cycles.max_bounces=6
    sc.cycles.transparent_max_bounces=24
    sc.cycles.use_denoising=True
    daylight('Fenêtres • rue',(3,-3,6.6),(3,3,1),480,5.1,(1,.91,.78))
    daylight('Fenêtres • jardin',(4.6,10,7),(4.5,4,.9),550,5.5,(.88,.94,1))
    daylight('Plafond ouvert',(2.5,3.8,11),(3.8,4,0),880,6.5,(1,.957,.889))
    sun()
    camera('Axonométrie',(3.56,3.68,2.1),(5,-9,16),12.8)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID'
            sp.shading.light='STUDIO'
            sp.shading.color_type='TEXTURE'
            sp.shading.show_cavity=True
            sp.shading.cavity_type='BOTH'
            sp.region_3d.view_distance=14.0
            sp.region_3d.view_location=(3.56,3.6,2.1)
            sp.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective='ORTHO'
def save_files():
    bpy.ops.file.pack_all()
    sc.render.filepath='//rendus/'
    for image in bpy.data.images:
        if image.packed_file:
            image.filepath_raw='//textures/'+image.name
            image.packed_files[0].filepath=image.filepath_raw
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Maison.blend'),compress=True,relative_remap=False)
    bpy.ops.export_scene.gltf(filepath=str(OUT/'Maison.glb'),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False,export_yup=True,export_extras=False,export_image_format='AUTO',export_materials='EXPORT',export_normals=True)
def slice_ob(ob,height):
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    result=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,height),plane_no=(0,0,1),dist=.00001,clear_outer=True)
    edges=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
    if edges:
        caps=bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces']
        if caps:
            m=len(ob.data.materials)
            ob.data.materials.append(mats['craie'][0])
            for f in caps:
                f.material_index=m
                if f.normal.z<0:f.normal_flip()
    bm.to_mesh(ob.data)
    bm.free()
def studio(l,preview=False,flip=False):
    for ob in list(coll[1-l].all_objects):ob.hide_render=True
    for ob in list(coll[l].all_objects):
        k=ob.name[2]
        name=ob.name[4:]
        if k=='L':ob.hide_render=True
        if k=='A':
            low=['rue','balcon','Façade','losanges','Entrée • côté banquette','Buanderie • passage','Boiserie']
            high=['jardin','Fenêtre de douche','Fenêtre des WC','latéral','mur latéral','Salle d’eau • vasque','placards','Entrée • côté console','Buanderie • évier','Sortie de la buanderie','Fenêtre de la buanderie','Escalier • extérieur']
            cut=.89
            if 'buffet' in name:cut=1.21
            if any(w in name for w in low):cut=.34
            if any(w in name for w in high):cut=2.40
            if 'Fenêtre de la cuisine' in name:cut=.34
            if 'de la salle d’eau' in name or 'Porte des WC' in name:cut=.55
            if 'Garde-corps' in name:cut=1.50
            if 'noyau' in name:cut=1.4
            if 'Porte vitrée' in name:cut=1.31
            if 'Cuisine • palier' in name:cut=1.725
            if 'Porte de la cuisine' in name:cut=.7
            if 'Trémie • bordure' in name:cut=1.08
            if 'Buanderie • tuyauterie' in name:cut=2.19
            if 'sanitaires' in name.lower():cut=2.415
            if 'Porte fermée' in name:cut=2.1
            if flip and 'buffet' in name:cut=2.48
            if flip and ('placards' in name or 'latéral' in name or 'vasque' in name):cut=.55
            if cut<H1:slice_ob(ob,cut+l*Z1)
        if k=='M' and 'Rideaux' in name:
            bm=bmesh.new();bm.from_mesh(ob.data)
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y<2],context='VERTS')
            bm.to_mesh(ob.data);bm.free()
    if l:
        camera('Étage',(3.56,3.48,Z1+.68),((-4 if flip else 4),-11,18),11.70)
    else:
        camera('Rez-de-chaussée',(1.90,3.90,.73),(5.5,-8,14),9.35)
    if preview:
        sc.render.resolution_x=sc.render.resolution_y=860
        sc.cycles.samples=5
    else:
        sc.render.resolution_x=sc.render.resolution_y=2000 if l else 1640
        sc.cycles.samples=42
    try:
        pref=bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='OPTIX'
        pref.get_devices()
        for d in pref.devices:d.use=(d.type=='OPTIX')
        if any(d.use for d in pref.devices):
            sc.cycles.device='GPU'
            print('OptiX',flush=True)
    except Exception as e:print(e)
    dest='plan'+str(l)+('b' if flip else '')+('test' if preview else '')
    sc.render.filepath=str(PATH/(dest+'.png'))
    bpy.ops.render.render(write_still=True)
finish()
scene_setup()
if 'export' in args:save_files()
if 'rez' in args or 'haut' in args:studio(int('haut' in args),'test' in args,'flip' in args)
