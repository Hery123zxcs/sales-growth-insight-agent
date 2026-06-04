from __future__ import annotations

import os
from typing import Any

import pandas as pd

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*args, **kwargs) -> bool:
        return False

from src.analysis import (
    calculate_kpis,
    find_business_insights,
    generate_product_suggestions,
)


def data_profiler_agent(df: pd.DataFrame, source_name: str) -> dict[str, Any]:
    """Agent step 1: profile the uploaded dataset for downstream analysis."""
    date_range = "未识别"
    if "Order Date" in df.columns and df["Order Date"].notna().any():
        start = df["Order Date"].min().strftime("%Y-%m-%d")
        end = df["Order Date"].max().strftime("%Y-%m-%d")
        date_range = f"{start} 至 {end}"

    schema = pd.DataFrame(
        [
            {
                "字段名": column,
                "字段类型": str(df[column].dtype),
                "缺失值": int(df[column].isna().sum()),
                "示例值": "" if df.empty else str(df[column].iloc[0]),
            }
            for column in df.columns
        ]
    )

    return {
        "overview": {
            "source_name": source_name,
            "rows": int(df.shape[0]),
            "columns": int(df.shape[1]),
            "date_range": date_range,
        },
        "preview": df.head(20),
        "schema": schema,
    }


def business_insight_agent(df: pd.DataFrame) -> list[dict[str, str]]:
    """Agent step 2: translate metrics into structured business insights."""
    return find_business_insights(df)


def product_suggestion_agent(df: pd.DataFrame) -> list[dict[str, str]]:
    """Agent step 3: convert analytical findings into product and growth actions."""
    return generate_product_suggestions(df)


def _format_money(value: float) -> str:
    return f"¥{value:,.0f}"


def _format_percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def _build_report_context(
    kpis: dict[str, Any], insights: list[dict[str, str]], suggestions: list[dict[str, str]]
) -> str:
    insight_text = "\n".join(
        f"- {item['title']}：{item['finding']} {item['evidence']}" for item in insights[:8]
    )
    suggestion_text = "\n".join(
        f"- {item['建议标题']}（{item['建议类型']}，优先级{item['优先级']}）：{item['价值判断']}"
        for item in suggestions[:6]
    )
    return f"""
核心指标：
- 总销售额：{_format_money(kpis['total_sales'])}
- 总利润：{_format_money(kpis['total_profit'])}
- 订单数：{kpis['order_count']}
- 利润率：{_format_percent(kpis['profit_margin'])}
- 平均客单价：{_format_money(kpis['average_order_value'])}
- 客户数量：{kpis['customer_count']}

业务洞察：
{insight_text}

产品建议：
{suggestion_text}
"""


def _local_rule_based_report(
    kpis: dict[str, Any], insights: list[dict[str, str]], suggestions: list[dict[str, str]]
) -> str:
    top_risks = [item for item in insights if item.get("severity") == "risk"][:3]
    opportunities = [item for item in insights if item.get("severity") == "opportunity"][:3]
    high_priority = [item for item in suggestions if item.get("优先级") == "高"][:4]

    risk_text = "\n".join(
        f"- {item['title']}：{item['finding']} {item['implication']}" for item in top_risks
    ) or "- 当前未发现明显高风险项，建议继续扩大样本并关注利润波动。"
    opportunity_text = "\n".join(
        f"- {item['title']}：{item['finding']} {item['implication']}" for item in opportunities
    ) or "- 当前机会点主要来自客户、区域和品类维度的持续精细化运营。"
    suggestion_text = "\n".join(
        f"- {item['建议标题']}：影响 {item['影响指标']}，复杂度 {item['实施复杂度']}。"
        for item in high_priority
    ) or "- 优先建设经营指标监控、客户分层和折扣预警能力。"

    return f"""
### 总体经营表现
- 当前总销售额为 **{_format_money(kpis['total_sales'])}**，总利润为 **{_format_money(kpis['total_profit'])}**，整体利润率为 **{_format_percent(kpis['profit_margin'])}**。
- 平均客单价为 **{_format_money(kpis['average_order_value'])}**，覆盖客户 **{kpis['customer_count']}** 个，具备从客户、区域和品类维度继续拆解增长质量的基础。

### 关键问题
{risk_text}

### 增长机会
{opportunity_text}

### 产品建议
{suggestion_text}

### 下一步行动计划
- 先建立区域、品类、客户和折扣四类核心指标监控，确保管理者能快速定位利润异常。
- 对负利润和高折扣订单进行明细复盘，形成折扣审批阈值和利润底线规则。
- 以 Top 客户和高利润品类为切入点，设计客户分层运营、重点客户维护和高毛利组合推荐。
"""


def report_agent(
    df: pd.DataFrame,
    kpis: dict[str, Any] | None = None,
    insights: list[dict[str, str]] | None = None,
    suggestions: list[dict[str, str]] | None = None,
) -> dict[str, str]:
    """Agent step 4: generate an executive report, with optional OpenAI support."""
    load_dotenv()
    kpis = kpis or calculate_kpis(df)
    insights = insights or business_insight_agent(df)
    suggestions = suggestions or product_suggestion_agent(df)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    context = _build_report_context(kpis, insights, suggestions)

    if api_key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=model,
                temperature=0.25,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一名面向 B端销售运营和数据产品岗位的经营分析顾问，请输出清晰、克制、可落地的中文经营分析报告。",
                    },
                    {
                        "role": "user",
                        "content": f"请基于以下数据摘要输出报告，结构必须包含：总体经营表现、关键问题、增长机会、产品建议、下一步行动计划。\n{context}",
                    },
                ],
            )
            content = response.choices[0].message.content
            if content:
                return {
                    "source": "OpenAI",
                    "notice": f"已使用 {model} 生成报告。",
                    "report": content,
                }
        except Exception as exc:
            return {
                "source": "本地规则",
                "notice": f"OpenAI 调用失败，已自动切换本地报告：{exc}",
                "report": _local_rule_based_report(kpis, insights, suggestions),
            }

    return {
        "source": "本地规则",
        "notice": "未配置 OPENAI_API_KEY，使用本地规则生成报告。",
        "report": _local_rule_based_report(kpis, insights, suggestions),
    }
