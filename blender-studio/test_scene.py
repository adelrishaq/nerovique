import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.cycles.samples=64
sc.render.resolution_x=540; sc.render.resolution_y=960
def mat(name,rgb,rough=.8):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; return m
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('ground',(.80,.72,.62)))
bpy.ops.mesh.primitive_cylinder_add(radius=.7,depth=.6,location=(1,0,.3)); bpy.context.object.data.materials.append(mat('ped',(.02,.2,.12)))
bpy.ops.mesh.primitive_cube_add(size=1,location=(1,0,1.1)); o=bpy.context.object; o.scale=(.39,.22,.5)
bv=o.modifiers.new('b','BEVEL'); bv.width=.12; bv.segments=6; o.data.materials.append(mat('bag',(.6,.2,.06),.6))
for i,(x,y,h) in enumerate([(-5,-12,5),(-1.5,-13,7),(2.5,-12,6),(6,-13,8)]):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,h/2)); b=bpy.context.object; b.scale=(2.4,2,h); b.data.materials.append(mat(f'b{i}',[(.6,.25,.1),(.05,.3,.2),(.85,.75,.6),(.5,.3,.2)][i]))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes; sky=n.new('ShaderNodeTexSky'); sky.sky_type='NISHITA'; sky.sun_elevation=math.radians(8); sky.sun_rotation=math.radians(200)
w.node_tree.links.new(sky.outputs[0],n['Background'].inputs[0]); n['Background'].inputs[1].default_value=.6
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(75),0,math.radians(200))); bpy.context.object.data.energy=3; bpy.context.object.data.color=(1,.75,.55); bpy.context.object.data.angle=math.radians(4)
bpy.ops.object.camera_add(location=(0,7.5,1.8),rotation=(math.radians(86),0,math.radians(180))); sc.camera=bpy.context.object; sc.camera.data.lens=35
sc.view_settings.view_transform='AgX'
sc.render.filepath='//test.png'; bpy.ops.render.render(write_still=True)
