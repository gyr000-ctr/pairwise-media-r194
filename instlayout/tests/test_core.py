import math

import pytest

import instlayout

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


A = [('a', 3), ('b', 2), ('c', 4)]


def _i():
    return instlayout.InstLayout(A)

CASES = [
    ('layout_list', lambda: isinstance(_i().layout(), list)),
    ('first_offset', lambda: _i().offset('a') == 0),
    ('all_aligned16', lambda: all(o % 16 == 0 for _, o, _ in _i().layout())),
    ('b_offset', lambda: _i().offset('b') == 16),
    ('c_offset', lambda: _i().offset('c') == 32),
    ('slot_count', lambda: _i().slot('b') == 1),
    ('stride_multiple', lambda: (_i().stride() % 16) == 0),
    ('padding_zero', lambda: _i().padding() == 0),
    ('layout_len', lambda: len(_i().layout()) == 3),
    ('scalar_slot', lambda: (lambda x: x.slot('s') == 1)(instlayout.InstLayout([('s', 1)]))),
    ('bad_empty', lambda: (_i().stride(), _raises(lambda: instlayout.InstLayout([])))[1]),
    ('dup_name', lambda: (_i().stride(), _raises(lambda: instlayout.InstLayout([('a', 1), ('a', 1)])))[1]),
    ('bad_components', lambda: (_i().stride(), _raises(lambda: instlayout.InstLayout([('a', 5)])))[1]),
    ('unknown_attr', lambda: (_i().stride(), _raises(lambda: _i().offset('zz')))[1]),
    ('perf_10k', lambda: _under(lambda: instlayout.InstLayout([('a%d' % i, 1 + (i % 4)) for i in range(10000)]).stride(), 0.2)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
