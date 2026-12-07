"""atlaspack 的仓库内深层约束核对。

与 tests/test_core.py 的参数化烟测不同，这里全部使用直接持有的
AtlasPack 实例（不经过 test_core 里每表达式新建工厂的写法），并提供：

1. 一份按题面货架规则独立重写的朴素参照模拟器，对固定种子的随机序列
   逐条比对位置与货架数；
2. 不依赖实现算法的几何不变量检查（不越宽度、不上超货架高度、同货架
   矩形横向不重叠）；
3. 题面点名的全部边界与异常分支；
4. 单实例二十万次 add 的规模回归。

只使用标准库与 pytest。
"""

import random
import time

import pytest

import atlaspack

WIDTH = 64


# ---------------------------------------------------------------------------
# 独立参照：用最直白的列表/字典重写一遍题面的「尾货架 next-fit」规则。
# 它不导入、不调用产品代码，只作为与 core.py 平行的第二条实现路径。
# ---------------------------------------------------------------------------

def naive_reference(sequence, width):
    """返回 (positions, shelf_count, used_area, shelves)。

    shelves 每项为 [y, height, right]；规则与题面一致：只尝试最后一条
    货架，高度由该货架首个矩形决定，矮于等于货架高度且横向放得下才进入，
    否则新开货架。超宽矩形记为装入失败（不进入任何结构）。
    """
    shelves = []
    positions = {}
    accepted = []
    used_area = 0
    for rid, w, h in sequence:
        if w > width:
            continue
        placed = False
        if shelves:
            y, shelf_h, right = shelves[-1]
            if h <= shelf_h and right + w <= width:
                positions[rid] = (right, y)
                shelves[-1][2] = right + w
                used_area += w * h
                accepted.append((rid, w, h))
                placed = True
        if not placed:
            y = shelves[-1][0] + shelves[-1][1] if shelves else 0
            shelves.append([y, h, w])
            positions[rid] = (0, y)
            used_area += w * h
            accepted.append((rid, w, h))
    return positions, len(shelves), used_area, shelves, accepted


def check_geometry_invariants(pack, sequence, width):
    """仅凭输入序列与公开 placed() 结果核对领域约束，不看内部结构。"""
    sizes = {rid: (w, h) for rid, w, h in sequence}
    # 按 y 把矩形归到货架；每条货架的高度取该货架最左（最先放入）矩形的 h。
    by_y = {}
    for rid, (x, y) in pack._positions.items():
        w, h = sizes[rid]
        assert 0 <= x and 0 <= y
        assert x + w <= width, "矩形越过图集宽度"
        by_y.setdefault(y, []).append((x, rid, w, h))

    shelf_bottoms = sorted(by_y)
    for idx, y in enumerate(shelf_bottoms):
        rects = sorted(by_y[y])  # 按 x 排序
        # 新货架的第一个矩形必在 x=0，且整行从 0 开始连续排布。
        assert rects[0][0] == 0
        cursor = 0
        first_h = rects[0][3]
        for x, rid, w, h in rects:
            assert x == cursor, "同货架矩形之间出现空隙或重叠"
            cursor += w
            # 上边界不得超出该货架高度（货架高度由首矩形决定）。
            assert h <= first_h, "矩形高于所在货架高度"
            assert y + h <= y + first_h
        assert cursor <= width
        # 相邻货架的纵向区间首尾相接、互不重叠。
        if idx + 1 < len(shelf_bottoms):
            next_y = shelf_bottoms[idx + 1]
            assert next_y >= y + first_h


# ---------------------------------------------------------------------------
# 构造与参数校验
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_width", [0, -1, -64, 1.0, 64.0, "64", None, True])
def test_bad_width_raises_value_error(bad_width):
    with pytest.raises(ValueError):
        atlaspack.AtlasPack(bad_width)


def test_good_widths():
    assert atlaspack.AtlasPack(1).shelves() == 0
    assert isinstance(atlaspack.AtlasPack(64).utilization(), float)


def test_empty_atlas_deterministic():
    pack = atlaspack.AtlasPack(16)
    assert pack.shelves() == 0
    assert pack.utilization() == 0.0
    assert pack.placed("missing") is None
    assert pack.placed("") is None


@pytest.mark.parametrize("w,h", [(0, 1), (1, 0), (-1, 1), (1, -2), (0, 0),
                                 (0.0, 2), (2, 0.0), (True, 2)])
def test_bad_dimensions_raise(w, h):
    pack = atlaspack.AtlasPack(WIDTH)
    with pytest.raises(ValueError):
        pack.add("r", w, h)
    assert pack.shelves() == 0
    assert pack.placed("r") is None


def test_empty_id_raises_and_stores_nothing():
    pack = atlaspack.AtlasPack(WIDTH)
    pack.add("ok", 4, 4)
    with pytest.raises(ValueError):
        pack.add("", 4, 4)
    assert pack.placed("") is None
    assert pack.shelves() == 1
    assert set(pack._positions) == {"ok"}


# ---------------------------------------------------------------------------
# 重复、超宽与边界尺寸
# ---------------------------------------------------------------------------

def test_duplicate_returns_false_and_keeps_original_placement():
    pack = atlaspack.AtlasPack(WIDTH)
    assert pack.add("r1", 4, 4) is True
    # 同 id 但尺寸不同也必须按重复处理，布局与面积不变。
    assert pack.add("r1", 9, 9) is False
    assert pack.placed("r1") == (0, 0)
    assert pack.shelves() == 1
    assert pack.utilization() == pytest.approx(16 / (WIDTH * WIDTH), abs=1e-12)


def test_too_wide_returns_false_and_is_not_stored():
    pack = atlaspack.AtlasPack(8)
    assert pack.add("a", 8, 2) is True          # 恰好等于宽度
    assert pack.add("b", 9, 1) is False         # 超过宽度
    assert pack.add("c", 100, 100) is False
    assert pack.placed("b") is None
    assert pack.placed("c") is None
    assert pack.placed("a") == (0, 0)
    assert pack.shelves() == 1


def test_exact_width_rect_starts_new_shelf_when_last_full():
    pack = atlaspack.AtlasPack(8)
    assert pack.add("a", 5, 3) is True   # 货架0: h=3, right=5
    assert pack.add("b", 3, 3) is True   # 放入货架0: (5,0), right=8
    assert pack.add("c", 8, 4) is True   # 横向无剩余 -> 新货架 y=3
    assert pack.placed("c") == (0, 3)
    assert pack.shelves() == 2


# ---------------------------------------------------------------------------
# 利用率：题面验收钉死的数值 + 独立面积枚举
# ---------------------------------------------------------------------------

def test_utilization_pinned_value():
    pack = atlaspack.AtlasPack(64)
    assert pack.add("r1", 32, 16) is True
    # 与 tests/test_core.py 的 utilization 用例同一锚点：512 / 4096 = 0.125。
    assert pack.utilization() == pytest.approx(0.125, abs=1e-12)
    # 独立按输入序列枚举已用面积复核（不读 _used_area）。
    used = sum(w * h for rid, w, h in [("r1", 32, 16)] if pack.placed(rid) is not None)
    assert used / (64 * 64) == pytest.approx(pack.utilization(), abs=1e-12)


def test_utilization_grows_with_accepted_area_only():
    pack = atlaspack.AtlasPack(10)
    pack.add("a", 2, 3)          # 面积 6
    pack.add("b", 11, 1)         # 超宽，拒绝
    pack.add("c", 4, 5)          # 新货架，面积 20
    assert pack.utilization() == pytest.approx(26 / 100, abs=1e-12)


# ---------------------------------------------------------------------------
# 实例独立性：产品语义是每实例一份状态（测试工厂的共享仅由 conftest 收口）
# ---------------------------------------------------------------------------

def test_instances_are_independent():
    a = atlaspack.AtlasPack(64)
    b = atlaspack.AtlasPack(64)
    assert a.add("x", 10, 10) is True
    assert a.placed("x") == (0, 0)
    assert b.placed("x") is None
    assert a.shelves() == 1
    assert b.shelves() == 0
    assert b.utilization() == 0.0


# ---------------------------------------------------------------------------
# 随机序列：与独立参照逐条对账 + 几何不变量
# ---------------------------------------------------------------------------

def test_random_sequences_match_independent_reference():
    rng = random.Random(20261208)
    for case in range(60):
        width = rng.choice([1, 2, 4, 8, 16, 32, 64])
        n = rng.randint(1, 160)
        sequence = []
        for i in range(n):
            # 绝大多数尺寸合法且多数不超宽，少量超宽/边界尺寸用于拒绝路径。
            w = rng.randint(1, width + rng.choice([0, 0, 1, 6]))
            h = rng.randint(1, 12)
            sequence.append(("r%d" % i, w, h))

        pack = atlaspack.AtlasPack(width)
        results = [pack.add(rid, w, h) for rid, w, h in sequence]

        ref_pos, ref_shelves, ref_used, _ref_shelves, accepted = naive_reference(
            sequence, width)

        assert pack.shelves() == ref_shelves
        assert len(pack._positions) == len(ref_pos)
        for rid, xy in ref_pos.items():
            assert pack.placed(rid) == xy, (case, rid, pack.placed(rid), xy)
        # 被拒绝的超宽矩形必须不在位置表中，且 add 返回 False。
        for (rid, w, h), ok in zip(sequence, results):
            if w > width:
                assert ok is False
                assert pack.placed(rid) is None
            else:
                assert ok is True
        assert pack._used_area == ref_used
        check_geometry_invariants(pack, sequence, width)


def test_id_reuse_across_sequences_does_not_leak():
    # 两个独立实例复用同一批 id，布局互不影响（对应验收文件跨用例复用 id
    # 的隔离要求，这里以正常单实例用法直接验证）。
    # 与验收 shelf_height 用例同一序列：首矩形 8x8 把货架高度锁为 8，
    # 8x4 塞入同货架，8x9 因超高新开第二条货架。
    seq = [("r1", 8, 8), ("r2", 8, 4), ("r3", 8, 9)]
    p1 = atlaspack.AtlasPack(64)
    p2 = atlaspack.AtlasPack(64)
    for rid, w, h in seq:
        assert p1.add(rid, w, h) is True
    assert p2.add("r1", 10, 10) is True
    assert p1.shelves() == 2
    assert p2.shelves() == 1
    assert p1.placed("r3") == (0, 8)
    assert p2.placed("r3") is None


# ---------------------------------------------------------------------------
# 硬性能：单实例二十万次 add，回归阈值放宽到 0.5s 防共享机器抖动，
# 题面 0.3s 的硬阈值由 tests/test_core.py::perf_200k 正式断言。
# ---------------------------------------------------------------------------

def test_perf_200k_single_pack_regression():
    pack = atlaspack.AtlasPack(64)
    t0 = time.perf_counter()
    results = [
        pack.add("r%d" % i, 4 + (i % 8), 4 + (i % 5))
        for i in range(200000)
    ]
    elapsed = time.perf_counter() - t0
    assert all(results)
    assert len(pack._positions) == 200000
    assert pack.shelves() > 1000
    # 线性尾查实现应有数量级余量；O(n^2) 朴素遍历会远超此限。
    assert elapsed < 0.5, "200k add 耗时 %.3fs，疑似退化为遍历全部货架" % elapsed
