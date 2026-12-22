#!/bin/sh
# Builds phone-kit.asi and the paths test on Linux with clang-cl and the MSVC CRT + Windows SDK that
# cargo-xwin downloads (XWIN, default ~/.cache/cargo-xwin/xwin). Runs the test with $WINE when set.
# Output: plugin/out/phone-kit.asi, plugin/out/paths_test.exe
set -eu
here=$(cd "$(dirname "$0")" && pwd)
xwin=${XWIN:-$HOME/.cache/cargo-xwin/xwin}
[ -d "$xwin/crt" ] && [ -d "$xwin/sdk" ] || { echo "no MSVC CRT/SDK in $xwin (run cargo xwin once)" >&2; exit 1; }
mkdir -p "$here/out"
set -- /nologo /O2 /W4 /WX /std:c11 /MT /D_CRT_SECURE_NO_WARNINGS --target=x86_64-pc-windows-msvc \
    -imsvc "$xwin/crt/include" -imsvc "$xwin/sdk/include/ucrt" -imsvc "$xwin/sdk/include/um" \
    -imsvc "$xwin/sdk/include/shared" -fuse-ld=lld-link
libs="/libpath:$xwin/crt/lib/x86_64 /libpath:$xwin/sdk/lib/um/x86_64 /libpath:$xwin/sdk/lib/ucrt/x86_64"
clang-cl "$@" /LD /I "$here/third_party/vise-sdk/include" "$here/src/phone_kit.c" \
    /Fo"$here/out/" /Fe"$here/out/phone-kit.asi" /link /DLL $libs kernel32.lib user32.lib
clang-cl "$@" "$here/tests/paths_test.c" /Fo"$here/out/" /Fe"$here/out/paths_test.exe" \
    /link $libs kernel32.lib shell32.lib
rm -f "$here/out/phone-kit.exp" "$here/out/phone-kit.lib" "$here/out/"*.obj
echo "built $here/out/phone-kit.asi"
[ -z "${WINE:-}" ] || "$WINE" "$here/out/paths_test.exe"
