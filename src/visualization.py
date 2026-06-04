from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


PRIMARY_COLOR = "#123b63"
SECONDARY_COLOR = "#1f77b4"
RISK_COLOR = "#b42318"
OPPORTUNITY_COLOR = "#0f766e"


def _apply_layout(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title=title,
        template="plotly_white",
        height=390,
        margin=dict(l=20, r=20, t=62, b=28),
        title_font=dict(size=18, color="#0a2a45"),
        font=dict(color="#172033", family="Microsoft YaHei, Segoe UI, Arial"),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        legend_title_text="",
    )
    fig.update_xaxes(showgrid=False, linecolor="#dbe3ee")
    fig.update_yaxes(gridcolor="#edf2f7", zerolinecolor="#dbe3ee")
    return fig


def plot_sales_trend(df: pd.DataFrame) -> go.Figure:
    trend = (
        df.groupby("Month", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Month")
    )
    fig = px.line(
        trend,
        x="Month",
        y=["Sales", "Profit"],
        markers=True,
        color_discrete_sequence=[PRIMARY_COLOR, OPPORTUNITY_COLOR],
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=8))
    fig.update_yaxes(title="金额")
    fig.update_xaxes(title="")
    return _apply_layout(fig, "月度销售趋势")


def plot_region_sales(df: pd.DataFrame) -> go.Figure:
    region = (
        df.groupby("Region", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Sales", ascending=False)
    )
    fig = px.bar(
        region,
        x="Region",
        y="Sales",
        text_auto=".2s",
        hover_data={"Profit": ":,.0f", "Sales": ":,.0f"},
        color_discrete_sequence=[PRIMARY_COLOR],
    )
    fig.update_traces(marker_line_width=0, textposition="outside")
    fig.update_yaxes(title="销售额")
    fig.update_xaxes(title="")
    return _apply_layout(fig, "区域销售额")


def plot_category_profit(df: pd.DataFrame) -> go.Figure:
    category = (
        df.groupby("Category", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Profit", ascending=False)
    )
    colors = [OPPORTUNITY_COLOR if value >= 0 else RISK_COLOR for value in category["Profit"]]
    fig = go.Figure(
        data=[
            go.Bar(
                x=category["Category"],
                y=category["Profit"],
                marker_color=colors,
                text=[f"{value:,.0f}" for value in category["Profit"]],
                textposition="outside",
                hovertemplate="品类=%{x}<br>利润=%{y:,.0f}<extra></extra>",
            )
        ]
    )
    fig.update_yaxes(title="利润")
    fig.update_xaxes(title="")
    return _apply_layout(fig, "品类利润")


def plot_top_customers(df: pd.DataFrame) -> go.Figure:
    customer = (
        df.groupby("Customer Name", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Sales", ascending=False)
        .head(10)
        .sort_values("Sales", ascending=True)
    )
    fig = px.bar(
        customer,
        x="Sales",
        y="Customer Name",
        orientation="h",
        hover_data={"Profit": ":,.0f", "Sales": ":,.0f"},
        color_discrete_sequence=[SECONDARY_COLOR],
    )
    fig.update_yaxes(title="")
    fig.update_xaxes(title="销售额")
    return _apply_layout(fig, "客户销售额 Top 10")


def plot_discount_profit(df: pd.DataFrame) -> go.Figure:
    plot_df = df.copy()
    plot_df["Discount Label"] = (plot_df["Discount"] * 100).round(0).astype(int).astype(str) + "%"
    fig = px.scatter(
        plot_df,
        x="Discount",
        y="Profit",
        size="Sales",
        color="Region",
        hover_data=["Customer Name", "Category", "Sales", "Profit", "Discount Label"],
        color_discrete_sequence=["#123b63", "#1f77b4", "#0f766e", "#b45309", "#6b7280"],
    )
    fig.update_xaxes(title="折扣率", tickformat=".0%")
    fig.update_yaxes(title="利润")
    fig.add_hline(y=0, line_dash="dash", line_color=RISK_COLOR, opacity=0.7)
    return _apply_layout(fig, "折扣与利润关系")
