"""Yard Fence - a small, deterministic fence generator for Blender."""
bl_info = {
    "name": "Yard Fence",
    "author": "Yard Fence contributors",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "Add > Mesh > Yard Fence",
    "category": "Add Mesh",
}

import math
import random
import bpy
from bpy.props import FloatProperty, IntProperty


def geometry(count, height, gap, wear, seed):
    rng = random.Random(seed)
    vertices, faces = [], []
    width = 0.14
    pitch = width + gap
    span = count * pitch - gap

    def timber(x, y, z, w, depth, h, angle=0):
        start = len(vertices)
        c, s = math.cos(angle), math.sin(angle)
        for top in (0, h):
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                dx = u * w / 2
                vertices.append((x + dx*c + top*s, y + v*depth/2,
                                 z + top*c - dx*s))
        for face in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                     (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            faces.append(tuple(start + i for i in face))

    for i in range(count):
        x = (i - (count - 1)/2) * pitch
        h = height * (1 - rng.random() * wear * 0.16)
        tilt = rng.uniform(-1, 1) * wear * gap * 0.42 / height
        if i in (0, count - 1):
            tilt = 0
        timber(x, 0, 0, width, 0.026, h, tilt)
    for level in (0.22, 0.72):
        timber(0, 0.038, height * level, span, 0.05, 0.08)
    bays = math.ceil(span / 2)
    for i in range(bays + 1):
        timber((span - 0.1) * (i / bays - 0.5), 0.113, 0,
               0.1, 0.1, height * 0.94)
    return vertices, faces


class MESH_OT_yard_fence(bpy.types.Operator):
    bl_idname = "mesh.yard_fence"
    bl_label = "Yard Fence"
    bl_options = {'REGISTER', 'UNDO'}

    count: IntProperty(name="Boards", default=24, min=2, max=500)
    height: FloatProperty(name="Height", default=1.8, min=1, max=4, subtype='DISTANCE')
    gap: FloatProperty(name="Gap", default=0.024, min=0, max=0.15, subtype='DISTANCE')
    wear: FloatProperty(name="Irregularity", default=0.65, min=0, max=1)
    seed: IntProperty(name="Seed", default=42, min=0)

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        verts, faces = geometry(self.count, self.height, self.gap, self.wear, self.seed)
        mesh = bpy.data.meshes.new("Yard Fence")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new("Yard Fence", mesh)
        context.collection.objects.link(obj)
        obj.location = context.scene.cursor.location
        for other in context.selected_objects:
            other.select_set(False)
        obj.select_set(True)
        context.view_layer.objects.active = obj
        return {'FINISHED'}


def menu(self, context):
    self.layout.operator(MESH_OT_yard_fence.bl_idname, icon='MESH_CUBE')


def register():
    bpy.utils.register_class(MESH_OT_yard_fence)
    bpy.types.VIEW3D_MT_mesh_add.append(menu)


def unregister():
    bpy.types.VIEW3D_MT_mesh_add.remove(menu)
    bpy.utils.unregister_class(MESH_OT_yard_fence)


if __name__ == "__main__":
    register()

