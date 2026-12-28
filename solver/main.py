# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""Solves the hacking puzzle that is open on the screen.

  python solver/main.py              wait: F8 in the game solves the open puzzle (this is what the .cmd file starts)
  python solver/main.py look         read the puzzle once and print it. Never touches the mouse
  python solver/main.py solve        solve the open puzzle once

It works only while Roblox or the practice page is the active window, clicks only on input boxes it has just seen, and checks
the numbers after every click. It stops at once when T or F6 is pressed, the mouse is moved by hand, another window becomes
active or the puzzle disappears."""
import argparse, json, os, sys, time
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader as R
from formulas import Solver

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(HERE, "logs")
WAIT = 0.8                                   # seconds to wait for a number to change
GAP = 0.17                                   # seconds from press to press: the game ignored a second click after 0.08


class Stop(Exception):
    pass


class Puzzle:
    """the puzzle on the screen, as formulas.Solver wants it"""
    def __init__(self, screen, gap=GAP, log=False):
        self.s, self.gap, self.log = screen, gap, log
        self.lay = self.maybe = self.at = self.im = self.win = None
        self.small = False                   # a puzzle is there, but a target number cannot be read
        self.pressed, self.count, self.locked_names, self.t0 = -9.0, 0, set(), screen.clock()

    # ---- looking
    def look(self):
        win = self.s.window()
        if win is None:
            return None
        if self.lay is None or win != self.win:
            self.win, self.lay = win, None
            im = self.s.grab(win)
            new = R.layout(im) if im is not None else None
            if not R.same(new, self.maybe):             # the boxes must stand still: the puzzle fades in
                self.maybe = new
                return None
            self.lay = new
        x0, y0, x1, y1 = self.lay["rect"]
        im = self.s.grab((win[0] + x0, win[1] + y0, win[0] + x1, win[1] + y1))
        if im is None:
            return None
        self.im = im
        st = R.read(im, self.lay, cut=True)
        self.small = st is not None and None in st["targets"]
        return None if st is None or None in list(st["inputs"].values()) + st["targets"] else st

    def steady(self, seconds=WAIT, ok=lambda st: True):
        """the first reading that fits ok() and is the same twice. An output that cannot be read (very long numbers in a
        small window) is given a little more time, then it stays None"""
        t0 = self.s.clock()
        before = None
        while self.s.clock() < t0 + seconds:
            st = self.look()
            now = st and (st["inputs"], st["outputs"])
            if st and ok(st) and now == before and (None not in st["outputs"] or self.s.clock() > t0 + min(0.3, seconds / 2)):
                return st
            before = now
            self.s.sleep(0.008)
        return None

    def start(self, seconds=2.0):
        """True when a puzzle is there"""
        st = self.steady(seconds)
        if st is None:
            return False
        self.names, self.locked_names = list(st["inputs"]), set(st["locked"])
        self.take(st)
        self.note("start")
        return True

    def missing(self):
        return ("There is a puzzle, but one of its numbers is too small to read. Make the window larger." if self.small else
                "No puzzle found. The game has to be the active window, with the puzzle open and nothing in front of it.")

    def take(self, st):
        self.st, self.x = st, tuple(st["inputs"].values())
        self.outputs, self.targets = tuple(st["outputs"]), tuple(st["targets"])
        self.locked = {self.names.index(k) for k in self.locked_names}

    def note(self, what):
        st = self.st
        shown = lambda v: " ".join("?" if a is None else str(a) for a in v)
        print(f"{self.s.clock() - self.t0:6.2f} s  {what:6s} " + " ".join(f"{k}={v}{'*' if k in self.locked_names else ''}" for k, v in st["inputs"].items())
              + f"   now {shown(st['outputs'])}   wanted {shown(st['targets'])}", flush=True)
        if self.log:
            os.makedirs(LOGS, exist_ok=True)
            day = time.strftime("%Y-%m-%d")
            with open(os.path.join(LOGS, day + ".jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps({"t": round(self.s.clock() - self.t0, 3), "after": what, **{k: st[k] for k in ("inputs", "outputs", "targets", "locked")}, "sure": round(st["sure"], 2)}) + "\n")
            if what in ("start", "end") and self.im is not None:
                cv2.imencode(".png", self.im)[1].tofile(os.path.join(LOGS, time.strftime("%Y-%m-%d_%H-%M-%S_") + what + ".png"))

    # ---- clicking
    def guard(self):
        if self.s.panic():
            raise Stop("stopped with T or F6")
        if not self.s.in_front():
            raise Stop("stopped: the game is not the active window any more")
        if self.at is not None and max(abs(a - b) for a, b in zip(self.s.cursor(), self.at)) > 12:
            raise Stop("stopped: the mouse was moved by hand")

    def click(self, i, d):
        """one click on input number i (d: +1 left, -1 right) with all checks"""
        name, st = self.names[i], self.st
        x, y, w, h = self.lay["screen"][name]
        spot = (round(self.win[0] + x + 0.78 * w), round(self.win[1] + y + 0.80 * h))       # beside the digit, inside the box
        self.guard()
        if self.at != spot:
            self.s.move(*spot)
            self.at = spot
            self.guard()
        want, new = (self.x[i] + d) % 10, None
        for again in (False, True):
            self.s.sleep(max(0.0, self.pressed + self.gap - self.s.clock()))
            self.guard()
            self.pressed = self.s.clock()
            self.s.press(d > 0)
            self.count += 1
            new = self.steady(ok=lambda q: q["inputs"][name] == want or set(q["locked"]) - self.locked_names)
            if new or again:
                break
            now = self.steady(0.3)           # once more only if really nothing happened
            if now is None or now["inputs"] != st["inputs"]:
                break
        if new is None:
            raise Stop(f"stopped: box {name} did not change to {want} (puzzle closed, or a number cannot be read)")
        self.locked_names |= set(new["locked"])
        self.take(new)
        self.note(name + ("+" if d > 0 else "-"))


def solve(p):
    """plays an open puzzle to the end. True when solved"""
    try:
        s = Solver(p, say=lambda t: print("          " + t, flush=True))
        ok = s.play()
        why = "SOLVED" if ok else f"no formula found after {s.clicks} clicks"
    except (Stop, OSError) as e:
        ok, why = False, str(e)
    if p.log:
        p.note("end")
    print(f"{why}. {p.count} clicks in {p.s.clock() - p.t0:.1f} s\n", flush=True)
    return ok


def watch(s, key, gap, log):
    print(f"Ready. Open a puzzle in Isle (or practice.html) and press {key}.\nT, F6 or moving the mouse stops it. Close this window to quit.\n", flush=True)
    while True:
        s.sleep(0.02)
        if not (s.key(key) and s.in_front()):
            continue
        while s.key(key):
            s.sleep(0.02)
        p = Puzzle(s, gap, log)
        if p.start():
            solve(p)
        else:
            print(p.missing() + "\n", flush=True)


def main(argv=None, screen=None):
    a = argparse.ArgumentParser(description="Solves the hacking puzzle of the Roblox game Isle that is open on the screen.")
    a.add_argument("what", nargs="?", default="watch", choices=["watch", "solve", "look"])
    a.add_argument("--key", default="F8", choices=[f"F{i}" for i in range(1, 13) if i != 6], help="key that starts the solver (default F8)")
    a.add_argument("--gap", type=float, default=GAP, help="seconds between two clicks (default 0.17). Try 0.25 when the game ignores clicks")
    a.add_argument("--log", action="store_true", help="save readings and two pictures of each puzzle in the folder logs, on this computer only")
    a.add_argument("--wait", type=float, default=20, help="look, solve: seconds to wait for a puzzle")
    o = a.parse_args(argv)
    if screen is None:
        if sys.platform != "win32":
            raise SystemExit("The solver needs Windows. The practice page (practice.html) works everywhere.")
        from screen import Screen
        screen = Screen()
    if o.what == "watch":
        return watch(screen, o.key, o.gap, o.log)
    p, end = Puzzle(screen, o.gap, o.log), screen.clock() + o.wait
    print("Looking for a puzzle in the active window ...", flush=True)
    while screen.clock() < end:
        if screen.in_front() and p.start(1.0):
            return 0 if o.what == "look" or solve(p) else 2
        screen.sleep(0.05)
    print(p.missing())
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
