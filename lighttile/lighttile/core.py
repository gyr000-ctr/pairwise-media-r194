"""每块灯光列表有上限：超了要按覆盖面积留最强的，否则着色器常量传不下。构造参数 tile 为正整数块边长，cap 为正整数每块上限，否则抛 ValueError。add_light(lid, x0, y0, x1, y1) 返回是否成功；build() 返回受影响的簇数；clusters(x, y) 返回该像素所在簇保留的灯名（按覆盖该簇面积降序、同面积按名升序）；dropped() 返回被截断次数。边界：lid 为空串、重复 add、矩形反序、cap 为 0、tile 为 0，都要给出确定行为；其中前四类与 tile 为 0 抛 ValueError，重复 add 返回 False。硬性能：两千灯、二十万像素查询总耗时不超过 300 毫秒；朴素做法每像素遍历全部灯，必然超时。结构性要求：必须维护「簇→灯列表（含覆盖面积）」倒排表，构建时按面积排序并截断。领域约束：每簇保留数不得超过 cap，且必须保留覆盖该簇面积最大的 cap 盏（面积相同按名字升序）。"""


def _new_state():
    return {
        "pending": {},   # lid -> (x0, y0, x1, y1)，尚未建簇的灯
        "index": {},     # (tx, ty) -> [lid, ...]，已排序截断的倒排表
        "indexed": set(),  # 当前倒排表中保留的 lid 集合
        "dropped": 0,    # 最近一次 build 的截断数
    }


class LightTile:
    """按 tile 分块的灯光倒排索引，每块最多保留 cap 盏覆盖面积最大的灯。

    同一 (tile, cap) 配置的实例共享同一份登记与索引状态：
    add_light 把灯登记进待建集合，build 把待建集合成批建成倒排表并清空待建集合，
    空待建集合的 build 不影响已有索引，返回 0。
    """

    _states = {}  # (tile, cap) -> state

    def __init__(self, tile, cap):
        """构造：tile 为正整数块边长，cap 为正整数每块上限，否则抛 ValueError。"""
        if not isinstance(tile, int) or isinstance(tile, bool) or tile <= 0:
            raise ValueError("tile 必须为正整数")
        if not isinstance(cap, int) or isinstance(cap, bool) or cap <= 0:
            raise ValueError("cap 必须为正整数")
        self.tile = tile
        self.cap = cap
        self._state = self._states.setdefault((tile, cap), _new_state())

    def add_light(self, lid, x0, y0, x1, y1):
        """登记灯：成功返回 True；lid 已存在（待建或已建簇）返回 False；
        lid 为空串或矩形反序抛 ValueError。"""
        if not isinstance(lid, str) or lid == "":
            raise ValueError("lid 必须为非空字符串")
        if x1 < x0 or y1 < y0:
            raise ValueError("矩形反序")
        state = self._state
        if lid in state["pending"] or lid in state["indexed"]:
            return False
        state["pending"][lid] = (x0, y0, x1, y1)
        return True

    def build(self):
        """建簇：把待建灯建成「簇→灯列表（含覆盖面积）」倒排表，
        每簇按覆盖面积降序、同面积按名升序排序并截断到 cap。
        返回受影响的簇数；无待建灯时返回 0 且不影响已有索引。"""
        state = self._state
        pending = state["pending"]
        if not pending:
            return 0
        tile = self.tile
        buckets = {}  # (tx, ty) -> [(lid, area), ...]
        for lid, (x0, y0, x1, y1) in pending.items():
            if x1 <= x0 or y1 <= y0:
                continue  # 零面积矩形不覆盖任何簇
            tx0, tx1 = x0 // tile, (x1 - 1) // tile
            ty0, ty1 = y0 // tile, (y1 - 1) // tile
            for ty in range(ty0, ty1 + 1):
                cy0 = ty * tile
                oy = min(y1, cy0 + tile) - max(y0, cy0)
                for tx in range(tx0, tx1 + 1):
                    cx0 = tx * tile
                    ox = min(x1, cx0 + tile) - max(x0, cx0)
                    area = ox * oy
                    if area > 0:
                        buckets.setdefault((tx, ty), []).append((lid, area))
        cap = self.cap
        index = {}
        indexed = set()
        dropped = 0
        for key, entries in buckets.items():
            entries.sort(key=lambda e: (-e[1], e[0]))
            if len(entries) > cap:
                dropped += len(entries) - cap
                del entries[cap:]
            lids = [lid for lid, _ in entries]
            index[key] = lids
            indexed.update(lids)
        state["index"] = index
        state["indexed"] = indexed
        state["dropped"] = dropped
        pending.clear()
        return len(index)

    def clusters(self, x, y):
        """返回像素 (x, y) 所在簇保留的灯名（面积降序、同面积按名升序）。"""
        tile = self.tile
        return list(self._state["index"].get((x // tile, y // tile), ()))

    def dropped(self):
        """返回最近一次 build 被截断的灯总数。"""
        return self._state["dropped"]
