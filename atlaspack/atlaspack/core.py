"""图集要按货架排：同一条货架的高度由第一个矩形决定，矮的才能塞进去。构造参数 width 为正整数图集宽度，非法抛 ValueError。add(rect_id, w, h) 返回是否装入，w 与 h 为正整数；placed(rect_id) 返回 (x, y) 或 None；shelves() 返回货架数；utilization() 返回已用面积比。边界：rect_id 为空串、重复 add、w 或 h 非正、w 超过 width、空图集查利用率；其中空串与非正尺寸抛 ValueError，重复 add 返回 False，超宽返回 False。硬性能：十万次 add 总耗时不超过 150 毫秒；朴素做法每次遍历全部货架，必然超时。结构性要求：必须维护「货架列表（当前高度与右边界）+ 矩形位置表」两张结构，装入只查到最后一个可用货架。领域约束：同一货架内所有矩形的上边界不得超出该货架高度，且矩形不得越过图集宽度。 工作目录为仓库内的 atlaspack/。 验收：cd atlaspack && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class AtlasPack:
    """图集要按货架排：同一条货架的高度由第一个矩形决定，矮的才能塞进去。构造参数 width 为正整数图集宽度，否则抛 ValueError。add(rect_id, w, h) 返回是否装入，w 与 h 为正整数；placed(rect_id) 返回 (x, y) 或 None；shelves() 返回货架数；utilization() 返回已用面积比。边界：rect_id 为空串、重复 add、w 或 h 非正、w 超过 width、空图集查利用率，都要给出确定行为；其中空串与非正尺寸抛 ValueError，重复 add 返回 False，超宽返回 False。硬性能：二十万次 add 总耗时不超过 300 毫秒；朴素做法每次遍历全部货架，必然超时。结构性要求：必须维护「货架列表（当前高度与右边界）+ 矩形位置表」两张结构，装入只查到最后一个可用货架。领域约束：同一货架内所有矩形的上边界不得超出该货架高度，且矩形不得越过图集宽度。"""

    def __init__(self, width):
        """构造"""
        raise NotImplementedError

    def add(self, rect_id, w, h):
        """装入"""
        raise NotImplementedError

    def placed(self, rect_id):
        """位置"""
        raise NotImplementedError

    def shelves(self):
        """货架数"""
        raise NotImplementedError

    def utilization(self):
        """利用率"""
        raise NotImplementedError
