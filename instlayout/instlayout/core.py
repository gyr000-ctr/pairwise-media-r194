"""常量缓冲要按 std140 排：每个成员都得从 16 字节边界起，否则 CPU/GPU 读法不一致。构造参数 attrs 是 [(名字, 分量数)] 序列，分量数 1 到 4，非法抛 ValueError。layout() 返回 [(名字, 偏移, 分量数)]；stride() 返回总字节（16 的倍数）；padding() 返回填充字节总数；offset(name) 返回偏移；slot(name) 返回该成员占用的 vec4 槽数。边界：attrs 为空、名字重复、分量为 0 或超 4、查未声明属性、成员总数过多；其中前三类抛 ValueError，未声明抛 KeyError。硬性能：一万属性求布局一次总耗时不超过 100 毫秒；朴素做法每次重排全部属性，必然超时。结构性要求：必须维护「属性→(偏移, 分量数, 槽数)」表，布局按 std140 规则一次扫描完成。领域约束：每个成员偏移必须是 16 的倍数（std140 结构体成员对齐），槽数必须为 ceil(分量数 除 4)，且相邻成员偏移差必须等于前者的槽数乘 16。 工作目录为仓库内的 instlayout/。 验收：cd instlayout && python -m pytest tests -q。 实现只允许使用 Python 标准库。"""


class InstLayout:
    """常量缓冲要按 std140 排：每个成员都得从 16 字节边界起，否则 CPU/GPU 读法不一致。构造参数 attrs 是 [(名字, 分量数)] 序列，分量数 1 到 4，否则抛 ValueError。layout() 返回 [(名字, 偏移, 分量数)]；stride() 返回总字节（16 的倍数）；padding() 返回填充字节总数；offset(name) 返回偏移；slot(name) 返回该成员占用的 vec4 槽数。边界：attrs 为空、名字重复、分量为 0 或超 4、查未声明属性、成员总数过多，都要给出确定行为；其中前三类抛 ValueError，未声明抛 KeyError。硬性能：一万属性求布局一次总耗时不超过 200 毫秒；朴素做法每次重排全部属性，必然超时。结构性要求：必须维护「属性→(偏移, 分量数, 槽数)」表，布局按 std140 规则一次扫描完成。领域约束：每个成员偏移必须是 16 的倍数（std140 结构体成员对齐），槽数必须为 ceil(分量数 除 4)，且相邻成员偏移差必须等于前者的槽数乘 16。"""

    def __init__(self, attrs):
        """构造"""
        raise NotImplementedError

    def layout(self):
        """布局"""
        raise NotImplementedError

    def stride(self):
        """步长"""
        raise NotImplementedError

    def padding(self):
        """填充"""
        raise NotImplementedError

    def offset(self, name):
        """偏移"""
        raise NotImplementedError

    def slot(self, name):
        """槽数"""
        raise NotImplementedError
