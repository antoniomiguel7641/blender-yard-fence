# SPDX-License-Identifier: GPL-3.0-or-later
"""Yard Fence: build modular fence sections at the 3D cursor."""
import math
import random

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

bl_info = {
    "name": "Yard Fence",
    "author": "Yard Fence contributors",
    "version": (3, 0, 0),
    "blender": (4, 2, 0),
    "location": "Add > Mesh > Yard Fence | Sidebar > Yard",
    "category": "Add Mesh",
}


class Section:
    """Extrude counterclockwise XZ outlines along Y."""
    def __init__(self):
        self.verts, self.faces, self.slots = [], [], []

    def prism(self, outline, y, depth, slot):
        start, n = len(self.verts), len(outline)
        for side in (-1, 1):
            self.verts.extend((x, y + side*depth/2, z) for x, z in outline)
        front = list(range(start, start+n))
        self.faces.extend([front, [i+n for i in reversed(front)]])
        for i, j in zip(front, front[1:] + front[:1]):
            self.faces.append([i, i+n, j+n, j])
        self.slots.extend([slot] * (n+2))

    def box(self, left, right, y, depth, bottom, top, slot):
        self.prism([(left, bottom), (right, bottom), (right, top),
                    (left, top)], y, depth, slot)


def build(count, height, gap, wear, seed, style, gate, damage):
    rng = random.Random(seed)
    fixed, leaf = Section(), Section()
    pitch = 0.14 + gap
    span = count*pitch - gap
    left = -span/2
    width = min(7, count-4) if gate else 0
    first = (count-width)//2
    hinge = left + first*pitch
    for i in range(count):
        moving = gate and first <= i < first+width
        part = leaf if moving else fixed
        x = left + i*pitch - (hinge if moving else 0)
        # Keep clearance at both jambs even with a zero gap.
        a = x + (0.012 if gate and i == first else 0)
        b = x + 0.14 - (0.012 if gate and i == first+width-1 else 0)
        h = height*(1 - rng.random()*wear*0.16)
        shift = rng.uniform(-0.4, 0.4)*gap*wear
        if i in (0, count-1, first-1, first, first+width-1, first+width) and (
                gate or i in (0, count-1)):
            shift = 0
        l, r = a+shift, b+shift
        mid = (l+r)/2
        broken = rng.random() < damage and not moving
        slot = rng.randrange(3)
        if broken:
            h *= rng.uniform(0.58, 0.88)
            top = [(r, h), (mid+0.03, h-0.09), (mid, h-0.01),
                   (l+0.02, h-0.12), (l, h-0.06)]
        elif style == 'POINT':
            top = [(r, h-0.095), (mid, h), (l, h-0.095)]
        elif style == 'DOG':
            top = [(r, h-0.025), (r-0.025, h), (l+0.025, h), (l, h-0.025)]
        else:
            top = [(r, h), (l, h)]
        base = 0.045 if moving else 0
        part.prism([(a, base), (b, base)] + top, 0, 0.026, slot)

    end = hinge + width*pitch - gap
    runs = [(left, hinge-gap), (end+gap, -left)] if gate else [(left, -left)]
    for a, b in runs:
        bays = math.ceil((b-a)/2)
        for j in range(bays+1):
            x = a + (b-a-0.1)*j/bays
            fixed.box(x, x+0.1, 0.113, 0.1, 0, height*0.94, 3)
        for z in (height*0.2, height*0.68):
            fixed.box(a, b, 0.038, 0.05, z, z+0.08, 3)
    if gate:
        w = end-hinge
        low, high = height*0.2, height*0.68
        for z in (low, high):
            leaf.box(0.012, w-0.012, 0.038, 0.05, z, z+0.08, 3)
            leaf.box(0, 0.3, -0.019, 0.012, z+0.01, z+0.07, 4)
        leaf.prism([(0.02, low), (0.11, low), (w-0.02, high+0.08),
                    (w-0.11, high+0.08)], 0.083, 0.04, 3)
        leaf.box(w-0.12, w-0.08, -0.037, 0.048, height*0.42, height*0.52, 4)
    return fixed, leaf, hinge


def palette(finish):
    colors = {
        'CEDAR': (0.43, 0.18, 0.067),
        'ASH': (0.23, 0.26, 0.245),
        'PAINT': (0.81, 0.77, 0.62),
    }
    result = []
    for index, factor in enumerate((0.79, 0.95, 1.08, 0.57, 0)):
        name = f"YF2 {finish} {index}"
        mat = bpy.data.materials.get(name)
        if mat is None:
            mat = bpy.data.materials.new(name)
            rgb = tuple(c*factor for c in colors[finish]) if factor else (0.045, 0.055, 0.065)
            mat.diffuse_color = (*rgb, 1)
            mat.roughness = 0.78 if factor else 0.34
            mat.metallic = 0 if factor else 0.85
            if bpy.app.version < (5, 0, 0):
                mat.use_nodes = True
            tree = mat.node_tree
            bsdf = tree.nodes.get("Principled BSDF")
            bsdf.inputs["Base Color"].default_value = (*rgb, 1)
            bsdf.inputs["Roughness"].default_value = mat.roughness
            bsdf.inputs["Metallic"].default_value = mat.metallic
            if factor:
                coords = tree.nodes.new("ShaderNodeTexCoord")
                scale = tree.nodes.new("ShaderNodeVectorMath")
                scale.operation = 'MULTIPLY'
                scale.inputs[1].default_value = (35, 35, 2.4)
                noise = tree.nodes.new("ShaderNodeTexNoise")
                noise.inputs["Scale"].default_value = 1.0
                noise.inputs["Detail"].default_value = 4
                ramp = tree.nodes.new("ShaderNodeValToRGB")
                for stop, pos, value in zip(ramp.color_ramp.elements, (0.28, 0.74), (0.38, 1.16)):
                    stop.position = pos
                    stop.color = (*[c*value for c in rgb], 1)
                for i, node in enumerate((coords, scale, noise, ramp)):
                    node.location = (-1070 + i*220, 350)
                tree.links.new(coords.outputs["Object"], scale.inputs[0])
                tree.links.new(scale.outputs[0], noise.inputs["Vector"])
                tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
                tree.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        result.append(mat)
    return result


def create_mesh(context, name, section, materials, bevel):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(section.verts, [], section.faces)
    for mat in materials:
        mesh.materials.append(mat)
    for face, slot in zip(mesh.polygons, section.slots):
        face.material_index = slot
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    context.collection.objects.link(obj)
    if bevel:
        mod = obj.modifiers.new("Soft edges", 'BEVEL')
        mod.width = 0.003
        mod.segments = 2
        mod.harden_normals = True
    return obj


class MESH_OT_yard_fence(bpy.types.Operator):
    bl_idname = "mesh.yard_fence"
    bl_label = "Yard Fence"
    bl_description = "Create a fence at the cursor, then adjust with F9"
    bl_options = {'REGISTER', 'UNDO'}

    count: IntProperty(name="Boards", default=24, min=2, max=500)
    height: FloatProperty(name="Height", default=1.8, min=1, max=4, subtype='DISTANCE')
    gap: FloatProperty(name="Gap", default=0.024, min=0, max=0.15, subtype='DISTANCE')
    wear: FloatProperty(name="Irregularity", default=0.65, min=0, max=1)
    seed: IntProperty(name="Seed", default=42, min=0)
    style: EnumProperty(name="Board top", items=[
        ('FLAT', "Flat", ""), ('POINT', "Picket", ""), ('DOG', "Dog ear", "")])
    finish: EnumProperty(name="Finish", items=[
        ('CEDAR', "Cedar", ""), ('ASH', "Weathered", ""), ('PAINT', "Ivory", "")])
    damage: FloatProperty(name="Broken chance", default=0, min=0, max=1, subtype='FACTOR')
    gate: BoolProperty(name="Hinged gate", default=False)
    angle: FloatProperty(name="Opening", subtype='ANGLE', min=0, max=math.pi/2)
    bevel: BoolProperty(name="Soft edges", default=True)

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        if self.gate and self.count < 8:
            self.report({'ERROR'}, "A gate needs at least 8 boards")
            return {'CANCELLED'}
        fixed, leaf, hinge = build(self.count, self.height, self.gap, self.wear,
                                  self.seed, self.style, self.gate, self.damage)
        mats = palette(self.finish)
        root = create_mesh(context, "Yard Fence", fixed, mats, self.bevel)
        root.location = context.scene.cursor.location
        for other in context.selected_objects:
            other.select_set(False)
        if self.gate:
            door = create_mesh(context, "Gate", leaf, mats, self.bevel)
            door.parent = root
            door.location.x = hinge
            door.rotation_euler.z = -self.angle
        root.select_set(True)
        context.view_layer.objects.active = root
        return {'FINISHED'}


PRESETS = (
    ("Garden pickets", 'POINT', 'PAINT', 1.15, 0.07, 0.0, False),
    ("Cedar gate", 'DOG', 'CEDAR', 1.8, 0.32, 0.0, True),
    ("Abandoned yard", 'FLAT', 'ASH', 2.0, 1.0, 0.32, False),
)


def yard_materials(theme):
    wall, roof, lawn = {
        'PINE': ((0.22, 0.40, 0.34), (0.07, 0.10, 0.14), (0.19, 0.32, 0.11)),
        'RUST': ((0.52, 0.18, 0.09), (0.16, 0.09, 0.07), (0.38, 0.34, 0.13)),
        'FOG': ((0.25, 0.29, 0.32), (0.055, 0.065, 0.08), (0.13, 0.19, 0.16)),
    }[theme]
    colors = [wall, roof, lawn, (0.89, 0.78, 0.58), (0.98, 0.47, 0.12),
              (0.32, 0.105, 0.04), (0.41, 0.41, 0.35), (0.11, 0.048, 0.023),
              (0.025, 0.135, 0.075), (0.055, 0.235, 0.125), (0.12, 0.32, 0.17)]
    mats = []
    for i, color in enumerate(colors):
        name = f"Yard 3 {theme} {i}"
        mat = bpy.data.materials.get(name)
        if mat is None:
            mat = bpy.data.materials.new(name)
            if bpy.app.version < (5, 0, 0):
                mat.use_nodes = True
            mat.diffuse_color = (*color, 1)
            inputs = mat.node_tree.nodes.get("Principled BSDF").inputs
            inputs["Base Color"].default_value = (*color, 1)
            inputs["Roughness"].default_value = 0.76
            if i == 4:
                inputs["Emission Color"].default_value = (*color, 1)
                inputs["Emission Strength"].default_value = 1.6
        mats.append(mat)
    return mats


def cottage(width, depth):
    house = Section()
    box = house.box
    a = width/2
    peak = 3.2 + a*0.55
    house.prism([(-a, 0.2), (a, 0.2), (a, 3.2), (0, peak), (-a, 3.2)], depth/2, depth, 0)
    box(-a-0.05, a+0.05, depth/2, depth+0.1, 0, 0.32, 6)
    for side in (-1, 1):
        x = side*(a+0.32)
        z = peak - abs(x)*0.55
        for offset, thick, slot in ((0, 0.16, 3), (0.16, 0.09, 1)):
            lo, hi = z+offset, peak+offset
            points = [(0, hi), (x, lo), (x, lo+thick), (0, hi+thick)]
            house.prism(points if side > 0 else points[::-1], depth/2,
                        depth+0.72+offset, slot)
        x = side*(a-0.04)
        box(x-0.085, x+0.085, depth/2, depth+0.15, 0.32, 3.19, 3)
    box(a*0.47, a*0.47+0.5, depth*0.65, 0.56, 3.2, peak+0.58, 5)
    box(a*0.47-0.06, a*0.47+0.56, depth*0.65, 0.68, peak+0.58, peak+0.72, 1)
    # Raised porch, step, canopy and entrance.
    box(-1.25, 1.25, -0.66, 1.32, 0, 0.3, 5)
    box(-0.84, 0.84, -1.5, 0.36, 0, 0.15, 6)
    box(-0.61, 0.61, -0.05, 0.11, 0.3, 2.52, 3)
    box(-0.51, 0.51, -0.115, 0.05, 0.3, 2.42, 5)
    box(-0.34, 0.34, -0.15, 0.03, 1.52, 2.25, 4)
    box(0.35, 0.43, -0.185, 0.095, 1.12, 1.22, 3)
    box(-1.43, 1.43, -0.76, 1.52, 2.65, 2.81, 1)
    for x in (-1.1, 1.1):
        box(x-0.07, x+0.07, -1.18, 0.14, 0.3, 2.65, 3)
    for x, bottom, size in [(-a*0.67, 1, 1.18), (a*0.67, 1, 1.18), (0, 3.35, 0.65)]:
        r = size/2
        box(x-r-0.08, x+r+0.08, -0.055, 0.11, bottom-0.08, bottom+size+0.08, 3)
        box(x-r, x+r, -0.12, 0.03, bottom, bottom+size, 4)
        box(x-0.027, x+0.027, -0.15, 0.04, bottom, bottom+size, 3)
        box(x-r, x+r, -0.15, 0.04, bottom+r-0.027, bottom+r+0.027, 3)
    for x in (-a, a):
        for y in (depth*0.28, depth*0.72):
            box(x-0.06, x+0.06, y, 1.4, 0.94, 2.3, 3)
            box(x-0.08, x+0.08, y, 1.22, 1.04, 2.2, 4)
            box(x-0.1, x+0.1, y, 0.06, 1.04, 2.2, 3)
    return house


def fir(section, x, y, height, rng):
    section.box(x-0.1, x+0.1, y, 0.2, 0, height*0.7, 7)
    for layer in range(3):
        base = len(section.verts)
        z = height*(0.19+0.18*layer)
        radius = height*(0.235-0.04*layer)
        phase = rng.random()
        for i in range(9):
            angle = phase + i*math.tau/9
            section.verts.append((x+radius*math.cos(angle), y+radius*math.sin(angle), z))
        section.verts.append((x, y, z+height*0.45))
        section.faces.append(list(reversed(range(base, base+9))))
        section.faces.extend([[base+i, base+(i+1)%9, base+9] for i in range(9)])
        section.slots.extend([8+layer]*10)


class MESH_OT_yard_lot(bpy.types.Operator):
    bl_idname = "mesh.yard_lot"
    bl_label = "Build Cottage Lot"
    bl_options = {'REGISTER', 'UNDO'}

    frontage: IntProperty(name="Front boards (odd)", default=85, min=73, max=151, step=2)
    length: IntProperty(name="Side boards", default=94, min=80, max=180)
    theme: EnumProperty(name="Palette", items=[
        ('PINE', "Pine", ""), ('RUST', "Autumn", ""), ('FOG', "Fog", "")])
    seed: IntProperty(name="Seed", default=42, min=0)
    opening: FloatProperty(name="Gate angle", subtype='ANGLE', min=0, max=math.pi/2, default=1)
    trees: IntProperty(name="Trees per side", min=0, max=4, default=3)
    house: BoolProperty(name="Cottage exterior", default=True)
    damage: FloatProperty(name="Broken chance", min=0, max=1, default=0.04)

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        n = self.frontage | 1
        self.frontage = n
        w, d = n*0.164-0.024, self.length*0.164-0.024
        rng = random.Random(self.seed)
        mats = yard_materials(self.theme)
        timber = palette({'PINE': 'PAINT', 'RUST': 'CEDAR', 'FOG': 'ASH'}[self.theme])
        ground = Section()
        ground.box(-w/2-0.2, w/2+0.2, 0, d+0.4, -0.28, 0, 2)
        root = create_mesh(context, "Yard Lot", ground, mats, False)
        root.location = context.scene.cursor.location

        def add(name, part, x, y, angle=0, materials=mats):
            obj = create_mesh(context, name, part, materials, False)
            obj.parent = root
            obj.location = (x, y, 0)
            obj.rotation_euler.z = angle
            return obj

        for idx, (name, count, x, y, angle) in enumerate([
            ("Front", n, 0, -d/2, 0), ("Rear", n, 0, d/2, math.pi),
            ("East", self.length, w/2, 0, math.pi/2),
            ("West", self.length, -w/2, 0, -math.pi/2)]):
            fence, gate, hinge = build(count, 1.18, 0.024, 0.48, self.seed+idx,
                                       'POINT', idx == 0, self.damage)
            add(name, fence, x, y, angle, timber)
            if idx == 0:
                add("Gate", gate, hinge, y, -self.opening, timber)

        front = -0.035*d
        if self.house:
            add("Cottage", cottage(min(9, w*0.52), d*0.39), 0, front)
        path = Section()
        distance = d/2 + front - (1.68 if self.house else 0)
        steps = math.ceil(distance/0.62)
        for i in range(steps):
            path.box(-0.51, 0.51, -d/2+(i+0.5)*distance/steps,
                     distance/steps-0.035, 0, 0.035, 6)
        add("Walkway", path, 0, 0)
        if self.trees:
            for side in (-1, 1):
                for i in range(self.trees):
                    tree = Section()
                    fir(tree, 0, 0, rng.uniform(2.6, 4.45), rng)
                    y = ((i+0.5)/self.trees-0.5)*(d-1.0)
                    add("Fir", tree, side*(w/2-rng.uniform(1.28, 1.52)), y)
        for obj in context.selected_objects:
            obj.select_set(False)
        root.select_set(True)
        context.view_layer.objects.active = root
        return {'FINISHED'}



class VIEW3D_PT_yard(bpy.types.Panel):
    bl_label = "Yard Fence"
    bl_category = "Yard"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'

    def draw(self, context):
        layout = self.layout
        layout.operator("mesh.yard_lot", icon="HOME")
        layout.separator()
        layout.label(text='Add fence at 3D cursor')
        for name, style, finish, height, wear, damage, gate in PRESETS:
            op = layout.operator("mesh.yard_fence", text=name)
            op.style, op.finish, op.height = style, finish, height
            op.wear, op.damage, op.gate = wear, damage, gate
            op.count, op.seed, op.gap, op.bevel = 24, 42, 0.024, True
            op.angle = math.radians(35) if gate else 0
        layout.label(text="F9 to adjust after adding")


def menu(self, context):
    self.layout.operator(MESH_OT_yard_fence.bl_idname, icon='MESH_CUBE')


def register():
    bpy.utils.register_class(MESH_OT_yard_fence)
    bpy.utils.register_class(MESH_OT_yard_lot)
    bpy.utils.register_class(VIEW3D_PT_yard)
    bpy.types.VIEW3D_MT_mesh_add.append(menu)


def unregister():
    bpy.types.VIEW3D_MT_mesh_add.remove(menu)
    bpy.utils.unregister_class(VIEW3D_PT_yard)
    bpy.utils.unregister_class(MESH_OT_yard_lot)
    bpy.utils.unregister_class(MESH_OT_yard_fence)


if __name__ == "__main__":
    register()




