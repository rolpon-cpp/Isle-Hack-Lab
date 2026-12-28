# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""Numbers of any length and puzzles in any size"""
import random
import numpy as np
import pytest
from drawing import FORMULA, GREEN, Game, number
import reader as R


def one(text, w=104, h=104, red=0.0):
    im = np.zeros((h + 20, w + 20, 3), np.uint8)
    im[6:h + 14, 6:w + 14] = GREEN
    im[10:h + 10, 10:w + 10] = number(text, w, h)
    im = (im * (1 - red) + np.array((0, 0, 110)) * red).astype(np.uint8)
    return R.read_number(im, (10, 10, w, h, "green"))[0]


@pytest.mark.parametrize("red", [0.0, 0.2])
@pytest.mark.parametrize("length", range(1, 13))
def test_every_length(length, red):
    r, unread = random.Random(length), 0
    for k in range(60):
        n = r.randint(10 ** (length - 1) if length > 1 else 0, 10 ** length - 1) * (-1 if k % 3 == 0 else 1)
        got = one(str(n), red=red)
        assert got in (n, None)              # never a wrong number
        unread += got is None
    assert unread <= 1


SIZES = [(3840, 2160), (2560, 1440), (1920, 1080), (1680, 1050), (1600, 900), (1366, 768), (1280, 720), (1024, 768), (3440, 1440), (2560, 1080), (3840, 1080), (1200, 1000)]


@pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
def test_every_screen(size):
    r = random.Random(size[0])
    for _ in range(12):
        v, goal = [r.randint(0, 9) for _ in range(5)], [r.randint(0, 9) for _ in range(5)]
        g = Game(v, goal, size=size, red=r.choice((0, 0.2)))
        q = R.read(g.grab(g.window()))
        assert q and list(q["inputs"].values()) == v, (v, q)
        for got, true in zip(q["outputs"] + q["targets"], FORMULA(*v) + FORMULA(*goal)):
            assert got == true


def test_no_puzzle():
    r = np.random.default_rng(0)
    assert R.read(np.zeros((1080, 1920, 3), np.uint8)) is None
    assert R.read(r.integers(0, 255, (600, 800, 3), np.uint8)) is None
    assert R.read(np.full((600, 800, 3), 255, np.uint8)) is None
