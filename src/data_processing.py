from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


CANONICAL_COLUMNS: dict[str, list[str]] = {
    "Order Date": ["order_date", "date", "订单日期", "下单日期"],
    "Region": ["region", "area", "区域", "地区"],
    "Segment": ["segment", "customer_segment", "客户类型", "客群"],
    "Category": ["category", "product_category", "品类", "产品品类"],
    "Sub-Category": ["sub_category", "subcategory", "子品类", "二级品类"],
    "Product Name": ["product", "product_name", "产品名称", "商品名称"],
    "Customer ID": ["customer_id", "客户id", "客户编号"],
    "Customer Name": ["customer", "customer_name", "客户名称", "客户"],
    "Sales": ["sales", "revenue", "amount", "销售额", "收入", "成交金额"],
    "Profit": ["profit", "margin_amount", "利润", "毛利"],
    "Quantity": ["quantity", "qty", "销量", "数量"],
    "Discount": ["discount", "折扣", "折扣率"],
}

TEXT_COLUMNS = [
    "Region",
    "Segment",
    "Category",
    "Sub-Category",
    "Product Name",
    "Customer ID",
    "Customer Name",
]

NUMERIC_COLUMNS = ["Sales", "Profit", "Quantity", "Discount"]


def _normalize_column_name(name: Any) -> str:
    normalized = str(name).strip().lower()
    for char in [" ", "_", "-", ".", "/", "\\", "（", "）", "(", ")"]:
        normalized = normalized.replace(char, "")
    return normalized


def load_data(source: str | Path | Any) -> pd.DataFrame:
    """Load CSV data from a local path or Streamlit uploaded file."""
    return pd.read_csv(source)


def detect_columns(df: pd.DataFrame) -> dict[str, str | None]:
    """Detect common sales dataset fields and map them to canonical names."""
    column_index = {_normalize_column_name(col): col for col in df.columns}
    detected: dict[str, str | None] = {}

    for canonical, aliases in CANONICAL_COLUMNS.items():
        candidates = [canonical, *aliases]
        matched = None
        for candidate in candidates:
            normalized = _normalize_column_name(candidate)
            if normalized in column_index:
                matched = column_index[normalized]
                break
        detected[canonical] = matched

    return detected


def prepare_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean, standardize, and enrich the uploaded sales data."""
    prepared = df.copy()
    prepared.columns = [str(col).strip() for col in prepared.columns]

    detected = detect_columns(prepared)
    rename_map = {
        actual: canonical
        for canonical, actual in detected.items()
        if actual is not None and actual != canonical
    }
    prepared = prepared.rename(columns=rename_map)

    if "Order Date" in prepared.columns:
        prepared["Order Date"] = pd.to_datetime(prepared["Order Date"], errors="coerce")
        prepared["Month"] = prepared["Order Date"].dt.to_period("M").astype(str)

    for col in TEXT_COLUMNS:
        if col in prepared.columns:
            prepared[col] = prepared[col].fillna("未填写").astype(str)

    for col in NUMERIC_COLUMNS:
        if col in prepared.columns:
            prepared[col] = pd.to_numeric(prepared[col], errors="coerce")

    if "Quantity" not in prepared.columns:
        prepared["Quantity"] = 1
    if "Discount" not in prepared.columns:
        prepared["Discount"] = 0.0

    for col in NUMERIC_COLUMNS:
        if col in prepared.columns:
            prepared[col] = prepared[col].fillna(0)

    if "Discount" in prepared.columns and prepared["Discount"].max() > 1:
        prepared["Discount"] = prepared["Discount"] / 100

    return prepared


def validate_data(df: pd.DataFrame) -> dict[str, list[str] | bool]:
    """Validate the minimum fields needed by the insight workflow."""
    errors: list[str] = []
    warnings: list[str] = []

    required_columns = ["Order Date", "Sales", "Profit"]
    for column in required_columns:
        if column not in df.columns:
            errors.append(f"缺少必要字段：{column}。请检查 CSV 字段名或补充对应数据。")

    recommended_columns = ["Region", "Category", "Customer Name", "Segment"]
    for column in recommended_columns:
        if column not in df.columns:
            warnings.append(f"建议补充字段：{column}，否则部分经营洞察会降级展示。")

    if "Order Date" in df.columns and df["Order Date"].isna().all():
        errors.append("Order Date 字段无法解析为日期，请使用 YYYY-MM-DD 等标准日期格式。")

    if "Sales" in df.columns and df["Sales"].sum() <= 0:
        errors.append("Sales 合计必须大于 0，当前数据无法计算销售指标。")

    if "Profit" in df.columns and df["Profit"].isna().all():
        errors.append("Profit 字段没有可用数值，当前数据无法计算利润指标。")

    return {"is_valid": len(errors) == 0, "errors": errors, "warnings": warnings}
