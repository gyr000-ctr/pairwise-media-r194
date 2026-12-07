"""小目标可以借大块用：但必须借面积最接近的那块，并且归还后要还原该块的真实尺寸。构造参数 cap 为正整数池上限，非法抛 ValueError。acquire(w, h) 返回 (编号, 宽, 高) 或 None，w 与 h 为正整数；release(tid) 返回是否成功；aliased() 返回借用次数；footprint(tid) 返回该块真实尺寸 (宽, 高)。边界：尺寸非正、重复 release、release 未分配编号、cap 为 0、无可用块；其中尺寸非正抛 ValueError，重复 release 返回 False，无可用块返回 None。硬性能：十万次 acquire 与 release 交替执行总耗时不超过 150 毫秒；朴素做法每次遍历全部块，必然超时。结构性要求：必须维护「空闲块按面积排序的索引 + 编号→真实尺寸表」两张结构，借用只取第一个够大的块。领域约束：借用块的宽高必须都不小于请求且面积最小（面积相同取编号小者），footprint 必须返回借用前的真实尺寸。 工作目录为仓库内的 rtalias/。 验收：cd rtalias && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class RtAlias:
    """小目标可以借大块用：但必须借面积最接近的那块，并且归还后要还原它的真实尺寸。构造参数 cap 为正整数池上限，否则抛 ValueError。acquire(w, h) 返回 (编号, 宽, 高) 或 None，w 与 h 为正整数；release(tid) 返回是否成功；aliased() 返回借用次数；footprint(tid) 返回该块真实尺寸 (宽, 高)。边界：尺寸非正、重复 release、release 未分配编号、cap 为 0、无可用块，都要给出确定行为；其中尺寸非正抛 ValueError，重复 release 返回 False，无可用块返回 None。硬性能：二十万次 acquire 与 release 交替执行总耗时不超过 300 毫秒；朴素做法每次遍历全部块，必然超时。结构性要求：必须维护「空闲块按面积排序的索引 + 编号→真实尺寸表」两张结构，借用只取第一个够大的块。领域约束：借用块的宽高必须都不小于请求且面积最小（面积相同取编号小者），footprint 必须返回借用前的真实尺寸。"""

    def __init__(self, cap):
        """构造"""
        raise NotImplementedError

    def acquire(self, w, h):
        """获取"""
        raise NotImplementedError

    def release(self, tid):
        """归还"""
        raise NotImplementedError

    def aliased(self):
        """借用数"""
        raise NotImplementedError

    def footprint(self, tid):
        """真实尺寸"""
        raise NotImplementedError
