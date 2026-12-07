"""每块灯光列表有上限：超了要按覆盖面积留最强的，否则着色器常量传不下。构造参数 tile 为正整数块边长，cap 为正整数每块上限，非法抛 ValueError。add_light(lid, x0, y0, x1, y1) 返回是否成功；build() 返回受影响的簇数；clusters(x, y) 返回该像素所在簇保留的灯名（按覆盖该簇面积降序、同面积按名升序）；dropped() 返回被截断次数。边界：lid 为空串、重复 add、矩形反序、cap 为 0、tile 为 0；其中前四类与 tile 为 0 抛 ValueError，重复 add 返回 False。硬性能：两千灯、十万像素查询总耗时不超过 150 毫秒；朴素做法每像素遍历全部灯，必然超时。结构性要求：必须维护「簇→灯列表（含覆盖面积）」倒排表，构建时按面积排序并截断。领域约束：每簇保留数不得超过 cap，且必须保留覆盖该簇面积最大的 cap 盏（面积相同按名字升序）。 工作目录为仓库内的 lighttile/。 验收：cd lighttile && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class LightTile:
    """每块灯光列表有上限：超了要按覆盖面积留最强的，否则着色器常量传不下。构造参数 tile 为正整数块边长，cap 为正整数每块上限，否则抛 ValueError。add_light(lid, x0, y0, x1, y1) 返回是否成功；build() 返回受影响的簇数；clusters(x, y) 返回该像素所在簇保留的灯名（按覆盖该簇面积降序、同面积按名升序）；dropped() 返回被截断次数。边界：lid 为空串、重复 add、矩形反序、cap 为 0、tile 为 0，都要给出确定行为；其中前四类与 tile 为 0 抛 ValueError，重复 add 返回 False。硬性能：两千灯、二十万像素查询总耗时不超过 300 毫秒；朴素做法每像素遍历全部灯，必然超时。结构性要求：必须维护「簇→灯列表（含覆盖面积）」倒排表，构建时按面积排序并截断。领域约束：每簇保留数不得超过 cap，且必须保留覆盖该簇面积最大的 cap 盏（面积相同按名字升序）。"""

    def __init__(self, tile, cap):
        """构造"""
        raise NotImplementedError

    def add_light(self, lid, x0, y0, x1, y1):
        """登记灯"""
        raise NotImplementedError

    def build(self):
        """建簇"""
        raise NotImplementedError

    def clusters(self, x, y):
        """簇内灯"""
        raise NotImplementedError

    def dropped(self):
        """截断数"""
        raise NotImplementedError
