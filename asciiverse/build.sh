#!/bin/sh
# Builds Ninuki (William Shubert's pente 2.2.5) into out/ninuki: the curses
# and text interfaces only, no X11. Works in a copy of the tree under
# out/build, because upstream's Makefile builds in place. As Debian does,
# configure is regenerated with today's autoconf first (the 2001 script's
# own compiler test fails on current GCC).
#
#   asciiverse/build.sh                # Linux (ncursesw)
#   STATIC=1 asciiverse/build.sh       # Alpine: static musl binary
#   CURSES=ncurses asciiverse/build.sh # macOS (the system's ncurses)
set -eu
cd "$(dirname "$0")/.."
build=out/build
if [ -n "${MSYSTEM:-}" ]; then
  # Windows (MSYS2): PDCurses, built here and linked statically, also as
  # libcurses.a so configure's curses check finds it; the computer player
  # is a thread there (src/comp/spawn.c)
  sh asciiverse/win-pdcurses.sh
  pdc=$(cygpath -m "$PWD/build/pdcurses")
  mkdir -p build/pdclib && cp "$pdc/pdcurses.a" build/pdclib/libcurses.a
  rm -rf "$build" out/ninuki.exe && mkdir -p "$build"
  tar -cf - --exclude=./out --exclude=./.git --exclude=./dist --exclude=./stage --exclude=./build . | tar -xf - -C "$build"
  winc=$(cygpath -m "$PWD/asciiverse/win-include")
  lib=$(cygpath -m "$PWD/build/pdclib")
  cd "$build"
  autoconf 2>/dev/null
  LDFLAGS="-L$lib -static" CC="${CC:-cc} -std=gnu11 -I$pdc -I$winc -DPDC_WIDE -DPDC_FORCE_UTF8" \
    ./configure --without-x --target=win >/dev/null
  make LFLAGS="-L$PWD/wmslib -lwms-win $pdc/pdcurses.a -static -s" >/dev/null
  cp pente-win.exe ../ninuki.exe
  echo "built ninuki.exe"
  exit 0
fi
rm -rf "$build" out/ninuki && mkdir -p "$build"
tar -cf - --exclude=./out --exclude=./.git --exclude=./dist --exclude=./stage . | tar -xf - -C "$build"
cd "$build"
autoconf 2>/dev/null
# wms.h declares memmove itself unless HAVE_MEMMOVE, which configure never
# sets; macOS's string.h makes memmove a fortify macro, so that declaration
# fails to compile there. Every system has memmove now. It rides on CC,
# because configure sets CFLAGS itself and ignores the environment's.
[ "$(uname)" = Darwin ] && export CC="${CC:-cc} -DHAVE_MEMMOVE=1"
# CONFIGURE_HOST: a cross build (macOS arm64 on the Intel runner), so
# configure does not try to run what it compiles
./configure --without-x ${CONFIGURE_HOST:+--host=$CONFIGURE_HOST} >/dev/null
sys=$(sed -n 's/^SYSTEM_TYPE *= *//p' Makefile)
# upstream links -lcurses -ltermcap; one curses library is all it needs
lflags="-L$PWD/wmslib -lwms-$sys -l${CURSES:-ncursesw} -lm"
[ -n "${STATIC:-}" ] && lflags="$lflags -static -s"
make LFLAGS="$lflags" >/dev/null
cp "pente-$sys" ../ninuki
echo "built ninuki"
