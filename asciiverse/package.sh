#!/bin/sh
# Packs Ninuki into its archive for av: dist/ninuki-<target>.tar.gz, with
# the binary, the man page, the licence and the notes.
#
#   asciiverse/package.sh x86_64-unknown-linux-musl
set -eu
cd "$(dirname "$0")/.."
target="$1"
stage="stage/ninuki"
rm -rf "$stage" && mkdir -p "$stage" dist
case "$target" in
  *-windows-*)
    cp out/ninuki.exe COPYING README PATCHES.md "$stage/"
    cp man6/pente.6 "$stage/ninuki.6"
    (cd "$stage" && zip -q -r "../../dist/ninuki-$target.zip" .)
    ls -l dist
    exit 0 ;;
esac
cp out/ninuki COPYING README PATCHES.md "$stage/"
cp man6/pente.6 "$stage/ninuki.6"
tar --owner=0 --group=0 --numeric-owner -czf "dist/ninuki-$target.tar.gz" -C "$stage" . 2>/dev/null \
  || tar -czf "dist/ninuki-$target.tar.gz" -C "$stage" .
ls -l dist
