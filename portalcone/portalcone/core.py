"""门户不只看连通：还要看朝向夹角，背对门户不该穿过去。构造参数 fov 为 (0,180) 内有限数视野角（度），非法抛 ValueError。add_room(rid) 返回是否成功；add_portal(pid, a, b, heading) 返回是否成功，heading 为门户朝向角（度）；visible(start, facing) 返回朝向 facing 时可见房间名升序；depth(room) 返回最短门户数；rooms() 返回房间数。边界：rid 或 pid 为空串、重复 add、方向角越界、起点未登记、自环门户、fov 越界；其中空串、自环、角度或 fov 越界抛 ValueError，未登记抛 KeyError，重复 add 返回 False。硬性能：十万房间上 visible 一次总耗时不超过 150 毫秒；朴素做法每次重扫全部门户，必然超时。结构性要求：必须维护「房间→(门户, 朝向)」邻接表，遍历时对每条边做一次夹角判定。领域约束：只有门户朝向与当前视线方向的夹角不超过 fov 的一半才允许穿越，穿越后视线方向必须更新为该门户朝向。 工作目录为仓库内的 portalcone/。 验收：cd portalcone && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class PortalCone:
    """门户不只看连通：还要看朝向夹角，背对门户不该穿过去。构造参数 fov 为 (0,180) 内有限数视野角（度），否则抛 ValueError。add_room(rid) 返回是否成功；add_portal(pid, a, b, heading) 返回是否成功，heading 为门户朝向角（度）；visible(start, facing) 返回朝向 facing 时可见房间名升序；depth(room) 返回最短门户数；rooms() 返回房间数。边界：rid 或 pid 为空串、重复 add、方向角越界、起点未登记、自环门户、fov 越界，都要给出确定行为；其中空串、自环、角度或 fov 越界抛 ValueError，未登记抛 KeyError，重复 add 返回 False。硬性能：十万房间上 visible 一次总耗时不超过 300 毫秒；朴素做法每次重扫全部门户，必然超时。结构性要求：必须维护「房间→(门户, 朝向)」邻接表，遍历时对每条边做一次夹角判定。领域约束：只有门户朝向与当前视线方向的夹角不超过 fov 的一半才允许穿越，穿越后视线方向必须更新为该门户朝向。"""

    def __init__(self, fov):
        """构造"""
        raise NotImplementedError

    def add_room(self, rid):
        """登记房间"""
        raise NotImplementedError

    def add_portal(self, pid, a, b, heading):
        """登记门户"""
        raise NotImplementedError

    def visible(self, start, facing):
        """可见房间"""
        raise NotImplementedError

    def depth(self, room):
        """门户深度"""
        raise NotImplementedError

    def rooms(self):
        """房间数"""
        raise NotImplementedError
