from __future__ import annotations

import pandas as pd


def _profit_margin(profit: float, sales: float) -> float:
    return profit / sales if sales else 0.0


def _as_percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def _as_money(value: float) -> str:
    return f"¥{value:,.0f}"


def calculate_kpis(df: pd.DataFrame) -> dict[str, float | int]:
    total_sales = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())
    order_count = int(len(df))
    customer_count = int(df["Customer ID"].nunique()) if "Customer ID" in df.columns else 0

    return {
        "total_sales": total_sales,
        "total_profit": total_profit,
        "order_count": order_count,
        "profit_margin": _profit_margin(total_profit, total_sales),
        "average_order_value": total_sales / order_count if order_count else 0,
        "customer_count": customer_count,
    }


def region_performance_analysis(df: pd.DataFrame) -> pd.DataFrame:
    if "Region" not in df.columns:
        return pd.DataFrame()

    grouped = (
        df.groupby("Region", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Sales", "size"),
            Customers=("Customer ID", "nunique") if "Customer ID" in df.columns else ("Sales", "size"),
        )
        .sort_values("Sales", ascending=False)
    )
    grouped["Profit Margin"] = grouped.apply(
        lambda row: _profit_margin(row["Profit"], row["Sales"]), axis=1
    )
    return grouped.reset_index(drop=True)


def category_profit_analysis(df: pd.DataFrame) -> pd.DataFrame:
    if "Category" not in df.columns:
        return pd.DataFrame()

    grouped = (
        df.groupby("Category", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Sales", "size"))
        .sort_values("Profit", ascending=True)
    )
    grouped["Profit Margin"] = grouped.apply(
        lambda row: _profit_margin(row["Profit"], row["Sales"]), axis=1
    )
    return grouped.reset_index(drop=True)


def customer_value_analysis(df: pd.DataFrame) -> pd.DataFrame:
    if "Customer Name" not in df.columns:
        return pd.DataFrame()

    id_agg = ("Customer ID", "first") if "Customer ID" in df.columns else ("Customer Name", "first")
    grouped = (
        df.groupby("Customer Name", as_index=False)
        .agg(
            Customer_ID=id_agg,
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Sales", "size"),
        )
        .sort_values("Sales", ascending=False)
    )
    grouped["Average Order Value"] = grouped["Sales"] / grouped["Orders"]
    grouped["Profit Margin"] = grouped.apply(
        lambda row: _profit_margin(row["Profit"], row["Sales"]), axis=1
    )
    return grouped.reset_index(drop=True)


def discount_profit_analysis(df: pd.DataFrame) -> pd.DataFrame:
    if "Discount" not in df.columns:
        return pd.DataFrame()

    bucketed = df.copy()
    bucketed["Discount Bucket"] = pd.cut(
        bucketed["Discount"],
        bins=[-0.001, 0.05, 0.15, 0.25, 1.0],
        labels=["0-5%", "5-15%", "15-25%", "25%+"],
    )
    grouped = (
        bucketed.groupby("Discount Bucket", observed=True)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Sales", "size"))
        .reset_index()
    )
    grouped["Profit Margin"] = grouped.apply(
        lambda row: _profit_margin(row["Profit"], row["Sales"]), axis=1
    )
    return grouped


def find_business_insights(df: pd.DataFrame) -> list[dict[str, str]]:
    insights: list[dict[str, str]] = []
    kpis = calculate_kpis(df)
    total_sales = float(kpis["total_sales"])

    region_df = region_performance_analysis(df)
    if not region_df.empty:
        top_region = region_df.sort_values("Sales", ascending=False).iloc[0]
        weak_region = region_df.sort_values("Profit Margin", ascending=True).iloc[0]
        insights.append(
            {
                "title": "区域销售贡献出现头部集中",
                "finding": f"{top_region['Region']} 是当前销售额最高区域。",
                "evidence": f"该区域销售额为 {_as_money(top_region['Sales'])}，贡献整体销售额的 {_as_percent(top_region['Sales'] / total_sales)}。",
                "implication": "销售增长可以优先复用该区域的渠道打法，同时关注其他区域的销售转化差距。",
                "severity": "opportunity",
                "severity_label": "机会",
            }
        )
        insights.append(
            {
                "title": "低利润区域需要经营修复",
                "finding": f"{weak_region['Region']} 的利润率最低。",
                "evidence": f"该区域利润率为 {_as_percent(weak_region['Profit Margin'])}，利润为 {_as_money(weak_region['Profit'])}。",
                "implication": "如果低利润由折扣、品类结构或履约成本导致，需要拆解原因并建立区域利润看板。",
                "severity": "risk",
                "severity_label": "风险",
            }
        )

    category_df = category_profit_analysis(df)
    if not category_df.empty:
        weak_category = category_df.iloc[0]
        strong_category = category_df.sort_values("Profit Margin", ascending=False).iloc[0]
        insights.append(
            {
                "title": "品类利润结构不均衡",
                "finding": f"{weak_category['Category']} 是当前利润最弱品类。",
                "evidence": f"该品类利润为 {_as_money(weak_category['Profit'])}，利润率为 {_as_percent(weak_category['Profit Margin'])}。",
                "implication": "需要判断该品类是战略引流、价格体系问题，还是低毛利 SKU 占比过高。",
                "severity": "risk",
                "severity_label": "风险",
            }
        )
        insights.append(
            {
                "title": "高利润品类具备放大空间",
                "finding": f"{strong_category['Category']} 的利润率表现最好。",
                "evidence": f"该品类利润率为 {_as_percent(strong_category['Profit Margin'])}，销售额为 {_as_money(strong_category['Sales'])}。",
                "implication": "可围绕高毛利品类优化推荐位、套餐组合和销售激励，提升整体利润质量。",
                "severity": "opportunity",
                "severity_label": "机会",
            }
        )

    if "Discount" in df.columns:
        high_discount = df[df["Discount"] >= 0.25]
        normal_discount = df[df["Discount"] < 0.15]
        if not high_discount.empty:
            high_margin = _profit_margin(high_discount["Profit"].sum(), high_discount["Sales"].sum())
            normal_margin = _profit_margin(
                normal_discount["Profit"].sum(), normal_discount["Sales"].sum()
            )
            negative_count = int((high_discount["Profit"] < 0).sum())
            insights.append(
                {
                    "title": "高折扣正在侵蚀利润",
                    "finding": "高折扣订单的利润率明显承压。",
                    "evidence": f"25% 以上折扣订单利润率为 {_as_percent(high_margin)}，低折扣订单利润率为 {_as_percent(normal_margin)}，其中 {negative_count} 笔高折扣订单为负利润。",
                    "implication": "建议对高折扣订单设置利润校验和审批阈值，避免销售额增长掩盖利润损失。",
                    "severity": "risk",
                    "severity_label": "风险",
                }
            )

    customer_df = customer_value_analysis(df)
    if not customer_df.empty:
        top_10_sales = customer_df.head(10)["Sales"].sum()
        top_customer = customer_df.iloc[0]
        insights.append(
            {
                "title": "Top 客户贡献值得重点经营",
                "finding": f"Top 10 客户贡献了 {_as_percent(top_10_sales / total_sales)} 的销售额。",
                "evidence": f"第一大客户 {top_customer['Customer Name']} 销售额为 {_as_money(top_customer['Sales'])}，利润率为 {_as_percent(top_customer['Profit Margin'])}。",
                "implication": "需要建立重点客户维护机制，同时避免收入过度依赖少数客户。",
                "severity": "watch",
                "severity_label": "观察",
            }
        )

    negative_orders = int((df["Profit"] < 0).sum())
    if negative_orders:
        negative_sales = float(df.loc[df["Profit"] < 0, "Sales"].sum())
        insights.append(
            {
                "title": "负利润订单需要被产品化监控",
                "finding": f"当前存在 {negative_orders} 笔负利润订单。",
                "evidence": f"负利润订单对应销售额为 {_as_money(negative_sales)}，占整体销售额 {_as_percent(negative_sales / total_sales)}。",
                "implication": "建议在销售流程中增加利润底线提示，把事后分析前置为过程管控。",
                "severity": "risk",
                "severity_label": "风险",
            }
        )

    if not category_df.empty:
        total_margin = _profit_margin(df["Profit"].sum(), df["Sales"].sum())
        high_sales_low_profit = category_df[
            (category_df["Sales"] > category_df["Sales"].median())
            & (category_df["Profit Margin"] < total_margin)
        ]
        if not high_sales_low_profit.empty:
            item = high_sales_low_profit.sort_values("Sales", ascending=False).iloc[0]
            insights.append(
                {
                    "title": "存在高销售低利润场景",
                    "finding": f"{item['Category']} 销售规模较高但利润率低于整体水平。",
                    "evidence": f"该品类销售额为 {_as_money(item['Sales'])}，利润率为 {_as_percent(item['Profit Margin'])}，整体利润率为 {_as_percent(total_margin)}。",
                    "implication": "该类业务适合做价格、折扣和 SKU 结构复盘，防止规模扩张带来利润稀释。",
                    "severity": "watch",
                    "severity_label": "观察",
                }
            )

    return insights[:8]


def generate_product_suggestions(df: pd.DataFrame) -> list[dict[str, str]]:
    region_df = region_performance_analysis(df)
    category_df = category_profit_analysis(df)
    customer_df = customer_value_analysis(df)

    weak_region = region_df.sort_values("Profit Margin").iloc[0] if not region_df.empty else None
    weak_category = category_df.iloc[0] if not category_df.empty else None
    top_10_share = (
        customer_df.head(10)["Sales"].sum() / df["Sales"].sum() if not customer_df.empty else 0
    )
    high_discount = df[df["Discount"] >= 0.25] if "Discount" in df.columns else pd.DataFrame()
    high_discount_margin = (
        _profit_margin(high_discount["Profit"].sum(), high_discount["Sales"].sum())
        if not high_discount.empty
        else 0
    )

    suggestions = [
        {
            "建议标题": "针对低利润区域建立利润修复专项",
            "建议类型": "经营策略",
            "数据证据": (
                f"{weak_region['Region']} 利润率最低，为 {_as_percent(weak_region['Profit Margin'])}，利润 {_as_money(weak_region['Profit'])}。"
                if weak_region is not None
                else "当前数据暂未识别区域字段，建议补充区域维度后定位利润短板。"
            ),
            "价值判断": "区域销售额不能单独作为增长质量判断标准，低利润区域应优先复盘折扣、产品组合和交付成本。",
            "影响指标": "利润率、区域利润、销售费用效率",
            "优先级": "高",
            "实施复杂度": "中",
        },
        {
            "建议标题": "建立 Top 客户重点维护机制",
            "建议类型": "客户增长",
            "数据证据": f"Top 10 客户贡献销售额占比为 {_as_percent(top_10_share)}。",
            "价值判断": "重点客户通常决定短期收入稳定性，应配置续约提醒、拜访节奏、风险预警和增购机会识别。",
            "影响指标": "客户留存率、复购率、客单价、销售额",
            "优先级": "高" if top_10_share >= 0.45 else "中",
            "实施复杂度": "中",
        },
        {
            "建议标题": "优化低利润品类结构",
            "建议类型": "产品策略",
            "数据证据": (
                f"{weak_category['Category']} 利润最弱，利润 {_as_money(weak_category['Profit'])}，利润率 {_as_percent(weak_category['Profit Margin'])}。"
                if weak_category is not None
                else "当前数据暂未识别品类字段，建议补充品类维度后分析利润结构。"
            ),
            "价值判断": "低利润品类如果不是战略引流，应减少低毛利 SKU 曝光，并通过套餐、交叉销售和价格带调整改善利润。",
            "影响指标": "品类利润、毛利率、SKU 效率",
            "优先级": "高",
            "实施复杂度": "中",
        },
        {
            "建议标题": "建设经营分析仪表盘",
            "建议类型": "数据产品",
            "数据证据": f"当前数据已覆盖 {df.shape[0]} 笔订单、{df.shape[1]} 个字段，可形成销售额、利润率、客户和品类的持续监控。",
            "价值判断": "将一次性分析沉淀为仪表盘，可以帮助销售运营和管理者持续发现异常，而不是依赖人工拉数。",
            "影响指标": "分析效率、异常发现时效、经营复盘频率",
            "优先级": "中",
            "实施复杂度": "低",
        },
        {
            "建议标题": "设置高折扣预警与利润底线校验",
            "建议类型": "销售运营",
            "数据证据": f"25% 以上高折扣订单共 {len(high_discount)} 笔，利润率为 {_as_percent(high_discount_margin)}。",
            "价值判断": "折扣策略需要和利润目标联动，建议在报价或审批环节提示折扣风险，避免用亏损订单换取表面增长。",
            "影响指标": "折扣率、利润率、负利润订单数",
            "优先级": "高" if high_discount_margin < 0.08 else "中",
            "实施复杂度": "低",
        },
        {
            "建议标题": "建立客户分层运营机制",
            "建议类型": "客户增长",
            "数据证据": f"当前识别客户数量为 {customer_df.shape[0] if not customer_df.empty else 0}，客户销售额和利润率存在差异。",
            "价值判断": "按销售额、利润率和订单频次划分高价值、潜力、风险客户，可以提升销售资源配置效率。",
            "影响指标": "客户生命周期价值、复购率、销售转化率",
            "优先级": "中",
            "实施复杂度": "中",
        },
    ]
    return suggestions
