import math

import pytest

import lighttile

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


def _l():
    return lighttile.LightTile(4, 2)

CASES = [
    ('add_bool', lambda: isinstance(_l().add_light('a', 0, 0, 8, 8), bool)),
    ('build_count', lambda: (_l().add_light('a', 0, 0, 8, 8), _l().build())[1] == 4),
    ('query_hit', lambda: (_l().add_light('a', 0, 0, 8, 8), _l().build(), _l().clusters(1, 1))[2] == ['a']),
    ('cap_enforced', lambda: ([_l().add_light('l%d' % i, 0, 0, 8, 8) for i in range(5)], _l().build(), len(_l().clusters(0, 0)))[2] == 2),
    ('dropped_counts', lambda: ([_l().add_light('l%d' % i, 0, 0, 8, 8) for i in range(5)], _l().build(), _l().dropped())[2] >= 1),
    ('area_order', lambda: (_l().add_light('big', 0, 0, 8, 8), _l().add_light('small', 0, 0, 4, 4), _l().build(), _l().clusters(0, 0))[3] == ['big', 'small']),
    ('tie_name', lambda: (_l().add_light('b', 0, 0, 4, 4), _l().add_light('a', 0, 0, 4, 4), _l().build(), _l().clusters(0, 0))[3] == ['a', 'b']),
    ('outside_empty', lambda: (_l().add_light('a', 0, 0, 4, 4), _l().build(), _l().clusters(99, 99))[2] == []),
    ('dup_add', lambda: (_l().add_light('a', 0, 0, 4, 4), _l().add_light('a', 4, 4, 8, 8))[1] is False),
    ('empty_lid', lambda: (_l().add_light('a', 0, 0, 4, 4), _raises(lambda: _l().add_light('', 0, 0, 4, 4)))[1]),
    ('bad_rect', lambda: (_l().add_light('a', 0, 0, 4, 4), _raises(lambda: _l().add_light('b', 5, 0, 1, 1)))[1]),
    ('bad_cap', lambda: (_l().dropped(), _raises(lambda: lighttile.LightTile(4, 0)))[1]),
    ('bad_tile', lambda: (_l().dropped(), _raises(lambda: lighttile.LightTile(0, 2)))[1]),
    ('empty_build', lambda: _l().build() == 0),
    ('perf_200k', lambda: _under(lambda: ([_l().add_light('l%d' % i, i % 40, i % 40, i % 40 + 20, i % 40 + 20) for i in range(2000)] and [_l().build()] and [_l().clusters(i % 200, i % 200) for i in range(100000)] and 1), 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
