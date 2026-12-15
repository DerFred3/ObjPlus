import bpy
import os
import tempfile
import shutil
import re
import math
from mathutils import Matrix # type: ignore ; is included by bpy module

def main():
    input_path = "./input.blend"
    bpy.ops.wm.open_mainfile(filepath=input_path)

    output_path = "./output.objplus"

    scene = bpy.context.scene

    temp_dir = tempfile.mkdtemp()

    bpy.ops.object.select_all(action='DESELECT')

    object_hashmap: dict[str, list] = {}

    for obj in scene.objects:
        name_stripped = strip_obj_name(obj.name)
        if name_stripped not in object_hashmap:
            object_hashmap[name_stripped] = [obj]
        else:
            object_hashmap[name_stripped].append(obj)

    with open(output_path, "w", encoding="utf-8") as final_obj:
        for name, objs in object_hashmap.items():
            obj_with_instances : list[str] = []
            for idx, obj in enumerate(objs):
                if obj.type != "MESH":
                    continue

                if idx == 0:
                    obj.select_set(True)

                    temp_path = os.path.join(temp_dir, f"object_{name}_{idx}.obj")

                    obj_matrix = obj.matrix_world.copy()
                    obj.matrix_world.identity()
                    obj.rotation_euler.rotate_axis('X', math.radians(-90))

                    bpy.ops.wm.obj_export(
                        filepath=temp_path,
                        export_selected_objects=True,
                        export_uv=True,
                        export_normals=True,
                        export_materials=False,
                        export_triangulated_mesh=True,
                    )

                    obj.matrix_world = obj_matrix
                    obj.rotation_euler.rotate_axis('X', math.radians(-90))

                    obj.select_set(False)

                    with open(temp_path, "r", encoding="utf-8") as temp_obj:
                        for line in temp_obj:
                            obj_with_instances.append(line)

                # rotate matrix to account for blender having Z as up
                matrix_world_rotated = Matrix.Rotation(math.radians(-90), 4, 'X') @ obj.matrix_world 

                for row in matrix_world_rotated:
                    row_entry = "m " + " ".join(f"{value:.6f}" for value in row) + "\n"
                    obj_with_instances.append(row_entry)
            for line in obj_with_instances:
                final_obj.write(line)

    shutil.rmtree(temp_dir)

def strip_obj_name(name: str) -> str:
    pattern_ends_in_number = "[0-9]$"
    result = re.search(pattern_ends_in_number, name)
    if result is None: return name

    return name[:result.span()[0]] # strip right side of string at beginning of match of result

if __name__ != "__main__": exit()
main()