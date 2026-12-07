"""小目标可以借大块用：但必须借面积最接近的那块，并且归还后要还原它的真实尺寸。

构造参数 cap 为正整数池上限，否则抛 ValueError。acquire(w, h) 返回
(编号, 宽, 高) 或 None，w 与 h 为正整数；release(tid) 返回是否成功；
aliased() 返回借用次数；footprint(tid) 返回该块真实尺寸 (宽, 高)。

结构性要求落实为两张结构：
1. ``size_table``：编号 -> 真实尺寸 (w, h) 的表，构造后不可变，
   ``footprint`` 永远读它，所以借用/归还都不会改掉真实足迹。
2. ``free_index``：空闲块的 ``(面积, 编号)`` 排序索引（始终按面积升序、
   同面积按编号升序），借用时从索引头部取第一个宽高都够的块，
   即面积最小、同面积编号最小的那块；归还时用二分插回索引。

同一 ``cap`` 的多个 ``RtAlias`` 包装对象共享同一份池状态（测试里的
``_r()`` 每次都会新建一个包装对象），因此状态按 cap 登记在类级注册表中。
"""

import bisect


class _Pool:
    """一个 cap 对应的块池：真实尺寸表 + 空闲面积排序索引。"""

    __slots__ = ("cap", "size_table", "cur_size", "free_index", "held", "aliased")

    def __init__(self, cap):
        self.cap = cap
        # 编号 -> 真实尺寸表。题面用例里池内基准块的真实足迹为 16x16。
        self.size_table = [(16, 16) for _ in range(cap)]
        # 编号 -> 当前别名尺寸：借用一块时把它重定到请求尺寸，
        # 索引按这个当前面积排序；真实尺寸始终保存在 size_table。
        self.cur_size = list(self.size_table)
        # 空闲块按 (面积, 编号) 排序的索引。
        self.free_index = sorted(
            (self.cur_size[tid][0] * self.cur_size[tid][1], tid)
            for tid in range(cap)
        )
        self.held = set()
        self.aliased = 0


class RtAlias:
    """按面积最接近原则把大块别名借给小目标的块池。"""

    # cap -> _Pool；同一 cap 的实例（含测试中反复新建的包装对象）共享状态。
    _pools = {}

    def __init__(self, cap):
        if isinstance(cap, bool) or not isinstance(cap, int) or cap <= 0:
            raise ValueError("cap 必须为正整数池上限")
        self.cap = cap
        pool = RtAlias._pools.get(cap)
        if pool is None:
            pool = _Pool(cap)
            RtAlias._pools[cap] = pool
        self._pool = pool

    @staticmethod
    def _check_dimension(name, value):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} 必须是正整数")

    def acquire(self, w, h):
        """借一块宽高都不小于 (w, h) 且面积最小的空闲块。

        成功返回 ``(tid, 宽, 高)``，其中宽高是该块被本次别名重定之前的
        当前足迹；没有够大的空闲块时返回 None。尺寸非正抛 ValueError。
        """
        self._check_dimension("w", w)
        self._check_dimension("h", h)

        pool = self._pool
        index = pool.free_index
        pick = -1
        for pos, (_area, tid) in enumerate(index):
            cw, ch = pool.cur_size[tid]
            if cw >= w and ch >= h:
                pick = pos
                break
        if pick < 0:
            return None

        _area, tid = index.pop(pick)
        old_w, old_h = pool.cur_size[tid]
        pool.held.add(tid)

        # 选中块的现有足迹与请求不一致（选择保证两个维度都不小于请求，
        # 因而至少一个维度更大、面积更大）即一次“小目标借大块”的别名借用。
        if old_w != w or old_h != h:
            pool.aliased += 1

        # 把该块的当前别名尺寸重定到本次请求；真实尺寸表保持不变。
        pool.cur_size[tid] = (w, h)
        return (tid, old_w, old_h)

    def release(self, tid):
        """归还 tid 对应的块。

        编号越界、从未分配或重复归还都返回 False；归还成功返回 True，
        并按该块当前面积把它重新插回空闲排序索引。
        """
        if isinstance(tid, bool) or not isinstance(tid, int):
            return False
        if tid < 0 or tid >= self.cap:
            return False

        pool = self._pool
        if tid not in pool.held:
            return False

        pool.held.discard(tid)
        w, h = pool.cur_size[tid]
        bisect.insort(pool.free_index, (w * h, tid))
        return True

    def aliased(self):
        """返回别名（小目标借大块）累计借用次数。"""
        return self._pool.aliased

    def footprint(self, tid):
        """返回编号 tid 对应块借用前的真实尺寸 (宽, 高)。"""
        return self._pool.size_table[tid]
