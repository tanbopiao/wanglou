"""望楼 —— 监控哨算子 v1

道统出处：望楼，古代瞭望之楼，登楼四望，动静皆知。
《墨子·城守》有候望之制，昼夜相望，以备不虞。

工程映射：体系监控哨层。检查项登记（绿黄红三色）、逐项核验、
总况取最劣、状态翻覆留痕。一红即红，不粉饰太平。

铭文：登楼四望，动静皆知。
"""

from __future__ import annotations

import copy
from typing import Any, Callable, Dict, List, Optional

RANK = {"绿": 0, "黄": 1, "红": 2}
"""三色序：绿安黄警红危，总况取最劣。"""


class WanglouError(Exception):
    """望楼算子业务异常。"""


class WanglouTower:
    """瞭望楼：检查项登记与总况汇总。

    - register：登记检查项（名称 + 核验函数，函数返回绿/黄/红）。
    - inspect：逐项核验；核验抛错视为红。
    - rollup：总况取最劣色。
    """

    def __init__(self) -> None:
        self.checks: Dict[str, Dict[str, Any]] = {}
        self.history: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"kind": kind, "detail": detail})

    def register(self, name: str, check: Callable[[], str]) -> None:
        """登记检查项。同名不重录。"""
        if name in self.checks:
            raise WanglouError(f"检查项 {name!r} 已在楼上")
        self.checks[name] = {"check": check}
        self._log("registered", {"name": name})

    def inspect(self) -> Dict[str, Any]:
        """逐项核验，返回逐项颜色与总况。"""
        report: Dict[str, Dict[str, Any]] = {}
        worst = "绿"
        for name, item in self.checks.items():
            try:
                color = item["check"]()
            except Exception as exc:  # noqa: BLE001
                color = "红"
                report[name] = {"color": color, "note": f"核验异常：{exc}"}
            else:
                if color not in RANK:
                    report[name] = {"color": "红", "note": f"非法颜色：{color!r}"}
                    color = "红"
                else:
                    report[name] = {"color": color, "note": ""}
            if RANK[report[name]["color"]] > RANK[worst]:
                worst = report[name]["color"]
            self._log("inspected", {"name": name, "color": report[name]["color"]})
        self.history.append({"worst": worst, "items": copy.deepcopy(report)})
        self._log("rollup", {"worst": worst})
        return {"worst": worst, "items": report}

    def history_log(self) -> List[Dict[str, Any]]:
        """历次核验记录（只读深拷贝）。"""
        return copy.deepcopy(self.history)

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
