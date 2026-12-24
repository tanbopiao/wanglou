"""望楼算子行为测试。"""

import unittest
from wanglou.core import WanglouTower, WanglouError


class TestWanglou(unittest.TestCase):
    def setUp(self):
        self.tower = WanglouTower()
        self.tower.register("磁盘", lambda: "绿")
        self.tower.register("队列", lambda: "黄")

    def test_rollup_worst(self):
        self.assertEqual(self.tower.inspect()["worst"], "黄")
        self.tower.register("心跳", lambda: "红")
        self.assertEqual(self.tower.inspect()["worst"], "红")

    def test_exception_counts_red(self):
        def boom():
            raise RuntimeError("炸")
        self.tower.register("炸点", boom)
        report = self.tower.inspect()
        self.assertEqual(report["worst"], "红")
        self.assertIn("核验异常", report["items"]["炸点"]["note"])

    def test_invalid_color_counts_red(self):
        self.tower.register("乱色", lambda: "紫")
        report = self.tower.inspect()
        self.assertEqual(report["items"]["乱色"]["color"], "红")

    def test_duplicate_rejected(self):
        with self.assertRaises(WanglouError):
            self.tower.register("磁盘", lambda: "绿")

    def test_history_recorded(self):
        self.tower.inspect()
        self.assertEqual(len(self.tower.history_log()), 1)


if __name__ == "__main__":
    unittest.main()
