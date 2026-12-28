# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""The whole solver against a drawn puzzle: no screen, no mouse, no game"""
import sys
import pytest
from bench import KNOWN
from drawing import Game
import main as M


def play(g, *args):
    return M.main(["solve", "--wait", "3", *args], screen=g)


SIZES = [((2560, 1440), (0, 0)), ((3840, 2160), (0, 0)), ((1920, 1080), (-1920, 0)), ((1366, 768), (0, 0)), ((1000, 640), (300, 200)), ((3440, 1440), (0, 0)), ((1024, 768), (0, -768))]


@pytest.mark.parametrize("size,at", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
def test_solves_on_every_screen(size, at):
    g = Game((7, 7, 9, 7, 1), size=size, at=at, red=0.15)
    assert play(g) == 0 and g.f(*g.v) == g.target and len(g.sent) < 40


@pytest.mark.parametrize("name,x,targets,f", KNOWN, ids=[k[0] for k in KNOWN])
def test_real_hacks_on_a_small_laptop(name, x, targets, f):
    import itertools
    goal = next(v for v in itertools.product(range(10), repeat=len(x)) if f(*v) == targets)
    g = Game(x, goal, size=(1366, 768), formula=f)
    assert play(g) == 0 and f(*g.v) == targets


def test_look_never_clicks():
    g = Game((7, 7, 9, 7, 1))
    assert M.main(["look", "--wait", "3"], screen=g) == 0 and g.sent == [] and g.pos == (5, 5)


@pytest.mark.parametrize("fault", ["key", "focus", "mouse", "closed", "dead"])
def test_stops(fault):
    g = Game((7, 7, 9, 7, 1))
    real = g.press

    def press(left):
        real(left)
        if len(g.sent) == 2:
            if fault == "key": g.stop = True
            if fault == "focus": g.front = False
            if fault == "mouse": g.pos = (900, 300)
            if fault == "closed": g.open = False
            if fault == "dead": g.dead = True
    g.press = press
    assert play(g) == 2
    assert len(g.sent) <= (4 if fault == "dead" else 3)      # one retry when nothing happened


@pytest.mark.parametrize("when", [0.4, 1.0, 1.7, 2.6])
def test_the_game_fills_in_a_digit(when):
    g = Game((7, 7, 9, 7, 1))
    g.fill = (when, 4, 2)
    assert play(g) == 0 and g.f(*g.v) == g.target


def test_says_when_the_window_is_too_small(capsys):
    g = Game((3, 1, 5, 4, 4), (9, 9, 9, 9, 9), size=(520, 300), formula=lambda a, b, c, d, e: (a * b * c * d * e * 7919 * 104729 + 1, a + b))
    assert play(g) == 1 and g.sent == []
    assert "larger" in capsys.readouterr().out


def test_no_puzzle():
    g = Game((1, 2, 3, 4, 5))
    g.open = False
    assert play(g) == 1 and g.sent == []


def test_nothing_is_saved_without_asking(tmp_path, monkeypatch):
    monkeypatch.setattr(M, "LOGS", str(tmp_path / "logs"))
    play(Game((7, 7, 9, 7, 1)))
    assert not (tmp_path / "logs").exists()
    play(Game((7, 7, 9, 7, 1)), "--log")
    assert len(list((tmp_path / "logs").iterdir())) >= 2


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_mouse_coordinates_on_several_monitors():
    from screen import absolute
    area = (-1920, -200, 1920 + 2560, 1640)
    for x, y in ((-1920, -200), (0, 0), (2559, 1439), (-1, 700), (1234, 567)):
        a = absolute(x, y, area)
        assert tuple(v * n // 65536 + o for v, n, o in zip(a, area[2:], area[:2])) == (x, y)
