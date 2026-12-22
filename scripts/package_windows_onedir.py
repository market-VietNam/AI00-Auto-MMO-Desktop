import hashlib
import zipfile
from pathlib import Path


def stream_digest(source, destination=None):
    h = hashlib.sha256()
    while chunk := source.read(1024 * 1024):
        h.update(chunk)
        if destination is not None:
            destination.write(chunk)
    return h.hexdigest()


def package(bundle, manifest, target):
    bundle, manifest, target = map(Path, (bundle, manifest, target))
    manifest_data = manifest.read_bytes()
    expected = {}
    for line in manifest_data.decode('utf-8').splitlines():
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
    owned_sidecar = False
    out = target.open('xb')
    try:
        with out, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            for name, p in sorted(files.items()):
                with p.open('rb') as source, z.open('AI00-Offline/' + name, 'w', force_zip64=True) as dest:
                    if stream_digest(source, dest) != expected[name]:
                        raise ValueError('bundle hash mismatch')
            z.writestr('SHA256SUMS.txt', manifest_data)
        with zipfile.ZipFile(target) as z:
            for name, sha in expected.items():
                with z.open('AI00-Offline/' + name) as source:
                    if stream_digest(source) != sha:
                        raise ValueError('ZIP hash mismatch')
        with target.open('rb') as source:
            checksum = stream_digest(source)
        f = sidecar.open('x', encoding='ascii')
        owned_sidecar = True
        with f:
            f.write(checksum + '  ' + target.name + '\n')
    except BaseException:
        if owned_sidecar:
            sidecar.unlink(missing_ok=True)
        target.unlink(missing_ok=True)
        raise


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('bundle')
    parser.add_argument('manifest')
    parser.add_argument('target')
    args = parser.parse_args()
    package(args.bundle, args.manifest, args.target)
