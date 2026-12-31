import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yard_fence as yf

yf.register()
bpy.context.scene.cursor.location = (3, 2, 1)
for n, h, g in [(2, 1, 0), (24, 1.8, 0.024), (500, 4, 0.15)]:
    args = (n, h, g, 1, 42)
    assert yf.geometry(*args) == yf.geometry(*args)
    assert yf.geometry(*args) != yf.geometry(n, h, g, 1, 43)
    assert bpy.ops.mesh.yard_fence(count=n, height=h, gap=g, wear=1) == {'FINISHED'}
    obj = bpy.context.object
    assert tuple(obj.location) == (3, 2, 1)
    assert not obj.data.validate()
    assert abs(obj.dimensions.x - (n * 0.14 + (n-1)*g)) < 0.0001
    print(n, len(obj.data.polygons))
yf.unregister()
print("Yard Fence tests passed")
