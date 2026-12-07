import math

import pytest

import atlaspack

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


def _a():
    return atlaspack.AtlasPack(64)

CASES = [
    ('add_bool', lambda: isinstance(_a().add('r1', 10, 10), bool)),
    ('placed_tuple', lambda: (_a().add('r1', 10, 10), _a().placed('r1'))[1] is not None),
    ('first_origin', lambda: (_a().add('r1', 10, 10), _a().placed('r1'))[1] == (0, 0)),
    ('same_shelf', lambda: (_a().add('r1', 10, 10), _a().add('r2', 10, 8), _a().placed('r2'))[2] == (10, 0)),
    ('taller_new_shelf', lambda: (_a().add('r1', 10, 10), _a().add('r2', 10, 12), _a().shelves())[2] == 2),
    ('utilization', lambda: (_a().add('r1', 32, 16), abs(_a().utilization() - 0.125) < 1e-9)[1]),
    ('unknown_none', lambda: _a().placed('zz') is None),
    ('dup_add', lambda: (_a().add('r1', 4, 4), _a().add('r1', 4, 4))[1] is False),
    ('empty_id', lambda: (_a().add('r1', 4, 4), _raises(lambda: _a().add('', 4, 4)))[1]),
    ('bad_size', lambda: (_a().add('r1', 4, 4), _raises(lambda: _a().add('r2', 0, 4)))[1]),
    ('too_wide', lambda: (_a().add('r1', 4, 4), _a().add('r2', 99, 4))[1] is False),
    ('no_overlap', lambda: (_a().add('r1', 8, 8), _a().add('r2', 8, 8), _a().placed('r2'))[2] == (8, 0)),
    ('shelf_height', lambda: (_a().add('r1', 8, 8), _a().add('r2', 8, 4), _a().add('r3', 8, 9), _a().shelves())[3] == 2),
    ('bad_width', lambda: (_a().shelves(), _raises(lambda: atlaspack.AtlasPack(0)))[1]),
    ('perf_200k', lambda: _under(lambda: [_a().add('r%d' % i, 4 + (i % 8), 4 + (i % 5)) for i in range(100000)], 0.15)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
