"""Build locally with an independently audited, preinstalled PyInstaller.
No downloads or installation. External eSpeak and FFmpeg remain required.
"""
import argparse
import hashlib
import importlib.metadata
import pathlib
import subprocess
import sys

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-version", required=True)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    if sys.platform != "win32" or sys.version_info[:2] != (3,12):
        parser.error("Windows Python 3.12 required")
    if importlib.metadata.version("pyinstaller") != args.approved_version:
        parser.error("Builder version mismatch")
    root = pathlib.Path(__file__).resolve().parents[1]
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    subprocess.run([sys.executable,"-m","PyInstaller","--noconfirm","--onedir",
                    "--name","AI00-Offline","--paths",str(root/"src"),
                    "--distpath",str(out/"dist"),"--workpath",str(out/"work"),
                    "--specpath",str(out),str(root/"src/ai00/desktop_fixture.py")],
                   check=True,timeout=600)
    bundle = out/"dist"/"AI00-Offline"
    exe = bundle/"AI00-Offline.exe"
    subprocess.run([str(exe),"--help"],check=True,timeout=30)
    smoke = subprocess.run([str(exe),"--gui-smoke"],check=True,timeout=30,capture_output=True,text=True)
    if "GUI_SMOKE_PASS" not in smoke.stdout.splitlines():
        raise RuntimeError("GUI smoke marker missing")
    print(smoke.stdout)
    with (out/"SHA256SUMS.txt").open("x",encoding="utf-8") as manifest:
        for p in sorted(bundle.rglob("*")):
            if p.is_file():
                manifest.write(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.relative_to(bundle).as_posix()+"\n")

if __name__ == "__main__":
    main()
