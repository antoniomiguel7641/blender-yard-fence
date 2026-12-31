# Yard Fence

**Blender add-on 3.0.0** | [Download the Python file](https://raw.githubusercontent.com/antoniomiguel7641/blender-yard-fence/main/yard_fence.py) | [Guia em português](GUIA.md) | [GPL-3.0-or-later](LICENSE)

## Build a cottage lot

![A fenced pine garden with a cottage, porch and paved path](lot.png)

In Object Mode, press **N** in the 3D Viewport, then **Yard → Build Cottage Lot**. Press **F9** immediately to customize it.

- Pick **Pine**, **Autumn** or **Fog**. Vary the seed for new trees and fence damage.
- Front and side board counts control the lot size. Even frontage rounds up to keep the gate centered on the path. Choose zero to four trees per side.
- Disable **Cottage exterior** to place your own building. The included house is a solid exterior for blocking out scenes. Its windows and door are decorative.
- Move **Yard Lot** to reposition the whole build. Gate, four fences, house, trees and paving are separate child meshes. Select the Gate child to animate its local Z axis.
- The new generator uses simple intersecting pieces without Boolean unions. It does not check physical clearance or create playable interiors.

## Individual fences

Build a fence at the 3D cursor. Pick a profile, change the spacing and swing the gate open. Each piece stays editable, and a seed lets you reproduce the same crooked boards in another scene.

![Cycles render showing ivory pickets, a partly open cedar gate and a damaged gray fence](preview.png)

*Rendered in Blender 5.3 with 28 boards per section. The sidebar presets start with 24.*

## First fence in a minute

1. Save **yard_fence.py** from the link above. If it opens as text, use Save As and keep the .py extension. If you downloaded the repository ZIP, extract it first.
2. In Blender, open **Edit > Preferences > Add-ons**. Open the dropdown, choose **Install from Disk**, select the Python file and enable Yard Fence.
3. In Object Mode, hover over the 3D Viewport, press **N** and open **Yard**. Choose a preset. You can also use **Shift+A > Mesh > Yard Fence**.
4. Press **F9** immediately to change settings. Switch to Material Preview or Rendered mode to see the wood grain.

| Preset | Profile | Height | Detail |
| --- | --- | ---: | --- |
| Garden pickets | Pointed | 1.15 | Ivory, almost straight |
| Cedar gate | Clipped corners | 1.80 | Opens 35 degrees, with rails, brace, straps and handle |
| Abandoned yard | Flat | 2.00 | Weathered boards with a 32% chance of a split top |

## Fit the scene

- **Boards** ranges from 2 to 500. Each board occupies 0.14 Blender units before gate clearance. Total span is 0.14 times the count plus the gap times one less than the count. At default settings the fence spans 3.912 units along local X.
- **Irregularity** lowers and tilts boards. **Broken chance** affects fixed boards only. The end boards stay upright. Change **Seed** to try a new arrangement.
- **Hinged gate** needs at least eight boards. It uses up to seven central boards. **Opening** ranges from 0 to 90 degrees. After creation select the Gate child in the Outliner and animate its local Z rotation from 0 to -90 degrees. Moving the parent moves both parts.
- **Soft edges** adds a removable two-segment bevel. Turn it off to reduce polygon count. In Edit Mode, hover over a board and press **L** to select the linked piece.
- **Finish** selects shared materials. Make a material single-user before editing it if other sections should keep their appearance.

## Game engine workflow

The fence and gate are separate meshes. Select both when exporting. Bake the procedural grain to textures after UV unwrapping, or assign engine materials to the slots. The generator does not create UVs, game collision, animation keys or physics constraints. The F9 settings are available only until the next operation.

## Development

Tested on Blender 5.3. The declared minimum is 4.2. From this directory, with Blender on your PATH, run

    blender --background --factory-startup --python-exit-code 1 --python test_fence.py

The suite exercises 30 combinations of count, height, gap, gate, profile and breakage. It checks mesh topology before modifiers, reproducibility, cursor placement, width and hinge transforms. Nine lot cases cover the three palettes, size limits, optional building, topology and gate alignment. A separate smoke test checks the bevel modifier.

To report a problem, include the Blender version, preset, F9 values, seed and steps to reproduce. Please use a minimal scene without private project assets.

## License

Yard Fence is released under the GNU General Public License, version 3 or later. See [LICENSE](LICENSE).

