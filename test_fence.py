# SPDX-License-Identifier: GPL-3.0-or-later
"""Run in a disposable Blender session. See README.md."""
from pathlib import Path
import sys
import math

import bpy
import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yard_fence as yf


def check_mesh(obj):
    assert not obj.data.validate()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert bm.calc_volume(signed=True) > 0
    assert all(f.calc_area() > 0 for f in bm.faces)
    bm.free()
    assert len(obj.data.materials) == 5
    assert obj.data.materials[0].node_tree.nodes.get('Principled BSDF')


def test():
    yf.register()
    bpy.context.scene.cursor.location = (3, 2, 1)
    cases = [(2, 1, 0, False), (8, 1, 0, True), (24, 1.8, 0.024, True),
             (25, 2, 0.04, False), (500, 4, 0.15, True)]
    for count, height, gap, gate in cases:
        for _, style, finish, _, _, _, _ in yf.PRESETS:
            for damage in (0, 1):
                args = count, height, gap, 1, 42, style, gate, damage
                fixed, leaf, pivot = yf.build(*args)
                assert fixed.verts == yf.build(*args)[0].verts
                assert fixed.verts != yf.build(count, height, gap, 1, 11, style, gate, damage)[0].verts
                status = bpy.ops.mesh.yard_fence(
                    count=count, height=height, gap=gap, gate=gate, angle=1,
                    style=style, finish=finish, damage=damage, wear=1, bevel=False)
                assert status == {'FINISHED'}
                obj = bpy.context.object
                check_mesh(obj)
                assert tuple(obj.location) == (3, 2, 1)
                assert abs(obj.dimensions.x - (count*0.14 + (count-1)*gap)) < 0.0001
                assert len(obj.children) == int(gate)
                if gate:
                    door = obj.children[0]
                    check_mesh(door)
                    assert math.isclose(door.location.x, pivot, abs_tol=1e-5)
                    assert door.rotation_euler.z == -1
    assert bpy.ops.mesh.yard_fence(bevel=True) == {'FINISHED'}
    assert bpy.context.object.modifiers[0].type == 'BEVEL'
    for theme in ('PINE','RUST','FOG'):
        for n, length, count, house in [(73,80,4,True),(84,94,0,False),(151,180,2,True)]:
            assert bpy.ops.mesh.yard_lot(frontage=n,length=length,theme=theme,
                                         trees=count,house=house) == {'FINISHED'}
            lot = bpy.context.object
            assert len(lot.children) == 6 + int(house) + 2*count
            assert tuple(lot.location) == (3,2,1)
            for part in [lot, *lot.children]:
                assert not part.data.validate()
                bm = bmesh.new()
                bm.from_mesh(part.data)
                assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
                assert all(f.calc_area() > 0 for f in bm.faces)
                bm.free()
            gate = next(p for p in lot.children if p.name.startswith('Gate'))
            assert abs(gate.location.x + (7*0.164-0.024)/2) < 0.0001
    print("Passed 9 lot cases")

    yf.unregister()
    print("Passed 30 geometry cases and bevel smoke test")


if __name__ == "__main__":
    test()

