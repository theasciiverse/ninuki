# Asciiverse changes

**Ninuki is William Shubert's pente 2.2.5**, the same program Debian and
Ubuntu ship as the package `pente` (`/usr/games/pente`, packaged since
1996, now salsa.debian.org/games-team/pente). In the Asciiverse catalog it
is listed as Ninuki, after Ninuki-renju, the Japanese game of five in a
row with captures that has the same rules (a Ninuki Renju Sha played it in
Japan from 1923 to 1940; renju.se/rif/pente.htm), because PENTE is a
registered trademark (US 1118316) for the board game. The program and its
rules are Shubert's, unchanged.

## History in this repository

1. `pente 2.2.5` (tag `2.2.5`): Shubert's release of 2001-08-01, unchanged:
   Debian's `pente_2.2.5.orig.tar.gz`, sha256
   `bcd2a43d512d23cd73f0ee3c3378c540189b823d49d99937e4e364b97b84a14e`.
2. Debian's four patches from 2.2.5-11, one commit each with their own
   authors (tag `debian/2.2.5-11`): fix-configure, support-sound-again,
   debug-symbols, cross. Debian's packaging repo is the `debian` remote.
3. Ours, below.

## Changes

- **Builds on macOS**: `wmslib/src/wms.h` declares `memmove` itself unless
  `HAVE_MEMMOVE` is set, and configure never sets it. macOS's `string.h`
  makes `memmove` a fortify macro, so that declaration did not compile there
  (`unknown type name '__builtin_object_size'`). `asciiverse/build.sh` sets
  `HAVE_MEMMOVE=1` on macOS; no source file changed.
- **Builds without X11**: `wmslib/src/abut/abut.c` and `msg.c` were the only
  files of the X button library not wrapped in `#ifdef X11_DISP` like the
  other 21, so a curses-only build failed. Now guarded the same way.
- **The name on screen is Ninuki**: the version line, the side panel, the
  start-up notice and the program's messages (`ninuki: ...`) in `cio.c`,
  `textio.c` and `pente.c`. Credits to William Shubert stay as they are.
  The settings file keeps its name, `~/.pente.ad`, so it is shared with
  Debian's `pente`.
- **Windows** (x64 and ARM64), each under `_WIN32`: Windows has no
  `fork()`, so the computer player runs in a thread of its own instead of
  a child process, over the same pipes (`_pipe()`), and returns instead
  of exiting when its pipe closes; a new game waits for the thread to
  finish the move it is thinking about instead of killing it
  (`src/comp/spawn.c`). Stealth mode (X11 only) does nothing there
  (`pente.c`). The curses interface starts without `TERM`, which Windows
  consoles do not set (`cio.c`). `~` in the settings file's name is
  `%APPDATA%\ninuki` (`wmslib/src/wms/clp.c`). Stand-ins for
  `sys/ioctl.h`, `sys/wait.h` and `sys/resource.h`, which nothing uses
  without X11 or sound, are in `asciiverse/win-include/`.

## Building

`asciiverse/build.sh` regenerates `configure` with today's autoconf, as
Debian does (the 2001 script's compiler test fails on current GCC), and
builds the curses and text interfaces into `out/ninuki` (`STATIC=1` in
Alpine for the static musl binary, `CURSES=ncurses` on macOS).
`asciiverse/package.sh <target>` makes the av archive;
`.github/workflows/release.yml` builds Linux x86_64 and aarch64 and macOS
on a `v<version>-av.<n>` tag, with .deb, .rpm, .apk and Arch packages named
`ninuki` (`asciiverse/nfpm.yaml`), so they never collide with Debian's
`pente`. Windows x64 and ARM64 (from v2.2.5-av.4): MSYS2 with clang, against
PDCurses 3.9 (`asciiverse/win-pdcurses.sh`, also handed to configure as
`libcurses.a`), linked statically, `ninuki.exe` in a .zip. Both Macs
build on the Intel runner, arm64 as a cross build (`CONFIGURE_HOST`, so
configure does not run what it compiles).

The catalog preview, `asciiverse/ninuki.cast`, is recorded by
`asciiverse/record-preview.py`: asciinema in tmux, with a small player that
reads the board and plays against the computer at a person's pace.
