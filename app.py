from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*args, **kwargs) -> bool:
        return False

from src.agents import (
    business_insight_agent,
    data_profiler_agent,
    product_suggestion_agent,
    report_agent,
)
from src.analysis import calculate_kpis
from src.data_processing import load_data, prepare_data, validate_data
from src.visualization import (
    plot_category_profit,
    plot_discount_profit,
    plot_region_sales,
    plot_sales_trend,
    plot_top_customers,
)
from style import apply_style


BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DATA_PATH = BASE_DIR / "sample_sales_data.csv"


st.set_page_config(
    page_title="销售增长洞察平台",
    page_icon="📈",
    layout="wide",
)

load_dotenv()
apply_style()


def format_currency(value: float) -> str:
    return f"¥{value:,.0f}"


def format_percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def render_metric_card(label: str, value: str, helper: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{escape(label)}</div>
            <div class="metric-value">{escape(value)}</div>
            <div class="metric-helper">{escape(helper)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_badge(text: str, level: str = "neutral") -> str:
    safe_text = escape(text)
    safe_level = escape(level)
    return f'<span class="badge badge-{safe_level}">{safe_text}</span>'


def render_hero() -> None:
    st.markdown(
        """
        <section class="hero">
            <div class="hero-kicker">Sales Growth Insight Agent</div>
            <h1>销售增长洞察平台</h1>
            <p>
                面向 B端产品、销售运营和经营分析场景的数据产品 Demo。上传销售数据后，
                系统会自动识别关键指标，生成图表、业务洞察和产品增长建议。
            </p>
            <div class="hero-tags">
                <span>销售数据分析</span>
                <span>客户价值洞察</span>
                <span>产品增长建议</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_dataframe_profile(profile: dict) -> None:
    overview = profile["overview"]
    st.markdown(
        f"""
        <div class="source-strip">
            <div>
                <span class="strip-label">当前数据源</span>
                <strong>{escape(overview["source_name"])}</strong>
            </div>
            <div>
                <span class="strip-label">数据规模</span>
                <strong>{overview["rows"]:,} 行 · {overview["columns"]:,} 列</strong>
            </div>
            <div>
                <span class="strip-label">日期范围</span>
                <strong>{escape(overview["date_range"])}</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    preview_tab, schema_tab = st.tabs(["数据预览", "字段信息"])
    with preview_tab:
        st.dataframe(profile["preview"], width="stretch", height=420)
    with schema_tab:
        st.dataframe(profile["schema"], width="stretch", height=420)


def render_insights(insights: list[dict]) -> None:
    for item in insights:
        severity = item.get("severity", "neutral")
        st.markdown(
            f"""
            <div class="insight-card">
                <div class="card-title-row">
                    <h4>{escape(item["title"])}</h4>
                    {render_badge(item.get("severity_label", "观察"), severity)}
                </div>
                <p class="insight-finding">{escape(item["finding"])}</p>
                <p><strong>数据证据：</strong>{escape(item["evidence"])}</p>
                <p><strong>业务含义：</strong>{escape(item["implication"])}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_suggestions(suggestions: list[dict]) -> None:
    priority_level = {"高": "high", "中": "medium", "低": "low"}
    cols = st.columns(2)
    for index, suggestion in enumerate(suggestions):
        with cols[index % 2]:
            priority = suggestion.get("优先级", "中")
            st.markdown(
                f"""
                <div class="suggestion-card">
                    <div class="card-title-row">
                        <h4>{escape(suggestion["建议标题"])}</h4>
                        {render_badge(priority, priority_level.get(priority, "medium"))}
                    </div>
                    <div class="suggestion-type">{escape(suggestion["建议类型"])}</div>
                    <p><strong>数据证据：</strong>{escape(suggestion["数据证据"])}</p>
                    <p><strong>价值判断：</strong>{escape(suggestion["价值判断"])}</p>
                    <p><strong>影响指标：</strong>{escape(suggestion["影响指标"])}</p>
                    <p><strong>实施复杂度：</strong>{escape(suggestion["实施复杂度"])}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def get_current_dataset(uploaded_file, use_sample: bool) -> tuple[pd.DataFrame, str]:
    if uploaded_file is not None and not use_sample:
        return load_data(uploaded_file), uploaded_file.name
    return load_data(SAMPLE_DATA_PATH), "内置样例数据 sample_sales_data.csv"


def main() -> None:
    render_hero()

    st.markdown('<div class="section-title">数据上传</div>', unsafe_allow_html=True)
    upload_col, option_col = st.columns([3, 1])
    with upload_col:
        uploaded_file = st.file_uploader("上传销售数据 CSV", type=["csv"])
    with option_col:
        use_sample = st.toggle("使用内置样例数据", value=uploaded_file is None)

    raw_df, source_name = get_current_dataset(uploaded_file, use_sample)
    df = prepare_data(raw_df)
    validation = validate_data(df)

    if validation["warnings"]:
        for warning in validation["warnings"]:
            st.warning(warning)
    if not validation["is_valid"]:
        for error in validation["errors"]:
            st.error(error)
        st.stop()

    profile = data_profiler_agent(df, source_name=source_name)
    render_dataframe_profile(profile)

    kpis = calculate_kpis(df)
    insights = business_insight_agent(df)
    suggestions = product_suggestion_agent(df)

    st.markdown('<div class="section-title">核心经营指标</div>', unsafe_allow_html=True)
    metric_cols = st.columns(6)
    metrics = [
        ("总销售额", format_currency(kpis["total_sales"]), "Sales 合计"),
        ("总利润", format_currency(kpis["total_profit"]), "Profit 合计"),
        ("订单数", f"{kpis['order_count']:,}", "按记录行计算"),
        ("利润率", format_percent(kpis["profit_margin"]), "利润 / 销售额"),
        ("平均客单价", format_currency(kpis["average_order_value"]), "销售额 / 订单数"),
        ("客户数量", f"{kpis['customer_count']:,}", "去重客户数"),
    ]
    for col, metric in zip(metric_cols, metrics):
        with col:
            render_metric_card(*metric)

    st.markdown('<div class="section-title">图表分析</div>', unsafe_allow_html=True)
    chart_col_1, chart_col_2 = st.columns(2)
    with chart_col_1:
        st.plotly_chart(plot_sales_trend(df))
        st.plotly_chart(plot_category_profit(df))
        st.plotly_chart(plot_discount_profit(df))
    with chart_col_2:
        st.plotly_chart(plot_region_sales(df))
        st.plotly_chart(plot_top_customers(df))

    st.markdown('<div class="section-title">业务洞察</div>', unsafe_allow_html=True)
    render_insights(insights)

    st.markdown('<div class="section-title">产品建议与价值判断</div>', unsafe_allow_html=True)
    render_suggestions(suggestions)

    st.markdown('<div class="section-title">AI 经营报告</div>', unsafe_allow_html=True)
    report_result = report_agent(df, kpis, insights, suggestions)
    source_level = "high" if report_result["source"] == "OpenAI" else "neutral"
    st.markdown(
        f"""
        <div class="report-source">
            报告生成方式：{render_badge(report_result["source"], source_level)}
            <span>{escape(report_result["notice"])}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(report_result["report"])

    st.markdown('<div class="section-title">简历项目描述</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="resume-card">
            <h3>销售增长洞察平台｜独立开发</h3>
            <p>• 基于 Python、Streamlit 和 Pandas 构建销售数据分析平台，支持 CSV 上传、指标计算、图表分析和业务洞察输出；</p>
            <p>• 围绕销售额、利润率、区域表现、客户价值和品类结构建立经营分析框架；</p>
            <p>• 设计产品建议模块，将数据结果转化为客户增长、产品策略和经营优化建议；</p>
            <p>• 探索数据产品在 B端销售运营和产品决策场景中的应用。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
