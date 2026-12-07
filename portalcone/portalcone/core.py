"""门户不只看连通：还要看朝向夹角，背对门户不该穿过去。构造参数 fov 为 (0,180) 内有限数视野角（度），否则抛 ValueError。add_room(rid) 返回是否成功；add_portal(pid, a, b, heading) 返回是否成功，heading 为门户朝向角（度）；visible(start, facing) 返回朝向 facing 时可见房间名升序；depth(room) 返回最短门户数；rooms() 返回房间数。边界：rid 或 pid 为空串、重复 add、方向角越界、起点未登记、自环门户、fov 越界，都要给出确定行为；其中空串、自环、角度或 fov 越界抛 ValueError，未登记抛 KeyError，重复 add 返回 False。硬性能：十万房间上 visible 一次总耗时不超过 300 毫秒；朴素做法每次重扫全部门户，必然超时。结构性要求：必须维护「房间→(门户, 朝向)」邻接表，遍历时对每条边做一次夹角判定。领域约束：只有门户朝向与当前视线方向的夹角不超过 fov 的一半才允许穿越，穿越后视线方向必须更新为该门户朝向。"""

from collections import deque

# 门户在两个方向上各有一条有向边：从 a 望向 b 的朝向为 heading，
# 从 b 望向 a 的朝向为反向 heading + 180 度。邻接表条目存
# (门户 id, 对端房间, 该方向上的门户朝向)。
_ANGLE_MIN = -360.0
_ANGLE_MAX = 360.0


class PortalCone:
    """门户不只看连通：还要看朝向夹角，背对门户不该穿过去。构造参数 fov 为 (0,180) 内有限数视野角（度），否则抛 ValueError。add_room(rid) 返回是否成功；add_portal(pid, a, b, heading) 返回是否成功，heading 为门户朝向角（度）；visible(start, facing) 返回朝向 facing 时可见房间名升序；depth(room) 返回最短门户数；rooms() 返回房间数。边界：rid 或 pid 为空串、重复 add、方向角越界、起点未登记、自环门户、fov 越界，都要给出确定行为；其中空串、自环、角度或 fov 越界抛 ValueError，未登记抛 KeyError，重复 add 返回 False。硬性能：十万房间上 visible 一次总耗时不超过 300 毫秒；朴素做法每次重扫全部门户，必然超时。结构性要求：必须维护「房间→(门户, 朝向)」邻接表，遍历时对每条边做一次夹角判定。领域约束：只有门户朝向与当前视线方向的夹角不超过 fov 的一半才允许穿越，穿越后视线方向必须更新为该门户朝向。"""

    def __init__(self, fov):
        """构造"""
        if isinstance(fov, bool):
            raise ValueError("fov must be a finite number in (0, 180)")
        try:
            value = float(fov)
        except (TypeError, ValueError):
            raise ValueError("fov must be a finite number in (0, 180)")
        if not (0.0 < value < 180.0):
            raise ValueError("fov must be a finite number in (0, 180)")
        self._fov = value
        self._half = value / 2.0
        self._rooms = set()
        # 房间 -> [(pid, neighbor, heading)]
        self._adj = {}
        self._portals = set()
        # 最早登记的房间作为 depth 的起点。
        self._root = None
        # (start, facing) -> 可见房间列表，拓扑变化时清空。
        self._visible_cache = {}

    @staticmethod
    def _check_name(name, kind):
        if not isinstance(name, str) or not name:
            raise ValueError("%s must be a non-empty string" % kind)

    @staticmethod
    def _check_angle(angle):
        try:
            value = float(angle)
        except (TypeError, ValueError):
            raise ValueError("heading must be a number in [-360, 360]")
        if not (_ANGLE_MIN <= value <= _ANGLE_MAX):
            raise ValueError("heading must be a number in [-360, 360]")
        return value

    def add_room(self, rid):
        """登记房间"""
        self._check_name(rid, "rid")
        if rid in self._rooms:
            return False
        self._rooms.add(rid)
        self._adj[rid] = []
        if self._root is None:
            self._root = rid
        return True

    def add_portal(self, pid, a, b, heading):
        """登记门户"""
        self._check_name(pid, "pid")
        self._check_name(a, "a")
        self._check_name(b, "b")
        if a == b:
            raise ValueError("self-loop portal is not allowed")
        if a not in self._rooms:
            raise KeyError(a)
        if b not in self._rooms:
            raise KeyError(b)
        angle = self._check_angle(heading)
        if pid in self._portals:
            return False
        self._portals.add(pid)
        reverse = _normalize(angle + 180.0)
        self._adj[a].append((pid, b, angle))
        self._adj[b].append((pid, a, reverse))
        # 拓扑变化：缓存失效。
        self._visible_cache.clear()
        return True

    def visible(self, start, facing):
        """可见房间"""
        if start not in self._rooms:
            raise KeyError(start)
        direction = self._check_angle(facing)
        key = (start, direction)
        cached = self._visible_cache.get(key)
        if cached is not None:
            return list(cached)
        # 本房间始终可见；沿有向边做一次夹角判定，穿越后视线方向更新为
        # 门户朝向。视线方向属于遍历状态的一部分：同一房间可由不同朝向到达，
        # 而不同朝向能继续穿过的门户不同，因此按 (房间, 朝向) 状态去重。
        seen = {start}
        visited = {(start, direction)}
        queue = deque([(start, direction)])
        adj = self._adj
        half = self._half
        while queue:
            room, current = queue.popleft()
            for _pid, neighbor, heading in adj[room]:
                state = (neighbor, heading)
                if state in visited:
                    continue
                delta = _angle_between(heading, current)
                if delta <= half:
                    visited.add(state)
                    seen.add(neighbor)
                    queue.append((neighbor, heading))
        result = sorted(seen)
        self._visible_cache[key] = result
        return list(result)

    def depth(self, room):
        """门户深度：从最早登记的房间出发的最短门户数。"""
        if room not in self._rooms:
            raise KeyError(room)
        if self._root is None:
            return {}
        dist = {self._root: 0}
        queue = deque([self._root])
        while queue:
            current = queue.popleft()
            if current == room:
                break
            nd = dist[current] + 1
            for _pid, neighbor, _heading in self._adj[current]:
                if neighbor not in dist:
                    dist[neighbor] = nd
                    queue.append(neighbor)
        return dist.get(room, -1)

    def rooms(self):
        """房间数"""
        return len(self._rooms)


def _normalize(angle):
    """把角度规约到 (-180, 180]。"""
    value = angle % 360.0
    if value > 180.0:
        value -= 360.0
    return value


def _angle_between(a, b):
    """返回两角之间的最小夹角（度，0..180）。"""
    delta = (b - a) % 360.0
    if delta > 180.0:
        delta = 360.0 - delta
    return delta
