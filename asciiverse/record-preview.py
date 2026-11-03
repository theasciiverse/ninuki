#!/usr/bin/env python3
"""Records the catalog preview, asciiverse/ninuki.cast, to hub/RECORDING.md
(100x30): the start-up notice, then a game of a player against the computer
at level 3, the player moving at a person's pace (the computer answers at
once, so two computers would finish a game in a second).

asciinema runs in a detached 100x30 tmux pane. The player is this script:
it reads the board and the cursor from tmux, picks a point (the centre
first, then a stone four to the right as the opening rule asks for at
least three, then the empty point that makes its longest line), walks the
cursor there with I/J/K/M and places the stone with Space. A throwaway
HOME keeps the recording machine out of it.

    asciiverse/package.sh x86_64-unknown-linux-musl && asciiverse/record-preview.py
"""
import os, shutil, subprocess, sys, tarfile, tempfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "asciiverse", "ninuki.cast")
ARCHIVE = os.path.join(HERE, "dist", "ninuki-x86_64-unknown-linux-musl.tar.gz")
S = "ninuki-rec"
COLS = "ABCDEFGHJKLMNOPQRST"  # no I, as on a go board
LENGTH = 34  # seconds of play after the start


def tmux(*a):
    return subprocess.run(["tmux", *a], capture_output=True, text=True).stdout


def screen():
    return tmux("capture-pane", "-p", "-t", S).splitlines()


def board():
    """{(col, row): '#', 'O' or '.'} from the curses board, col 0 = A."""
    lines, b = screen(), {}
    for r in range(1, 20):
        y = 2 + (19 - r)
        if y >= len(lines):
            continue
        for c in range(19):
            x = 21 + 2 * c
            b[(c, r)] = lines[y][x] if x < len(lines[y]) else "."
    return b


def cursor():
    x, y = map(int, tmux("display", "-p", "-t", S, "#{cursor_x} #{cursor_y}").split())
    return (x - 21) // 2, 19 - (y - 2)


def line_len(b, p, me="#"):
    best = 0
    for dc, dr in ((1, 0), (0, 1), (1, 1), (1, -1)):
        n = 1
        for s in (1, -1):
            c, r = p[0] + s * dc, p[1] + s * dr
            while b.get((c, r)) == me:
                n, c, r = n + 1, c + s * dc, r + s * dr
        best = max(best, n)
    return best


def choose(b):
    mine = [p for p, v in b.items() if v == "#"]
    if not mine:
        return (9, 10)  # K10, the centre
    if len(mine) == 1:
        # the opening rule wants the second stone three points or more away
        return next(p for p in ((13, 10), (5, 10), (9, 14), (9, 6)) if b.get(p) == ".")
    empty = [p for p, v in b.items() if v == "."]
    near = [p for p in empty if any(b.get((p[0] + dc, p[1] + dr), ".") in "#O"
                                    for dc in (-1, 0, 1) for dr in (-1, 0, 1) if dc or dr)]
    # make the longest own line, then block the computer's, nearer the centre first
    return max(near or empty, key=lambda p: (line_len(b, p), line_len(b, p, "O"),
                                             -abs(p[0] - 9) - abs(p[1] - 10)))


def walk(target):
    for _ in range(60):
        c, r = cursor()
        if (c, r) == target:
            return
        key = "k" if c < target[0] else "j" if c > target[0] else "i" if r < target[1] else "m"
        tmux("send-keys", "-t", S, "-l", key)
        time.sleep(0.09)


def main():
    tmp = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmp, "game"))
        os.makedirs(os.path.join(tmp, "home"))
        with tarfile.open(ARCHIVE) as t:
            t.extractall(os.path.join(tmp, "game"), filter="data")
        if os.path.exists(OUT):
            os.remove(OUT)
        cmd = (f"env -i PATH=/usr/bin:/bin HOME={tmp}/home USER=player LOGNAME=player "
               "TERM=xterm-256color COLORTERM=truecolor LANG=C.UTF-8 "
               "asciinema rec --window-size 100x30 --idle-time-limit 2 "
               "--capture-env TERM,COLORTERM,LANG --title Ninuki "
               f"--command ./ninuki {OUT}")
        tmux("new-session", "-d", "-s", S, "-x", "100", "-y", "30", "-c", os.path.join(tmp, "game"), cmd)
        time.sleep(4.5)
        for answer in ("0", "3"):  # player 1 a person, player 2 the computer at level 3
            tmux("send-keys", "-t", S, "-l", answer)
            tmux("send-keys", "-t", S, "Enter")
            time.sleep(0.7)
        start = time.time()
        while time.time() - start < LENGTH:
            if any("wins" in l or "won" in l for l in screen()):
                time.sleep(3)
                break
            target = choose(board())
            walk(target)
            time.sleep(0.35)
            tmux("send-keys", "-t", S, "-l", " ")
            time.sleep(1.4)
        tmux("send-keys", "-t", S, "-l", "q")
        time.sleep(1)
        tmux("send-keys", "-t", S, "-l", "y")
        time.sleep(1.5)
    finally:
        tmux("kill-session", "-t", S)
        shutil.rmtree(tmp, ignore_errors=True)
    print(OUT, os.path.getsize(OUT) if os.path.exists(OUT) else "missing")


if __name__ == "__main__":
    sys.exit(main())
