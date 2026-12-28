import importlib.util
import pathlib
import sys
import CutsceneTypes
import binary
import os


def convert(input_path, output_path):
    spec = importlib.util.spec_from_file_location("cutscene_imp", input_path)
    cutscene_imp = importlib.util.module_from_spec(spec)
    sys.modules["cutscene_imp"] = cutscene_imp
    spec.loader.exec_module(cutscene_imp)
    if not hasattr(cutscene_imp, "cutscene"):
        return  # helper module shared by a room's cutscenes
    print(f"Converting {input_path} to {output_path}")
    pathlib.Path(os.path.split(output_path)[0]).mkdir(exist_ok=True, parents=True)
    c = CutsceneTypes.Cutscene(binary.BinaryWriter(open(output_path, "wb")))
    cutscene_imp.cutscene(c)
    c.end_cutscene()


def compile_cutscenes():
    for root, _, files in os.walk("cutscenes"):
        for file in files:
            path = os.path.join(root, file)
            if not path.endswith(".py"):
                continue
            path_dest = os.path.splitext(os.path.join("../nitrofs/data", path))[0] + ".cscn"
            if os.path.isfile(path_dest):
                # Cutscenes can import helpers from their own folder, so
                # rebuild when any script there (or the format) changes
                sources = [os.path.join(root, f) for f in files if f.endswith(".py")]
                src_time = max(os.path.getmtime(f)
                               for f in sources + ["CutsceneTypes.py"])
                dst_time = os.path.getmtime(path_dest)
                if src_time > dst_time:
                    convert(path, path_dest)
            else:
                convert(path, path_dest)


if __name__ == '__main__':
    compile_cutscenes()
