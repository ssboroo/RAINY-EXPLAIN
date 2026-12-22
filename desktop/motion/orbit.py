"""Render a seamless, rotating kinetic sculpture using Blender Cycles."""
import bpy,math,sys
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.max_bounces=2
scene.cycles.use_denoising=False
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world=bpy.data.worlds.new('Midnight')
scene.world.color=(0.015,0.024,0.065)
bpy.ops.object.camera_add(location=(0,-11,2))
cam=scene.camera=bpy.context.object
cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=9.6
for loc,color,power in [((-3,-4,5),(.35,1,.95),850),((4,1,3),(.5,.25,1),1150),((0,-3,-4),(1,.48,.2),430)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light=bpy.context.object
    light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()
    light.data.energy=power
    light.data.size=4
    light.data.color=color
def metal(color):
    material=bpy.data.materials.new('Satin')
    material.diffuse_color=(*color,1)
    material.metallic=.68
    material.roughness=.24
    bpy.context.object.data.materials.append(material)
    bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(radius=.68)
metal((.8,.52,.14))
rings=[]
for i in range(5):
    bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=16,major_radius=.97+.28*i,minor_radius=.065)
    metal((.35,.82,.93) if i%2==0 else (.87,.7,.39))
    rings.append(bpy.context.object)
out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(parents=True,exist_ok=True)
for frame in range(90):
    phase=math.tau*frame/90
    for i,ring in enumerate(rings):
        ring.rotation_euler=(1+.55*math.sin(phase+i),.6*math.cos(phase+i),phase+i*.45)
    scene.render.filepath=str(out/f'{frame:04}.png')
    bpy.ops.render.render(write_still=True)
