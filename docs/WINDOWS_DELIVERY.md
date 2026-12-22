# Windows Desktop MVP delivery (offline fixture)

Source baseline: `6c75fe5c7a6ae4abe205c33fb0eebc6541a9beb5` on feat/platform-mock-registry. This is an operator guide, not a released binary or evidence of clean-host acceptance. Historical EXE #3 and Core #203 passed at 9f5d87e; Core #204 passed subsequently. A local rebuild has its own hashes. No live platform API, paid activation or publishing.

## Build on an authorized Windows host

Use a clean checkout of the exact baseline, Windows Python 3.12, a non-admin account, and a new output directory. Verify the checkout SHA with git rev-parse HEAD. Use an independently approved local wheelhouse containing the exact locked wheels; do not silently substitute versions. In PowerShell from repository root:

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
py -3.12 -m venv build-env
$build = '.\build-env\Scripts\python.exe'
& $build -m pip install --no-index --find-links C:\approved-wheelhouse --require-hashes --only-binary=:all: -r ci/pyinstaller-windows-py312.lock
if ($LASTEXITCODE -ne 0) { throw 'Install failed' }
& $build -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Dependency check failed' }
& $build scripts/build_windows_exe.py --approved-version 6.16.0 --output candidate
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
& $build scripts/package_windows_onedir.py candidate/dist/AI00-Offline candidate/SHA256SUMS.txt AI00-Offline-portable.zip
if ($LASTEXITCODE -ne 0) { throw 'Packaging failed' }
Get-FileHash -Algorithm SHA256 -LiteralPath AI00-Offline-portable.zip
Get-Content AI00-Offline-portable.zip.sha256
```

Use a fresh, independently audited wheelhouse; historical audit results do not establish current vulnerability status. If wheels or audit evidence are unavailable, stop. The builder checks CLI help and GUI_SMOKE_PASS and writes per-file hashes. The packager creates the full onedir tree, root SHA256SUMS.txt and separate ZIP digest. Do not distribute the EXE alone.

## Native prerequisites

The fixture resolves espeak and ffmpeg on PATH. W04 must approve exact distributions, versions, provenance, executable SHA256, licenses and redistribution obligations before use or distribution. Do not install or bundle unknown binaries. Record approved tool paths and hashes on the recipient host; the ZIP alone does not establish native readiness.

## Transfer and recipient acceptance

Prefer local transfer via authorized storage or removable media. Cloud artifact quota is unverified; no upload authorized. Transfer ZIP and sidecar, and communicate the expected ZIP SHA256 over an independently trusted channel. A sidecar alone is not authentication.

Before extraction, compare Get-FileHash -Algorithm SHA256 against the trusted digest and sidecar. Reject mismatches. Require W07 archive path/inventory review before release; reject absolute paths, traversal, duplicate or Windows-alias names, links, unexpected entries and malformed manifest. Do not extract an untrusted archive. Use a fresh destination, then verify every extracted regular file against SHA256SUMS.txt, rejecting missing, extra, duplicate or mismatched entries. Expected layout: AI00-Offline/AI00-Offline.exe, its complete support tree, and SHA256SUMS.txt at ZIP root. No automatic execution.

On a clean non-admin Windows host with approved native tools, from the verified extracted root, run once:

```powershell
$exe = '.\AI00-Offline\AI00-Offline.exe'
& $exe --gui-smoke
if ($LASTEXITCODE -ne 0) { throw 'GUI smoke failed' }
& $exe --self-test
if ($LASTEXITCODE -ne 0) { throw 'Self-test failed' }
& $exe --database (Join-Path $env:TEMP ('AI00-acceptance-' + [guid]::NewGuid() + '.sqlite'))
```

Require GUI_SMOKE_PASS, successful two-shop self-test reports, interactive startup and workspace switching, and no external publication. Record source SHA, ZIP and EXE hashes, native versions/hashes, host details, logs and W03 acceptance. Do not repeat historical video benchmarks. If any gate fails, stop and report to Issue #7.

## Rollback and limitations

Close the app and wait for local media workers to exit. Preserve user database and exports; do not overwrite or delete them. Discard only the failed candidate and use a previously verified compatible bundle if available. Default database is under LOCALAPPDATA/AI00-Offline/workspace.sqlite, outside the portable directory. No migration or recovery guarantee is implied.

Actual Windows ZIP, native approval, recipient path/inventory review, clean-host acceptance and cloud quota remain unverified at authoring. This guide does not mark the Desktop MVP released.
