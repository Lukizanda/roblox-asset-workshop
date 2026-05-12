"""
prep_accessory.py — invoked by Blender in --background mode.

Prepares a Meshy FBX for the Roblox accessory pipeline:
  1. imports the FBX
  2. strips skin/armature bindings (Meshy ships broken skin paths that crash
     Roblox's FBX importer with "skin paths can't be read")
  3. applies a uniform scale tuned per accessory type so the mesh lands at a
     sensible Roblox stud size (Meshy's default ~10m is way too big)
  4. adds a named attachment Empty at the world origin (e.g. HatAttachment)
     for the user to position manually in Blender afterwards
  5. saves a .blend file ready for manual rotation + attachment placement

Run this via the prep-accessory.ps1 wrapper (don't invoke directly).

Args (after Blender's `--` separator):
    input_fbx  output_blend  --type {Hat|Hair|Face|Neck|Shoulder|Front|Back|Waist}  [--scale F]
"""

import sys
import bpy


# Default uniform scales per accessory type. Starting guesses — calibrate
# empirically once we run real Meshy outputs through. Override with --scale.
TYPE_SCALES = {
    "Hat":      0.012,
    "Hair":     0.012,
    "Face":     0.006,
    "Neck":     0.008,
    "Shoulder": 0.012,
    "Front":    0.012,
    "Back":     0.018,
    "Waist":    0.014,
}

# Default attachment Empty names per accessory type. Roblox's FBX importer
# auto-creates Attachment instances from named Empties matching these. The
# Shoulder/Waist defaults are best-guess starting points — the user can
# rename in Blender if the specific accessory needs Left vs Right or
# Front vs Back vs Center.
TYPE_ATTACHMENTS = {
    "Hat":      "HatAttachment",
    "Hair":     "HairAttachment",
    "Face":     "FaceFrontAttachment",
    "Neck":     "NeckAttachment",
    "Shoulder": "RightCollarAttachment",
    "Front":    "BodyFrontAttachment",
    "Back":     "BodyBackAttachment",
    "Waist":    "WaistCenterAttachment",
}


def parse_args() -> dict:
    if "--" not in sys.argv:
        raise SystemExit("Missing '--' separator; run via prep-accessory.ps1.")
    argv = sys.argv[sys.argv.index("--") + 1:]
    if len(argv) < 2:
        raise SystemExit(
            "Usage: prep_accessory.py -- input.fbx output.blend "
            "--type Hat [--scale F]"
        )

    result = {"input": argv[0], "output": argv[1], "type": None, "scale": None}
    rest = argv[2:]
    i = 0
    while i < len(rest):
        if rest[i] == "--type" and i + 1 < len(rest):
            result["type"] = rest[i + 1]
            i += 2
        elif rest[i] == "--scale" and i + 1 < len(rest):
            result["scale"] = float(rest[i + 1])
            i += 2
        else:
            i += 1

    if result["type"] not in TYPE_SCALES:
        raise SystemExit(
            f"--type required, one of: {', '.join(sorted(TYPE_SCALES))}"
        )
    if result["scale"] is None:
        result["scale"] = TYPE_SCALES[result["type"]]
    return result


def clear_scene() -> None:
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def strip_skinning(mesh_objs) -> None:
    for obj in mesh_objs:
        for mod in list(obj.modifiers):
            if mod.type == "ARMATURE":
                obj.modifiers.remove(mod)
        for vg in list(obj.vertex_groups):
            obj.vertex_groups.remove(vg)
    for obj in list(bpy.context.scene.objects):
        if obj.type == "ARMATURE":
            bpy.data.objects.remove(obj, do_unlink=True)


def apply_scale(mesh_objs, scale: float) -> None:
    for obj in mesh_objs:
        obj.scale = (scale, scale, scale)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in mesh_objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_objs[0]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)


def add_attachment_empty(name: str):
    bpy.ops.object.empty_add(type="ARROWS", location=(0, 0, 0))
    empty = bpy.context.object
    empty.name = name
    empty.empty_display_size = 0.2
    return empty


def main() -> None:
    args = parse_args()
    print(f"[prep_accessory] {args}")

    clear_scene()
    bpy.ops.import_scene.fbx(filepath=args["input"])

    mesh_objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not mesh_objs:
        raise SystemExit("[prep_accessory] no meshes in imported FBX")

    strip_skinning(mesh_objs)
    mesh_objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]

    apply_scale(mesh_objs, args["scale"])

    attachment_name = TYPE_ATTACHMENTS[args["type"]]
    add_attachment_empty(attachment_name)

    bpy.ops.wm.save_as_mainfile(filepath=args["output"])
    print(f"[prep_accessory] wrote {args['output']}")


if __name__ == "__main__":
    main()
