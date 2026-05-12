"""
export_accessory.py — invoked by Blender in --background mode.

Opens a prepared .blend file (output of prep_accessory.py) and exports it
as an FBX with Roblox's expected axis convention (+Y up, -Z forward), with
textures embedded so Studio's Import 3D bundles them. Includes Empty objects
in the export so attachment markers (e.g. HatAttachment) survive the export
round-trip — Roblox's FBX importer auto-creates Attachment instances from
named Empties at the position they occupy in the FBX.

Run this via the export-accessory.ps1 wrapper.

Args (after Blender's `--` separator):
    input_blend  output_fbx
"""

import sys
import bpy


def parse_args() -> dict:
    if "--" not in sys.argv:
        raise SystemExit("Missing '--' separator; run via export-accessory.ps1.")
    argv = sys.argv[sys.argv.index("--") + 1:]
    if len(argv) < 2:
        raise SystemExit("Usage: export_accessory.py -- input.blend output.fbx")
    return {"input": argv[0], "output": argv[1]}


def main() -> None:
    args = parse_args()
    print(f"[export_accessory] {args}")

    bpy.ops.wm.open_mainfile(filepath=args["input"])

    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.context.scene.objects:
        if obj.type in {"MESH", "EMPTY"}:
            obj.select_set(True)

    # FBX_SCALE_ALL bakes every scaling (Blender's meter-unit scaling + any
    # custom scale) directly into the geometry coordinates, leaving the FBX
    # file's unit scale and the mesh object's Lcl Scaling at 1.0. This is the
    # only mode that keeps Roblox happy — its FBX importer reads the raw
    # vertex coordinates and ignores both the file-level unit scale and the
    # mesh's object scale. Without this, Blender writes vertices in cm
    # (e.g. 192 units = 192cm = 1.92m) with a 0.01 mesh scale to compensate;
    # Roblox sees the raw 192 and renders a giant 192-stud hat.
    bpy.ops.export_scene.fbx(
        filepath=args["output"],
        use_selection=True,
        axis_forward="-Z",
        axis_up="Y",
        object_types={"MESH", "EMPTY"},
        bake_space_transform=True,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL",
        global_scale=1.0,
        path_mode="COPY",
        embed_textures=True,
    )
    print(f"[export_accessory] wrote {args['output']}")


if __name__ == "__main__":
    main()
