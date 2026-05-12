---
description: Rescale a prepared accessory .blend by a uniform factor and re-export the FBX
argument-hint: <accessory-name> <factor>
---

The user has invoked `/rescale-accessory $ARGUMENTS`.

**Parse arguments** from `$ARGUMENTS`:
- first token = accessory name slug (e.g. `wizard-hat-01`)
- second token = uniform scale factor (e.g. `1.5`, `0.8`)

If either is missing or factor is non-numeric, ask the user before proceeding.

**Locate the .blend file** by globbing:
`pipelines/accessories/processed/*/<name>/<name>.blend`

- If zero matches, tell the user the name didn't resolve and stop.
- If multiple matches (same slug under different accessory types), list them and ask which.
- If one match, proceed.

**Run the rescale + re-export**:

```powershell
.\tools\rescale-blend.ps1 -InputPath <path> -Factor <factor>
.\tools\export-accessory.ps1 -InputPath <path>
```

**Verify the new size** by running Blender headless on the .blend to print mesh world dimensions:

```powershell
& "$env:BLENDER_EXE" --background <path> --python-expr "
import bpy
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        print('dims:', [round(x,3) for x in o.dimensions])
    elif o.type == 'EMPTY':
        print(f'empty {o.name!r} at', [round(x,3) for x in o.location])
"
```

(Fall back to the default Blender 5.1 path if `$env:BLENDER_EXE` is unset.)

**Report to the user**: the new mesh dimensions in studs, the attachment Empty's new position, and that the FBX has been re-exported. Suggest they re-import to Studio (deleting the previous import first).

If they say the size is still off, they can rerun `/rescale-accessory <name> <new-factor>` — small factors compound, so 1.5 then 1.2 = 1.8x total of the pre-original.
