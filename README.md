# Yard Fence

Build a timber fence for a backyard, alley or abandoned lot in Blender. Adjust the silhouette without placing every board by hand. The default section spans 3.912 Blender units and uses 174 quads.

## Install and use

1. Download the raw yard_fence.py file or extract it from the repository ZIP.
2. In Blender, open Edit > Preferences > Add-ons. Use the dropdown menu to choose Install from Disk, select yard_fence.py and enable Yard Fence.
3. In Object Mode, place the 3D cursor where the center of the fence base should go.
4. Choose Shift+A > Mesh > Yard Fence. Press F9 immediately to adjust the settings.

## Try two looks

| Look | Boards | Height | Gap | Irregularity | Seed |
| --- | ---: | ---: | ---: | ---: | ---: |
| New garden fence | 18 | 1.2 | 0.04 | 0 | 1 |
| Neglected backyard | 32 | 2.1 | 0.025 | 1 | 73 |

Each board is 0.14 units wide. Width equals boards times 0.14 plus the gaps between them. The end boards stay vertical so changing the seed preserves the footprint. Height is the maximum board height. Irregularity shortens and tilts boards. Use the same settings and seed to repeat a layout.

The result is one editable mesh with separate pieces for boards, rails and posts. Hover over a board in Edit Mode and press L to select it. Materials, UVs and collision are left to the artist. Settings are available through Adjust Last Operation until the next edit.

## Tests

Tested with Blender 5.3. From the repository directory, run

    blender --background --factory-startup --python-exit-code 1 --python test_fence.py

The tests check repeatability, seed variation, cursor placement, mesh validity and span at 2, 24 and 500 boards.
