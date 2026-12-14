#!/bin/sh
# Builds the plugin and the web host and assembles the two mod folders in dist/.
#   sh package.sh            build + assemble
#   sh package.sh --install  also copy both mods into the game's mods folder (game closed)
set -e
cd "$(dirname "$0")"
cmd //c "plugin\\build.cmd" >/dev/null
( cd host && CARGO_BUILD_JOBS=${CARGO_BUILD_JOBS:-4} CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-target} cargo build --release --locked 2>&1 | tail -3 )
rm -rf dist && mkdir -p dist
cp -r mod/dazacode.phone-kit dist/
mkdir -p dist/dazacode.phone-kit/plugins/PhoneKit
cp plugin/out/phone-kit.asi dist/dazacode.phone-kit/plugins/
cp "${CARGO_TARGET_DIR:-host/target}/release/phone-kit-host.exe" dist/dazacode.phone-kit/plugins/PhoneKit/
cp LICENSE-MIT LICENSE-APACHE NOTICE.md dist/dazacode.phone-kit/
for e in dazacode.phone-wallet dazacode.phone-vi-menu; do
  cp -r "examples/$e" dist/
  cp LICENSE-MIT LICENSE-APACHE "dist/$e/"
done
echo "dist/ ready"
if [ "$1" = "--install" ]; then
  tasklist | grep -qi vodka.exe && { echo "close the game first"; exit 1; }
  M="D:/Downloads/GTA6 Build/mods"
  for m in dazacode.phone-kit dazacode.phone-wallet dazacode.phone-vi-menu; do rm -rf "$M/$m"; cp -r "dist/$m" "$M/"; done
  echo "installed into $M"
fi
