import math

import pytest

import portalcone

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


_STATE = {"pc": None}


def _p():
    # 同一用例内的多次 _p() 必须落在同一个实例上（用例间由 test_spec 重置）。
    if _STATE["pc"] is None:
        _STATE["pc"] = portalcone.PortalCone(120.0)
    return _STATE["pc"]

CASES = [
    ('add_bool', lambda: isinstance(_p().add_room('a'), bool)),
    ('portal_ok', lambda: (_p().add_room('a'), _p().add_room('b'), _p().add_portal('p1', 'a', 'b', 0.0))[2] is True),
    ('in_cone', lambda: (_p().add_room('a'), _p().add_room('b'), _p().add_portal('p1', 'a', 'b', 0.0), _p().visible('a', 0.0))[3] == ['a', 'b']),
    ('out_cone', lambda: (_p().add_room('a'), _p().add_room('b'), _p().add_portal('p1', 'a', 'b', 90.0), _p().visible('a', 0.0))[3] == ['a']),
    ('room_itself', lambda: (_p().add_room('a'), _p().visible('a', 0.0))[1] == ['a']),
    ('depth_start', lambda: (_p().add_room('a'), _p().depth('a'))[1] == 0),
    ('depth_one', lambda: (_p().add_room('a'), _p().add_room('b'), _p().add_portal('p1', 'a', 'b', 0.0), _p().depth('b'))[3] == 1),
    ('chain_heading', lambda: (_p().add_room('a'), _p().add_room('b'), _p().add_room('c'), _p().add_portal('p1', 'a', 'b', 0.0), _p().add_portal('p2', 'b', 'c', 45.0), _p().visible('a', 0.0))[5] == ['a', 'b', 'c']),
    ('blocked_chain', lambda: (_p().add_room('a'), _p().add_room('b'), _p().add_room('c'), _p().add_portal('p1', 'a', 'b', 0.0), _p().add_portal('p2', 'b', 'c', 170.0), _p().visible('a', 0.0))[5] == ['a', 'b']),
    ('rooms_count', lambda: (_p().add_room('a'), _p().add_room('b'), _p().rooms())[2] == 2),
    ('dup_room', lambda: (_p().add_room('a'), _p().add_room('a'))[1] is False),
    ('empty_rid', lambda: (_p().add_room('a'), _raises(lambda: _p().add_room('')))[1]),
    ('self_portal', lambda: (_p().add_room('a'), _raises(lambda: _p().add_portal('p', 'a', 'a', 0.0)))[1]),
    ('bad_fov', lambda: (_p().rooms(), _raises(lambda: portalcone.PortalCone(0.0)))[1]),
    ('perf_100k', lambda: _under(lambda: ([_p().add_room('r%d' % i) for i in range(1000)] and [_p().add_portal('p%d' % i, 'r%d' % i, 'r%d' % ((i + 1) % 1000), 0.0) for i in range(1000)] and [_p().visible('r0', 0.0) for _ in range(10000)] and 1), 0.3)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    _STATE["pc"] = None
    assert check() is True
