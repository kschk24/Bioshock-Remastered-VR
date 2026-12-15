#!/usr/bin/env bash
# Assemble the release zip from a finished tools/build-linux.sh output, running
# every check in dist/runtime/FILES.md on the way. Any failed check stops it.
#
# Usage: tools/package-release.sh [--release VERSION] [builddir] [outdir]
#   --release 1.0.3-fork.1   also demand that the DLL source, README.txt and
#                            changelog.txt all carry exactly that version, and
#                            that dist/release-notes-VERSION.md exists
# Needs: curl, bsdtar (libarchive), cmp (diffutils), llvm-readobj.
set -euo pipefail

VERSION=""
if [ "${1:-}" = "--release" ]; then VERSION="${2:?--release needs a version}"; shift 2; fi
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="$(realpath "${1:-$ROOT/build-linux}")"
OUT="${2:-$ROOT/build-linux/package}"
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"
RUNTIME="$ROOT/dist/runtime"     # its *.dll are git-ignored

die() { echo "package-release: $*" >&2; exit 1; }

# ---- third-party DLLs: official sources, byte-identical to upstream's 1.0.3a --
LOADER_URL=https://api.nuget.org/v3-flatcontainer/openxr.loader/1.0.10.2/openxr.loader.1.0.10.2.nupkg
LOADER_SHA=fb1e06de965390f929c2c5f714ce665b673c161ced16aff1cb2b087c022415fa
# v2.15.6, the version of third_party/openvr/headers.
OPENVR_URL=https://raw.githubusercontent.com/ValveSoftware/openvr/0924064316de3effbcd1acf1e309182a2deb1c05/bin/win32/openvr_api.dll
OPENVR_SHA=ab696e4f218a95b3e396bc310f9fe6485df48c99c0969762083212b1e1f025a6

sha_ok() { [ -f "$2" ] && echo "$1  $2" | sha256sum --check --status; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

if ! sha_ok "$LOADER_SHA" "$RUNTIME/openxr_loader_standard.dll"; then
    curl -sSfL --retry 3 -o "$TMP/loader.nupkg" "$LOADER_URL"
    bsdtar -xOf "$TMP/loader.nupkg" native/Win32/release/bin/openxr_loader.dll > "$TMP/loader.dll"
    sha_ok "$LOADER_SHA" "$TMP/loader.dll" || die "OpenXR loader checksum mismatch"
    cp "$TMP/loader.dll" "$RUNTIME/openxr_loader_standard.dll"
fi
if ! sha_ok "$OPENVR_SHA" "$RUNTIME/openvr_api.dll"; then
    curl -sSfL --retry 3 -o "$TMP/openvr.dll" "$OPENVR_URL"
    sha_ok "$OPENVR_SHA" "$TMP/openvr.dll" || die "openvr_api.dll checksum mismatch"
    cp "$TMP/openvr.dll" "$RUNTIME/openvr_api.dll"
fi

# ---- version ---------------------------------------------------------------
if [ -n "$VERSION" ]; then
    grep -qF "Log(\"BioshockVR version: $VERSION\");" "$ROOT/BioshockVR/Core/dllmain.cpp" \
        || die "dllmain.cpp does not report version $VERSION"
    for f in README.txt changelog.txt; do
        head -3 "$ROOT/dist/$f" | grep -qxF " BioShock Remastered VR  |  $VERSION" \
            || die "dist/$f header does not say $VERSION"
    done
    [ -s "$ROOT/dist/release-notes-$VERSION.md" ] \
        || die "dist/release-notes-$VERSION.md is missing or empty"
    NAME="BioshockVR_$VERSION"
else
    NAME="BioshockVR_dev-$(git -C "$ROOT" rev-parse --short HEAD)"
fi

# ---- stage -----------------------------------------------------------------
S="$TMP/stage"; mkdir -p "$S/logs"
cp "$BUILD/BioshockVR.dll" "$BUILD/dxgi.dll" "$S/"
cp "$BUILD/openxr_loader.dll" "$S/openxr_loader_steam.dll"
cp "$RUNTIME/openxr_loader_standard.dll" "$RUNTIME/openvr_api.dll" "$S/"
cp "$ROOT"/dist/{Setup.bat,Uninstall.bat,README.txt,changelog.txt} "$S/"
cp "$ROOT/dist/CollectLogs.bat" "$S/logs/"
# The ini ships CRLF; git holds it as LF.
sed 's/\r$//; s/$/\r/' "$ROOT/dist/BioshockVR.ini" > "$S/BioshockVR.ini"
chmod 644 "$S"/*.* "$S"/logs/*

# ---- checks ----------------------------------------------------------------
dlls_of()    { llvm-readobj --coff-imports "$1" | sed -n 's/^  Name: //p'; }
exports_of() { llvm-readobj --coff-exports "$1" | sed -n 's/^  Name: //p' | sort -u; }

# A static xr* import the active loader lacks stops the mod from loading.
llvm-readobj --coff-imports "$S/BioshockVR.dll" \
    | sed -n 's/^  Symbol: \(xr[A-Za-z0-9]*\) .*/\1/p' | sort -u > "$TMP/imports"
[ -s "$TMP/imports" ] || die "found no xr* imports in BioshockVR.dll, the check itself is broken"
for l in openxr_loader_steam.dll openxr_loader_standard.dll; do
    missing="$(exports_of "$S/$l" | comm -23 "$TMP/imports" -)"
    [ -z "$missing" ] || die "BioshockVR.dll imports what $l does not export: $missing"
done

[ "$(dlls_of "$S/dxgi.dll")" = "KERNEL32.dll" ] \
    || die "dxgi.dll must depend on KERNEL32.dll alone, got: $(dlls_of "$S/dxgi.dll")"
for n in CreateDXGIFactory CreateDXGIFactory1 CreateDXGIFactory2 \
         DXGIDeclareAdapterRemovalSupport DXGIGetDebugInterface1; do
    exports_of "$S/dxgi.dll" | grep -qx "$n" || die "dxgi.dll does not export $n"
done
for d in BioshockVR.dll openxr_loader_steam.dll; do
    if dlls_of "$S/$d" | grep -qiE '^(vcruntime|msvcp|ucrtbase|api-ms-win-crt)'; then
        die "$d needs the VC++ redistributable (built /MD?)"
    fi
done

# cmd.exe misreads LF batch files, and Setup embeds both other scripts.
for b in "$S"/*.bat "$S"/logs/*.bat; do
    if grep -qv $'\r$' "$b"; then die "$(basename "$b") has LF line endings"; fi
done
sed -n 's/^::U://p' "$S/Setup.bat" | cmp - "$S/Uninstall.bat" \
    || die "Setup.bat embeds a different Uninstall.bat"
sed -n 's/^::C://p' "$S/Setup.bat" | cmp - "$S/logs/CollectLogs.bat" \
    || die "Setup.bat embeds a different CollectLogs.bat"

# ---- zip -------------------------------------------------------------------
# No openxr_loader.dll in here, ever: Setup.bat creates it.
rm -f "$OUT"/BioshockVR_*.zip
(cd "$S" && bsdtar --format zip -cf "$OUT/$NAME.zip" -- *)
bsdtar -tvf "$OUT/$NAME.zip"
(cd "$OUT" && sha256sum "$NAME.zip")
