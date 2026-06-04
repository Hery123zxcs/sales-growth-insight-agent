from __future__ import annotations

import streamlit as st


STYLE_CSS = """
<style>
:root {
    --primary: #123b63;
    --primary-strong: #0a2a45;
    --primary-soft: #e8f0f8;
    --bg: #f4f7fb;
    --card: #ffffff;
    --text: #172033;
    --muted: #5b677a;
    --line: #dbe3ee;
    --shadow: 0 10px 24px rgba(18, 59, 99, 0.08);
    --success: #0f766e;
    --warning: #b45309;
    --danger: #b42318;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

html, body, [class*="css"] {
    font-family: "Inter", "Segoe UI", "Microsoft YaHei", Arial, sans-serif;
    color: var(--text);
    letter-spacing: 0;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1320px;
}

.hero {
    background: linear-gradient(135deg, #0a2a45 0%, #123b63 56%, #1e5b86 100%);
    color: #ffffff;
    border-radius: 8px;
    padding: 34px 38px;
    box-shadow: var(--shadow);
    margin-bottom: 22px;
}

.hero-kicker {
    color: #b8d3ea;
    font-size: 0.88rem;
    font-weight: 700;
    margin-bottom: 10px;
}

.hero h1 {
    color: #ffffff;
    margin: 0 0 12px;
    font-size: 2.3rem;
    line-height: 1.2;
    letter-spacing: 0;
}

.hero p {
    color: #e9f2fb;
    max-width: 900px;
    font-size: 1rem;
    line-height: 1.75;
    margin: 0;
}

.hero-tags {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 22px;
}

.hero-tags span,
.badge {
    display: inline-flex;
    align-items: center;
    min-height: 28px;
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 0.82rem;
    font-weight: 700;
    line-height: 1.2;
}

.hero-tags span {
    background: rgba(255, 255, 255, 0.13);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.24);
}

.section-title {
    color: var(--primary-strong);
    font-size: 1.18rem;
    font-weight: 800;
    margin: 28px 0 14px;
}

.source-strip {
    display: grid;
    grid-template-columns: 1.4fr 1fr 1.2fr;
    gap: 12px;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 8px;
    box-shadow: var(--shadow);
    padding: 16px;
    margin: 8px 0 16px;
}

.source-strip strong {
    display: block;
    color: var(--text);
    margin-top: 4px;
}

.strip-label,
.metric-label,
.metric-helper,
.suggestion-type {
    color: var(--muted);
    font-size: 0.82rem;
}

.metric-card,
.insight-card,
.suggestion-card,
.resume-card {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 8px;
    box-shadow: var(--shadow);
}

.metric-card {
    min-height: 126px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.metric-value {
    color: var(--primary-strong);
    font-size: 1.42rem;
    font-weight: 800;
    line-height: 1.25;
    overflow-wrap: anywhere;
}

.metric-helper {
    line-height: 1.35;
}

.insight-card,
.suggestion-card,
.resume-card {
    padding: 18px 20px;
    margin-bottom: 12px;
}

.card-title-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 8px;
}

.card-title-row h4 {
    color: var(--primary-strong);
    font-size: 1rem;
    line-height: 1.35;
    margin: 0;
    letter-spacing: 0;
}

.insight-card p,
.suggestion-card p,
.resume-card p {
    color: var(--text);
    line-height: 1.65;
    margin: 7px 0 0;
    font-size: 0.94rem;
}

.insight-finding {
    color: var(--primary) !important;
    font-weight: 700;
}

.suggestion-type {
    color: var(--primary);
    font-weight: 800;
    margin-bottom: 8px;
}

.badge-neutral {
    color: var(--primary);
    background: var(--primary-soft);
}

.badge-high {
    color: #ffffff;
    background: var(--danger);
}

.badge-medium {
    color: #ffffff;
    background: var(--warning);
}

.badge-low {
    color: #ffffff;
    background: var(--success);
}

.badge-risk {
    color: #ffffff;
    background: var(--danger);
}

.badge-opportunity {
    color: #ffffff;
    background: var(--success);
}

.badge-watch {
    color: #ffffff;
    background: var(--warning);
}

.report-source {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    margin: 0 0 12px;
    color: var(--muted);
}

.resume-card h3 {
    color: var(--primary-strong);
    margin: 0 0 12px;
    font-size: 1.08rem;
    letter-spacing: 0;
}

div[data-testid="stFileUploader"] section {
    background: var(--card);
    border-color: var(--line);
    border-radius: 8px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    background: #ffffff;
    border-radius: 8px 8px 0 0;
    color: var(--primary);
    font-weight: 700;
}

@media (max-width: 900px) {
    .source-strip {
        grid-template-columns: 1fr;
    }

    .hero {
        padding: 26px 22px;
    }

    .hero h1 {
        font-size: 1.8rem;
    }
}
</style>
"""


def apply_style() -> None:
    st.markdown(STYLE_CSS, unsafe_allow_html=True)
