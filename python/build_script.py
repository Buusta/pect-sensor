
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "python" / "ui" / "BaseUI_PECTsensor.py"

SYSTEM = platform.system()
if SYSTEM == "Linux":
    TARGET = "linux"
elif SYSTEM == "Windows":
    TARGET = "windows"
else:
    sys.exit(f"Unsupported operating system: {SYSTEM}")

OUTPUT = ROOT / "build" / TARGET
WORK = ROOT / "build" / ".tmp" / TARGET

if not SOURCE.is_file():
    sys.exit(f"Source file not found: {SOURCE}")

if not __import__("importlib.util").util.find_spec("PyInstaller"):
    sys.exit("PyInstaller is missing. Install it with: python -m pip install pyinstaller")

shutil.rmtree(OUTPUT, ignore_errors=True)
shutil.rmtree(WORK, ignore_errors=True)
OUTPUT.mkdir(parents=True, exist_ok=True)
WORK.mkdir(parents=True, exist_ok=True)

UI_DIR = SOURCE.parent

local_modules = [
    file.stem
    for file in UI_DIR.glob("*.py")
    if file != SOURCE and file.name != "__init__.py"
]

command = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm",
    "--clean",
    "--onefile",
    "--hidden-import=PIL._tkinter_finder",
    "--paths", str(UI_DIR),
    "--distpath", str(OUTPUT),
    "--workpath", str(WORK),
    "--specpath", str(WORK),
    "--name", (
        "PECT-control-linux.x86_64"
        if SYSTEM == "Linux"
        else "PECT-control-windows.exe"
    ),
    str(SOURCE),
]

print(f"Building for {TARGET}...")
subprocess.run(command, cwd=ROOT, check=True)
print(f"Build complete: {OUTPUT}")
