#!/usr/bin/env bash
# Cross-build the mod's three DLLs on Linux with clang-cl + lld-link against the
# MSVC CRT / Windows SDK fetched by xwin (x86):
#   cargo install xwin
#   xwin --accept-license --arch x86 splat --output ~/.xwin
# OpenXR headers come from the system (pacman: openxr).
#
# Usage: tools/build-linux.sh [outdir]      (default: build-linux/)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/build-linux}"
XWIN="${XWIN:-$HOME/.xwin}"
XR_INC="${XR_INC:-/usr/include}"

[ -d "$XWIN/crt/lib/x86" ] || { echo "no xwin sysroot at $XWIN" >&2; exit 1; }
[ -f "$XR_INC/openxr/openxr.h" ] || { echo "no OpenXR headers under $XR_INC" >&2; exit 1; }

# OpenXR include dir must not drag in the rest of /usr/include.
mkdir -p "$OUT/obj" "$OUT/inc"
ln -sfn "$XR_INC/openxr" "$OUT/inc/openxr"

CL=(clang-cl --target=i686-pc-windows-msvc /nologo /O2 /MT /EHsc /std:c++20
    /DWIN32 /DNDEBUG /DUNICODE /D_UNICODE /D_CRT_SECURE_NO_WARNINGS
    -Wno-everything
    /imsvc "$XWIN/crt/include"
    /imsvc "$XWIN/sdk/include/ucrt" /imsvc "$XWIN/sdk/include/um"
    /imsvc "$XWIN/sdk/include/shared"
    /I "$OUT/inc")
LINK=(lld-link /nologo /machine:x86 /dll /safeseh:no
      /libpath:"$XWIN/crt/lib/x86"
      /libpath:"$XWIN/sdk/lib/um/x86" /libpath:"$XWIN/sdk/lib/ucrt/x86")
LIBS=(kernel32.lib user32.lib gdi32.lib shell32.lib advapi32.lib ole32.lib
      psapi.lib d3d11.lib dxgi.lib winmm.lib)

compile() { # name srcfile extra-flags...
    local o="$OUT/obj/$1.obj"; local src="$2"; shift 2
    local lang=(); [[ "$src" == *.c ]] && lang=(/TC)
    "${CL[@]}" "${lang[@]}" "$@" /c "$src" /Fo"$o" >/dev/null
    echo "$o"
}

# ---- BioshockVR.dll --------------------------------------------------------
objs=()
while read -r f; do
    f="${f//\\//}"
    objs+=("$(compile "bvr_$(basename "$f" | tr . _)" "$ROOT/BioshockVR/$f" \
        /I "$ROOT/BioshockVR" /I "$ROOT/third_party/minhook/include" /D_CONSOLE)")
done < <(grep -o -E 'ClCompile Include="[^"]+"' "$ROOT/BioshockVR/BioshockVR.vcxproj" | cut -d'"' -f2)
# MSVC gets openxr_loader.lib from the OpenXR.Loader NuGet package. Here, build an
# import library from the xr* symbols the objects actually reference: stdcall
# decorated (_xrFoo@N) on the link side, plain xrFoo in the DLL (-k).
{
    echo "LIBRARY openxr_loader.dll"; echo "EXPORTS"
    llvm-nm --undefined-only "${objs[@]}" 2>/dev/null \
        | grep -o -E '_xr[A-Za-z0-9]+@[0-9]+' | sort -u | sed 's/^_//'
} > "$OUT/obj/openxr_loader_import.def"
llvm-dlltool -m i386 -k -d "$OUT/obj/openxr_loader_import.def" -l "$OUT/obj/openxr_loader.lib"
"${LINK[@]}" /out:"$OUT/BioshockVR.dll" "${objs[@]}" "${LIBS[@]}" "$OUT/obj/openxr_loader.lib"

# ---- openxr_loader.dll (OpenXR -> OpenVR shim) -----------------------------
objs=()
for f in shim_input shim_main shim_render; do
    objs+=("$(compile "shim_$f" "$ROOT/OpenXRShim/src/$f.cpp" \
        /I "$ROOT/third_party/openvr/headers" /D_CONSOLE)")
done
"${LINK[@]}" /out:"$OUT/openxr_loader.dll" /def:"$ROOT/OpenXRShim/exports.def" "${objs[@]}" "${LIBS[@]}"

# ---- dxgi.dll (proxy loader) -----------------------------------------------
objs=()
for f in dxgi_proxy pch; do
    objs+=("$(compile "dxgi_$f" "$ROOT/dxgiproxy/$f.cpp" \
        /I "$ROOT/dxgiproxy" /DDXGIPROXY_EXPORTS /D_WINDOWS /D_USRDLL)")
done
"${LINK[@]}" /out:"$OUT/dxgi.dll" /def:"$ROOT/dxgiproxy/dxgi.def" "${objs[@]}" "${LIBS[@]}"

rm -f "$OUT"/*.lib "$OUT"/*.exp
ls -l "$OUT"/*.dll
