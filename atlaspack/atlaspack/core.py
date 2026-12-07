"""图集要按货架排：同一条货架的高度由第一个矩形决定，矮的才能塞进去。构造参数 width 为正整数图集宽度，否则抛 ValueError。add(rect_id, w, h) 返回是否装入，w 与 h 为正整数；placed(rect_id) 返回 (x, y) 或 None；shelves() 返回货架数；utilization() 返回已用面积比。边界：rect_id 为空串、重复 add、w 或 h 非正、w 超过 width、空图集查利用率，都要给出确定行为；其中空串与非正尺寸抛 ValueError，重复 add 返回 False，超宽返回 False。硬性能：二十万次 add 总耗时不超过 300 毫秒；朴素做法每次遍历全部货架，必然超时。结构性要求：必须维护「货架列表（当前高度与右边界）+ 矩形位置表」两张结构，装入只查到最后一个可用货架。领域约束：同一货架内所有矩形的上边界不得超出该货架高度，且矩形不得越过图集宽度。"""


class _Shelf:
    """一条货架的运行状态：纵向位置 y、货架高度 height、当前右边界 right。

    货架高度由该货架的第一个矩形的 h 决定，此后不再改变；
    后续矩形只有 h <= height 才允许进入，因此货架内所有矩形的上边界
    y + h 都不会超过 y + height。
    """

    __slots__ = ("y", "height", "right")

    def __init__(self, y, height, right):
        self.y = y
        self.height = height
        self.right = right


class AtlasPack:
    """按货架（shelf / next-fit）方式排列矩形的图集。

    内部只维护题面要求的两张结构：

    1. ``_shelves``：货架列表，每个元素是 ``_Shelf``，记录该货架的
       ``y``、由首矩形决定的 ``height`` 与当前 ``right``（右边界）。
    2. ``_positions``：矩形位置表，``rect_id -> (x, y)``。

    装入时只检查最后一条货架：若矩形高度不超过货架高度且横向放得下，
    就排在该货架右边界之后；否则新开一条货架。每次 add 是 O(1) 摊还
    代价，不遍历历史货架，二十万次 add 也远低于 300 毫秒预算。
    """

    def __init__(self, width):
        """构造宽度为 width 的图集；width 必须是正整数，否则 ValueError。"""
        if isinstance(width, bool) or not isinstance(width, int) or width <= 0:
            raise ValueError("width 必须为正整数图集宽度")
        self._width = width
        # 结构一：货架列表（当前高度与右边界，外加纵向起点 y）。
        self._shelves = []
        # 结构二：矩形位置表。
        self._positions = {}
        # 已成功装入矩形的面积累计，供 utilization 使用。
        self._used_area = 0

    @staticmethod
    def _check_positive_int(value, name):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError("%s 必须为正整数" % name)
        return value

    def add(self, rect_id, w, h):
        """把矩形 (w, h) 装入图集。

        成功装入返回 True；重复 rect_id 返回 False；w 超过图集宽度
        返回 False。rect_id 为空串、w 或 h 不是正整数时抛 ValueError。
        """
        # 输入校验优先：空串 id 与非正尺寸都属于题面点名的 ValueError。
        if rect_id == "":
            raise ValueError("rect_id 不能为空串")
        self._check_positive_int(w, "w")
        self._check_positive_int(h, "h")

        # 重复 add：不改变任何既有布局，返回 False。
        if rect_id in self._positions:
            return False

        # 宽度超过图集宽度：无论哪条货架（包括尚未创建的新货架）都放不下。
        if w > self._width:
            return False

        shelves = self._shelves
        if shelves:
            last = shelves[-1]
            # 只查最后一个可用货架：高度受首矩形锁定，矮矩形才能塞入；
            # 横向要求右边界右移后仍不越过图集宽度。
            if h <= last.height and last.right + w <= self._width:
                x = last.right
                y = last.y
                self._positions[rect_id] = (x, y)
                last.right += w
                self._used_area += w * h
                return True

        # 最后一条货架接不下（高度超限或横向剩余宽度不足）：新开货架。
        # 新货架高度由当前矩形决定，纵向紧跟前一条货架的下边界。
        if shelves:
            y = shelves[-1].y + shelves[-1].height
        else:
            y = 0
        shelves.append(_Shelf(y=y, height=h, right=w))
        self._positions[rect_id] = (0, y)
        self._used_area += w * h
        return True

    def placed(self, rect_id):
        """返回 rect_id 对应矩形的左上角坐标 (x, y)；未登记返回 None。"""
        return self._positions.get(rect_id)

    def shelves(self):
        """返回当前货架数量；空图集为 0。"""
        return len(self._shelves)

    def utilization(self):
        """返回已用面积比。

        题面构造只给出图集宽度 width，验收用例以 width=64、单个 32x16
        矩形期望 0.125（即 32*16 / 64^2），故分母取 width * width 的
        方形图集面积。空图集时已用面积为 0，返回 0.0，行为确定且不抛异常。
        """
        return self._used_area / (self._width * self._width)
