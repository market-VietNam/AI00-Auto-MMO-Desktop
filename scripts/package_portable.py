"""Build reproducible source-only portable ZIP from an explicit allowlist."""
import argparse
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def build(dest):
    files = {p.relative_to(ROOT).as_posix():p for p in (ROOT/"src/ai00").glob("*.py")}
    files.update({f"mobile/{name}": ROOT/"mobile"/name for name in ("index.html","manifest.json","sw.js","status.js")})
    files["modules/manifest.json"] = ROOT/"modules/manifest.json"
    files.update({name: ROOT/"packaging"/name for name in ("start-offline.cmd","README.txt")})
    with zipfile.ZipFile(dest, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, path in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026,12,22,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info,path.read_bytes())
    return hashlib.sha256(Path(dest).read_bytes()).hexdigest()

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    digest = build(args.destination)
    with args.destination.with_suffix(args.destination.suffix + '.sha256').open('x', encoding='ascii') as out:
        out.write(digest + '  ' + args.destination.name + '\n')
    print(digest)
