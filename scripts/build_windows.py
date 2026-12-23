"""Build the Windows distribution from a standard x64 CPython installation."""
from pathlib import Path
import sys
import subprocess
import os
import zipfile
import importlib.metadata
import pypdf

root = Path(__file__).resolve().parents[1]
base = Path(sys.base_prefix)
out = root / "dist"
out.mkdir(exist_ok=True)
compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
archive = out / "mesa.zip"
if sys.version_info[:2] != (3, 13) or sys.maxsize < 2**32:
    raise SystemExit("Usa CPython 3.13 de 64 bits.")


def add_tree(folder, target):
    for item in sorted(folder.rglob("*")):
        rel = item.relative_to(folder)
        if not item.is_file() or set(rel.parts) & {"__pycache__", "site-packages", "tests", "test", "idlelib", "ensurepip", "turtledemo"}:
            continue
        if item.name.startswith("_test") or item.suffix in {".pyc", ".pdb", ".lib"}:
            continue
        bundle.write(item, Path(target) / rel)


with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
    for item in ["pythonw.exe", "python313.dll", "python3.dll", "LICENSE.txt", "vcruntime140.dll", "vcruntime140_1.dll"]:
        bundle.write(base / item, item)
    for folder in ["Lib", "DLLs", "tcl/tcl8.6", "tcl/tk8.6", "tcl/tcl8"]:
        add_tree(base / folder, folder)
    add_tree(Path(pypdf.__file__).parent, "Lib/pypdf")
    dist = importlib.metadata.distribution("pypdf")
    for item in dist.files:
        if item.name.startswith("LICENSE"):
            bundle.write(dist.locate_file(item), "licenses/pypdf.txt")
    add_tree(root / "mesa", "mesa")
    bundle.write(root / "main.py", "main.py")
    bundle.writestr("boot.py", "import runpy,sys,os\nsys.path.insert(0,os.getcwd())\nrunpy.run_module('main',run_name='__main__')\n")

subprocess.run([str(compiler), "/nologo", "/target:winexe", "/platform:x64", "/r:System.IO.Compression.dll",
                "/r:System.IO.Compression.FileSystem.dll", "/resource:mesa.zip,mesa.zip",
                "/out:MesaDePrompts.exe", str(root / "scripts/Launcher.cs")], cwd=out, check=True)
archive.unlink()
