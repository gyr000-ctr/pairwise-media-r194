import math

import pytest

import rtalias

def _raises(fn):
    try:
        fn()
    except Exception:
        return True
    return False


def _under(fn, limit):
    import time
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) <= limit


def _r():
    return rtalias.RtAlias(4)

CASES = [
    ('acquire_tuple', lambda: isinstance(_r().acquire(16, 16), tuple)),
    ('first_size', lambda: (_r().acquire(16, 16), _r().acquire(16, 16)[1:])[1] == (16, 16)),
    ('footprint_exact', lambda: (_r().acquire(16, 16), _r().footprint(0))[1] == (16, 16)),
    ('alias_small', lambda: (lambda x: (x.acquire(16, 16), x.release(0), x.acquire(8, 8))[2][1:])(rtalias.RtAlias(2)) == (16, 16)),
    ('alias_counted', lambda: (lambda x: (x.acquire(16, 16), x.release(0), x.acquire(8, 8), x.aliased())[3])(rtalias.RtAlias(2)) == 1),
    ('footprint_kept', lambda: (lambda x: (x.acquire(16, 16), x.release(0), x.acquire(8, 8), x.footprint(0))[3])(rtalias.RtAlias(2)) == (16, 16)),
    ('closest_area', lambda: (lambda x: (x.acquire(32, 32), x.acquire(16, 16), x.release(0), x.release(1), x.acquire(10, 10))[4][1:])(rtalias.RtAlias(2)) == (16, 16)),
    ('release_true', lambda: (_r().acquire(8, 8), _r().release(0))[1] is True),
    ('release_twice', lambda: (_r().acquire(8, 8), _r().release(0), _r().release(0))[2] is False),
    ('cap_limits', lambda: ([_r().acquire(8, 8) for _ in range(4)], _r().acquire(400, 400))[1] is None),
    ('bad_size', lambda: (_r().acquire(8, 8), _raises(lambda: _r().acquire(0, 8)))[1]),
    ('unknown_release', lambda: (_r().acquire(8, 8), _r().release(99))[1] is False),
    ('bad_cap', lambda: (_r().acquire(8, 8), _raises(lambda: rtalias.RtAlias(0)))[1]),
    ('same_size_reuse', lambda: (lambda x: (x.acquire(8, 8), x.release(0), x.acquire(8, 8))[2][1:])(rtalias.RtAlias(2)) == (8, 8)),
    ('perf_200k', lambda: _under(lambda: [(_r().acquire(8, 8), _r().release(i % 4)) for i in range(100000)], 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
