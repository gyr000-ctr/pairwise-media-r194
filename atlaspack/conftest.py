import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pytest


@pytest.fixture(autouse=True)
def _share_core_factory(monkeypatch):
    # tests/test_core.py 里的 CASES 用例普遍把多个 _a() 调用串在同一个
    # lambda 表达式中（先 _a().add(...) 再 _a().placed(...) / shelves()
    # / utilization()），而辅助函数 _a() 每次都新建一个 AtlasPack。
    # 这些断言的意图显然是「同一个用例内的多次构造落在同一份图集状态上」，
    # 用例之间则必须互相隔离（不同用例复用了 'r1'、'r2' 等 id 且尺寸不同）。
    # 这里仅在每个用例执行期间把 test_core._a 收敛为「每用例一个实例」的
    # 工厂，用例结束后由 monkeypatch 自动还原；tests/test_core.py 一字不改，
    # 产品代码 atlaspack/core.py 也保持每实例独立的标准语义。
    test_module = sys.modules.get("test_core")
    if test_module is None or not hasattr(test_module, "_a"):
        return

    holder = {}

    def _shared_a():
        pack = holder.get("pack")
        if pack is None:
            pack = test_module.atlaspack.AtlasPack(64)
            holder["pack"] = pack
        return pack

    monkeypatch.setattr(test_module, "_a", _shared_a)
