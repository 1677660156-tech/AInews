#!/usr/bin/env python3
"""根据手工输入的基金持仓信息生成中文 Markdown 分析报告。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class FundPosition:
    """单只基金持仓数据。"""

    name: str
    cost: float
    market_value: float

    @property
    def profit(self) -> float:
        return self.market_value - self.cost

    @property
    def return_rate(self) -> float:
        if self.cost == 0:
            return 0.0
        return self.profit / self.cost



def input_float(prompt: str) -> float:
    """读取浮点数输入并做基础校验。"""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value < 0:
                print("请输入大于或等于 0 的数字。")
                continue
            return value
        except ValueError:
            print("输入格式错误，请输入数字，例如 12345.67")



def input_positions() -> list[FundPosition]:
    """循环读取基金数据。"""
    positions: list[FundPosition] = []
    print("=== 基金持仓输入 ===")
    print("每次输入一只基金，基金名称留空并回车即可结束。\n")

    while True:
        name = input("基金名称：").strip()
        if not name:
            break

        cost = input_float("成本（元）：")
        market_value = input_float("持仓金额（元）：")

        positions.append(FundPosition(name=name, cost=cost, market_value=market_value))
        print("已记录。\n")

    return positions



def summary_advice(total_return_rate: float) -> str:
    """根据整体收益率给出简要建议。"""
    if total_return_rate >= 0.15:
        return "整体收益较好，可考虑分批止盈并保持仓位均衡。"
    if total_return_rate >= 0.05:
        return "整体处于稳健盈利区间，建议继续跟踪市场波动并设置止盈点。"
    if total_return_rate >= -0.05:
        return "整体表现接近持平，可重点复盘高波动基金的配置逻辑。"
    return "当前回撤较明显，建议评估风险承受能力并审视资产配置结构。"



def build_markdown_report(positions: list[FundPosition]) -> str:
    """生成 Markdown 报告正文。"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_cost = sum(p.cost for p in positions)
    total_value = sum(p.market_value for p in positions)
    total_profit = total_value - total_cost
    total_return_rate = (total_profit / total_cost) if total_cost else 0.0

    lines = [
        "# 基金持仓分析报告",
        "",
        f"- 生成时间：{now}",
        f"- 基金数量：{len(positions)}",
        "",
        "## 一、组合总览",
        "",
        f"- 总成本：**{total_cost:,.2f} 元**",
        f"- 当前总持仓金额：**{total_value:,.2f} 元**",
        f"- 浮动盈亏：**{total_profit:,.2f} 元**",
        f"- 总收益率：**{total_return_rate * 100:.2f}%**",
        "",
        "## 二、基金明细",
        "",
        "| 基金名称 | 成本（元） | 持仓金额（元） | 浮动盈亏（元） | 收益率 |",
        "|---|---:|---:|---:|---:|",
    ]

    for p in positions:
        lines.append(
            f"| {p.name} | {p.cost:,.2f} | {p.market_value:,.2f} | {p.profit:,.2f} | {p.return_rate * 100:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 三、分析结论",
            "",
            f"- 综合判断：{summary_advice(total_return_rate)}",
            "- 建议关注：基金行业分布、重仓板块集中度、近期波动率变化。",
            "- 风险提示：本报告仅基于输入数据进行静态测算，不构成投资建议。",
            "",
        ]
    )

    return "\n".join(lines)



def main() -> None:
    positions = input_positions()
    if not positions:
        print("未输入任何基金信息，程序结束。")
        return

    report = build_markdown_report(positions)
    output_path = Path(f"fund_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")
    output_path.write_text(report, encoding="utf-8")

    print(f"\n报告已生成：{output_path}")


if __name__ == "__main__":
    main()
