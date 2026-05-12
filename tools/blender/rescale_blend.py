"""
rescale_blend.py — invoked by Blender in --background mode.

Opens a .blend file, scales every object's transform (location AND scale)
by a uniform factor pivoted at world origin, then bakes the scale into
mesh vertex data so each object's scale property returns to 1.0. Empties
have no vertex data so their scale resets cleanly but their (scaled)
location is preserved — which means a scaled mesh and its attachment
Empty stay anchored to each other through the rescale.

Saves the .blend in place.

Args (after Blender's `--` separator):
    blend_path  factor
"""

import sys
import bpy


def parse_args() -> dict:
    if "--" not in sys.argv:
        raise SystemExit("Missing '--' separator; run via rescale-blend.ps1.")
    argv = sys.argv[sys.argv.index("--") + 1:]
    if len(argv) < 2:
        raise SystemExit("Usage: rescale_blend.py -- input.blend factor")
    return {"blend": argv[0], "factor": float(argv[1])}


def main() -> None:
    args = parse_args()
    print(f"[rescale_blend] {args}")

    bpy.ops.wm.open_mainfile(filepath=args["blend"])
    factor = args["factor"]

    # Scale every object's location and scale uniformly. Pivoting at world
    # origin keeps mesh-relative attachment positions correct.
    for o in bpy.context.scene.objects:
        o.scale = (o.scale[0] * factor, o.scale[1] * factor, o.scale[2] * factor)
        o.location = (
            o.location[0] * factor,
            o.location[1] * factor,
            o.location[2] * factor,
        )

    # Bake the scale into mesh data so object.scale stays at 1.0; transform_apply
    # is a no-op for Empties' vertex data but resets their scale property.
    bpy.ops.object.select_all(action="SELECT")
    if bpy.context.scene.objects:
        bpy.context.view_layer.objects.active = bpy.context.scene.objects[0]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    bpy.ops.wm.save_mainfile()
    print(f"[rescale_blend] saved {args['blend']} (factor={factor})")


if __name__ == "__main__":
    main()
