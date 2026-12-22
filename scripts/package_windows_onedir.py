import hashlib
import zipfile
from pathlib import Path

def digest(data):
    return hashlib.sha256(data).hexdigest()

def package(bundle, manifest, target):
    bundle, manifest, target = map(Path, (bundle, manifest, target))
    expected = {}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        sha, name = line.split('  ', 1)
        if name in expected:
            raise ValueError('duplicate manifest entry')
        expected[name] = sha
    files = {}
    for p in bundle.rglob('*'):
        if p.is_symlink():
            raise ValueError('symlink forbidden')
        if p.is_file():
            files[p.relative_to(bundle).as_posix()] = p
    if set(files) != set(expected) or 'AI00-Offline.exe' not in files:
        raise ValueError('bundle inventory mismatch')
    sidecar = target.with_suffix(target.suffix + '.sha256')
    if sidecar.exists():
        raise FileExistsError(sidecar)
    with target.open('xb') as out:
        try:
            with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
                for name, p in sorted(files.items()):
                    data = p.read_bytes()
                    if digest(data) != expected[name]:
                        raise ValueError('bundle hash mismatch')
                    z.writestr('AI00-Offline/' + name, data)
                z.writestr('SHA256SUMS.txt', manifest.read_bytes())
            with zipfile.ZipFile(target) as z:
                for name, sha in expected.items():
                    if digest(z.read('AI00-Offline/' + name)) != sha:
                        raise ValueError('ZIP hash mismatch')
            with sidecar.open('x', encoding='ascii') as f:
                f.write(digest(target.read_bytes()) + '  ' + target.name + '\n')
        except BaseException:
            out.close()
            target.unlink()
            raise

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('bundle')
    parser.add_argument('manifest')
    parser.add_argument('target')
    args = parser.parse_args()
    package(args.bundle, args.manifest, args.target)
