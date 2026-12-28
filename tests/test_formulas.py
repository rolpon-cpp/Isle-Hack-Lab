# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""The formula finder on hacks that were played for real, and on readings that once broke it"""
import itertools, os, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench as B
import formulas as S


@pytest.mark.parametrize("name,x,targets,f", B.KNOWN, ids=[k[0] for k in B.KNOWN])
def test_known_hacks(name, x, targets, f):
    ok, clicks, seconds = B.run(f, x, targets)
    assert ok and clicks <= 35 and seconds < 3


def test_all_test_digits_even():
    """common factors were divided out too early"""
    f = lambda a, b, c, d: (4*c*(b - a + 1) - d - 5, 2*c*(2*d*b*a)**2 - 12)
    assert B.run(f, (5, 7, 6, 8), f(6, 4, 3, 5))[0]


def test_values_0_and_1_end():
    """they are their own squares: the search for squares in squares never ended"""
    f = lambda a, b, c: ((a - b)**2 + c,)
    assert B.run(f, (1, 1, 1), f(4, 5, 6))[0]


def test_free_solve():
    f = B.KNOWN[5][3]
    for when in range(1, 24):
        assert B.run(f, (5, 1, 0, 6, 5), (151, 3), fill=(when, 0, 3))[0]


def test_numbers_that_cannot_be_read():
    """long outputs are missing or wrong: the other readings have to be enough"""
    _, x, targets, f = B.KNOWN[-1]

    def blurred(*v):
        a, b = f(*v)
        return (None if abs(a) >= 10 ** 10 else a // 10 if abs(a) >= 10 ** 9 else a), b
    ok, clicks, _ = B.run(blurred, x, targets)
    assert ok and clicks <= 60


@pytest.mark.parametrize("which", range(5))
def test_digit_filled_in_before_that_box_was_tested(which):
    """the formula could not be found any more, because this input never changed alone"""
    for name, x, targets, f in B.KNOWN:
        if which < len(x) >= 4:
            sol = next(v for v in itertools.product(range(10), repeat=len(x)) if f(*v) == targets)
            for when in (1, 2, 5, 9, 14):
                assert B.run(f, x, targets, fill=(when, which, sol[which]))[0], (name, when)
