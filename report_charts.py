"""
report_charts.py — Plotly chart generation for the Report Generator page.

Two public APIs:
  generate_analytics_charts(df) → 5 specific charts for on-screen display and PDF
  generate_report_charts(df)    → legacy smart-detection charts (kept for compatibility)
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Optional

# ─────────────────────────────────────────────────────────────────────────────
# Shared dark theme
# ─────────────────────────────────────────────────────────────────────────────
_LAYOUT = dict(
    plot_bgcolor="#1a1f2e",
    paper_bgcolor="#161b27",
    font_color="#c9d1e0",
    font_family="sans-serif",
    title_font_size=15,
    title_font_color="#e2e8f0",
    legend=dict(
        bgcolor="#1a1f2e",
        bordercolor="#2d3a55",
        borderwidth=1,
        font_size=12,
    ),
    margin=dict(t=55, b=45, l=50, r=30),
    xaxis=dict(gridcolor="#21283a", linecolor="#2d3a55", zerolinecolor="#2d3a55"),
    yaxis=dict(gridcolor="#21283a", linecolor="#2d3a55", zerolinecolor="#2d3a55"),
)

PALETTE = [
    "#7c83fd", "#00cfff", "#48bb78",
    "#f6ad55", "#fc8181", "#b794f4",
    "#68d391", "#fbd38d", "#76e4f7",
]

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def _apply(fig: go.Figure, title: str = "") -> go.Figure:
    layout = dict(_LAYOUT)
    if title:
        layout["title"] = dict(text=title, x=0.03, xanchor="left")
    fig.update_layout(**layout)
    fig.update_traces(marker_line_color="rgba(0,0,0,0)")
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# Column helpers — case-insensitive lookup
# ─────────────────────────────────────────────────────────────────────────────

def _col(df: pd.DataFrame, name: str) -> Optional[str]:
    """Return the actual column name matching `name` (case-insensitive), or None."""
    mapping = {c.lower(): c for c in df.columns}
    return mapping.get(name.lower())


def _has(df: pd.DataFrame, *names: str) -> bool:
    """True if all named columns exist (case-insensitive)."""
    return all(_col(df, n) is not None for n in names)


def _sort_by_month(df: pd.DataFrame, month_col: str) -> pd.DataFrame:
    """Sort DataFrame rows in calendar-month order when Month column holds names."""
    # Deduplicate MONTH_ORDER while preserving order ("May" appears in both halves)
    seen: set = set()
    unique_order = [m for m in MONTH_ORDER if not (m in seen or seen.add(m))]  # type: ignore[func-returns-value]

    present = [m for m in unique_order if m in df[month_col].values]
    if present:
        df = df.copy()
        df[month_col] = pd.Categorical(
            df[month_col], categories=unique_order, ordered=True
        )
        df = df.sort_values(month_col)
        df[month_col] = df[month_col].astype(str)
    return df


# ─────────────────────────────────────────────────────────────────────────────
# Five specific analytics charts
# ─────────────────────────────────────────────────────────────────────────────

def chart_sales_by_category(df: pd.DataFrame) -> Optional[go.Figure]:
    """Bar chart: total Sales per Category."""
    cat = _col(df, "Category")
    sal = _col(df, "Sales")
    if not cat or not sal:
        return None

    grouped = (
        df.groupby(cat)[sal]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    grouped.columns = ["Category", "Sales"]

    fig = px.bar(
        grouped,
        x="Category",
        y="Sales",
        color="Category",
        color_discrete_sequence=PALETTE,
        template="plotly_dark",
        text="Sales",
    )
    fig.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside",
        textfont_size=10,
    )
    _apply(fig, "💼 Total Sales by Category")
    fig.update_layout(showlegend=False, bargap=0.35)
    return fig


def chart_profit_by_category(df: pd.DataFrame) -> Optional[go.Figure]:
    """Bar chart: total Profit per Category."""
    cat = _col(df, "Category")
    prf = _col(df, "Profit")
    if not cat or not prf:
        return None

    grouped = (
        df.groupby(cat)[prf]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    grouped.columns = ["Category", "Profit"]

    colors = ["#48bb78" if v >= 0 else "#fc8181" for v in grouped["Profit"]]

    fig = go.Figure(
        go.Bar(
            x=grouped["Category"],
            y=grouped["Profit"],
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{v:,.0f}" for v in grouped["Profit"]],
            textposition="outside",
            textfont=dict(color="#c9d1e0", size=10),
            hovertemplate="<b>%{x}</b><br>Profit: %{y:,.0f}<extra></extra>",
        )
    )
    _apply(fig, "💰 Total Profit by Category")
    fig.update_layout(bargap=0.35)
    fig.add_hline(y=0, line_color="#2d3a55", line_width=1)
    return fig


def chart_sales_trend_by_month(df: pd.DataFrame) -> Optional[go.Figure]:
    """Line chart: total Sales per Month."""
    mon = _col(df, "Month")
    sal = _col(df, "Sales")
    if not mon or not sal:
        return None

    monthly = df.groupby(mon)[sal].sum().reset_index()
    monthly.columns = ["Month", "Sales"]
    monthly = _sort_by_month(monthly, "Month")

    fig = go.Figure()

    # Area fill under the line
    fig.add_trace(go.Scatter(
        x=monthly["Month"], y=monthly["Sales"],
        mode="lines",
        fill="tozeroy",
        fillcolor="rgba(124,131,253,0.12)",
        line=dict(color="#7c83fd", width=0),
        showlegend=False,
        hoverinfo="skip",
    ))

    # Main line
    fig.add_trace(go.Scatter(
        x=monthly["Month"], y=monthly["Sales"],
        mode="lines+markers",
        name="Sales",
        line=dict(color="#7c83fd", width=2.5, shape="spline"),
        marker=dict(size=8, color="#7c83fd", line=dict(color="#161b27", width=2)),
        hovertemplate="<b>%{x}</b><br>Sales: %{y:,.0f}<extra></extra>",
    ))

    _apply(fig, "📈 Sales Trend by Month")
    fig.update_layout(showlegend=False)
    return fig


def chart_profit_trend_by_month(df: pd.DataFrame) -> Optional[go.Figure]:
    """Line chart: total Profit per Month."""
    mon = _col(df, "Month")
    prf = _col(df, "Profit")
    if not mon or not prf:
        return None

    monthly = df.groupby(mon)[prf].sum().reset_index()
    monthly.columns = ["Month", "Profit"]
    monthly = _sort_by_month(monthly, "Month")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=monthly["Month"], y=monthly["Profit"],
        mode="lines",
        fill="tozeroy",
        fillcolor="rgba(72,187,120,0.12)",
        line=dict(color="#48bb78", width=0),
        showlegend=False,
        hoverinfo="skip",
    ))

    fig.add_trace(go.Scatter(
        x=monthly["Month"], y=monthly["Profit"],
        mode="lines+markers",
        name="Profit",
        line=dict(color="#48bb78", width=2.5, shape="spline"),
        marker=dict(size=8, color="#48bb78", line=dict(color="#161b27", width=2)),
        hovertemplate="<b>%{x}</b><br>Profit: %{y:,.0f}<extra></extra>",
    ))

    _apply(fig, "📉 Profit Trend by Month")
    fig.update_layout(showlegend=False)
    return fig


def chart_sales_vs_profit(df: pd.DataFrame) -> Optional[go.Figure]:
    """Scatter chart: Sales (x) vs Profit (y), optionally coloured by Category."""
    sal = _col(df, "Sales")
    prf = _col(df, "Profit")
    if not sal or not prf:
        return None

    cat = _col(df, "Category")

    scatter_kwargs = dict(
        x=sal, y=prf,
        template="plotly_dark",
        opacity=0.8,
        color_discrete_sequence=PALETTE,
    )
    if cat and df[cat].nunique() <= 15:
        scatter_kwargs["color"] = cat

    fig = px.scatter(df, **scatter_kwargs)
    fig.update_traces(
        marker=dict(size=10, line=dict(color="#161b27", width=1.5)),
        hovertemplate=(
            f"<b>%{{customdata[0]}}</b><br>"
            f"Sales: %{{x:,.0f}}<br>Profit: %{{y:,.0f}}<extra></extra>"
        ) if cat else (
            "Sales: %{x:,.0f}<br>Profit: %{y:,.0f}<extra></extra>"
        ),
        customdata=df[[cat]].values if cat else None,
    )

    # Trend line via OLS
    try:
        import numpy as np
        m, b = np.polyfit(df[sal], df[prf], 1)
        x_range = [df[sal].min(), df[sal].max()]
        y_range = [m * x + b for x in x_range]
        fig.add_trace(go.Scatter(
            x=x_range, y=y_range,
            mode="lines",
            name="Trend",
            line=dict(color="#f6ad55", width=1.5, dash="dot"),
        ))
    except Exception:
        pass

    _apply(fig, "🔀 Sales vs Profit")
    fig.update_layout(
        xaxis_title="Sales",
        yaxis_title="Profit",
        legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center",
                    bgcolor="#1a1f2e", bordercolor="#2d3a55", borderwidth=1),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# Orchestrator — returns all 5 charts + a validation summary
# ─────────────────────────────────────────────────────────────────────────────

REQUIRED_COLUMNS = {
    "sales_by_category":    ("Category", "Sales"),
    "profit_by_category":   ("Category", "Profit"),
    "sales_trend":          ("Month",    "Sales"),
    "profit_trend":         ("Month",    "Profit"),
    "sales_vs_profit":      ("Sales",    "Profit"),
}

CHART_BUILDERS = {
    "sales_by_category":  chart_sales_by_category,
    "profit_by_category": chart_profit_by_category,
    "sales_trend":        chart_sales_trend_by_month,
    "profit_trend":       chart_profit_trend_by_month,
    "sales_vs_profit":    chart_sales_vs_profit,
}

CHART_TITLES = {
    "sales_by_category":  "Sales by Category",
    "profit_by_category": "Profit by Category",
    "sales_trend":        "Sales Trend by Month",
    "profit_trend":       "Profit Trend by Month",
    "sales_vs_profit":    "Sales vs Profit",
}


def generate_analytics_charts(df: pd.DataFrame) -> dict:
    """
    Build all 5 analytics charts.  Returns::

        {
          "figures":  {chart_key: go.Figure | None, ...},
          "missing":  {chart_key: (col_a, col_b), ...},   # keys with missing cols
          "warnings": [str, ...],
        }
    """
    figures  = {}
    missing  = {}
    warnings = []

    for key, builder in CHART_BUILDERS.items():
        req_cols = REQUIRED_COLUMNS[key]
        absent = [c for c in req_cols if _col(df, c) is None]
        if absent:
            figures[key] = None
            missing[key] = req_cols
            warnings.append(
                f"**{CHART_TITLES[key]}** — missing column(s): "
                + ", ".join(f"`{c}`" for c in absent)
            )
        else:
            try:
                figures[key] = builder(df)
            except Exception as exc:
                figures[key] = None
                warnings.append(f"**{CHART_TITLES[key]}** — rendering error: {exc}")

    return {"figures": figures, "missing": missing, "warnings": warnings}


# ─────────────────────────────────────────────────────────────────────────────
# Legacy smart-detection charts (kept for compatibility with older PDF path)
# ─────────────────────────────────────────────────────────────────────────────

_DATE_KEYS     = ("date", "time", "month", "period", "quarter", "year", "week", "day")
_CAT_KEYS      = ("category", "product", "region", "segment", "type", "group", "name", "rep")
_REVENUE_KEYS  = ("revenue", "sales", "income", "amount", "total", "turnover", "gross")
_PROFIT_KEYS   = ("profit", "net", "margin", "earnings", "gain")


def _find_col(df: pd.DataFrame, keywords: tuple, dtype: str = "any") -> Optional[str]:
    for kw in keywords:
        for col in df.columns:
            if kw in col.lower():
                if dtype == "numeric" and not pd.api.types.is_numeric_dtype(df[col]):
                    continue
                return col
    return None


def detect_columns(df: pd.DataFrame) -> dict:
    return {
        "date":     _find_col(df, _DATE_KEYS),
        "category": _find_col(df, _CAT_KEYS),
        "revenue":  _find_col(df, _REVENUE_KEYS, dtype="numeric"),
        "profit":   _find_col(df, _PROFIT_KEYS,  dtype="numeric"),
    }


def _empty(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, x=0.5, y=0.5, showarrow=False,
                       font=dict(color="#6b7789", size=13))
    fig.update_layout(plot_bgcolor="#1a1f2e", paper_bgcolor="#161b27",
                      xaxis_visible=False, yaxis_visible=False)
    return fig


def chart_sales_trend(df: pd.DataFrame, date_col: str, value_col: str) -> go.Figure:
    tmp = df[[date_col, value_col]].copy()
    try:
        tmp[date_col] = pd.to_datetime(tmp[date_col])
    except Exception:
        return _empty("Could not parse date column.")
    tmp["_m"] = tmp[date_col].dt.to_period("M").dt.to_timestamp()
    monthly = tmp.groupby("_m")[value_col].sum().reset_index()
    monthly.columns = ["Month", value_col]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly["Month"], y=monthly[value_col],
                             fill="tozeroy", fillcolor="rgba(124,131,253,0.12)",
                             line=dict(color="#7c83fd", width=0),
                             showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=monthly["Month"], y=monthly[value_col],
                             mode="lines+markers", name=value_col,
                             line=dict(color="#7c83fd", width=2.5, shape="spline"),
                             marker=dict(size=7, color="#7c83fd"),
                             hovertemplate="%{x|%b %Y}<br>%{y:,.0f}<extra></extra>"))
    _apply(fig, f"📈 {value_col} Trend by Month")
    return fig


def chart_profit_comparison(df: pd.DataFrame, cat_col: str, profit_col: str) -> go.Figure:
    grouped = df.groupby(cat_col)[profit_col].sum().sort_values(ascending=True).reset_index()
    colors = ["#48bb78" if v >= 0 else "#fc8181" for v in grouped[profit_col]]
    fig = go.Figure(go.Bar(x=grouped[profit_col], y=grouped[cat_col],
                           orientation="h", marker=dict(color=colors, line=dict(width=0)),
                           hovertemplate="<b>%{y}</b><br>%{x:,.0f}<extra></extra>"))
    _apply(fig, f"💰 {profit_col} by {cat_col}")
    fig.add_vline(x=0, line_color="#2d3a55", line_width=1.5)
    return fig


def chart_revenue_distribution(df: pd.DataFrame, cat_col: str, revenue_col: str) -> go.Figure:
    grouped = df.groupby(cat_col)[revenue_col].sum().sort_values(ascending=False).reset_index()
    grouped.columns = ["Category", "Revenue"]
    if len(grouped) > 10:
        top = grouped.head(9)
        other = pd.DataFrame([{"Category": "Other", "Revenue": grouped.iloc[9:]["Revenue"].sum()}])
        grouped = pd.concat([top, other], ignore_index=True)
    fig = make_subplots(rows=1, cols=2,
                        specs=[[{"type": "domain"}, {"type": "xy"}]],
                        column_widths=[0.45, 0.55])
    fig.add_trace(go.Pie(labels=grouped["Category"], values=grouped["Revenue"],
                         hole=0.52, marker=dict(colors=PALETTE[:len(grouped)],
                         line=dict(color="#161b27", width=2)),
                         textinfo="label+percent", textfont_size=11), row=1, col=1)
    bar_df = grouped.sort_values("Revenue", ascending=True)
    fig.add_trace(go.Bar(x=bar_df["Revenue"], y=bar_df["Category"],
                         orientation="h", marker=dict(color=PALETTE[:len(bar_df)]),
                         hovertemplate="<b>%{y}</b><br>%{x:,.0f}<extra></extra>"), row=1, col=2)
    fig.update_layout(title=dict(text="🥧 Revenue Distribution", x=0.03, xanchor="left",
                                 font=dict(size=15, color="#e2e8f0")),
                      plot_bgcolor="#1a1f2e", paper_bgcolor="#161b27",
                      font_color="#c9d1e0", showlegend=False,
                      margin=dict(t=55, b=45, l=50, r=50))
    fig.update_xaxes(gridcolor="#21283a", linecolor="#2d3a55", row=1, col=2)
    fig.update_yaxes(gridcolor="#21283a", linecolor="#2d3a55", row=1, col=2)
    return fig


def chart_revenue_vs_profit(df, date_col, revenue_col, profit_col) -> go.Figure:
    tmp = df[[date_col, revenue_col, profit_col]].copy()
    try:
        tmp[date_col] = pd.to_datetime(tmp[date_col])
    except Exception:
        return _empty("Could not parse date column.")
    tmp["_m"] = tmp[date_col].dt.to_period("M").dt.to_timestamp()
    monthly = tmp.groupby("_m")[[revenue_col, profit_col]].sum().reset_index()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly["_m"], y=monthly[revenue_col], name="Revenue",
                         marker=dict(color="#00cfff", opacity=0.75, line=dict(width=0))),
                  secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly["_m"], y=monthly[profit_col], name="Profit",
                             mode="lines+markers",
                             line=dict(color="#48bb78", width=2.5, shape="spline"),
                             marker=dict(size=7, color="#48bb78")),
                  secondary_y=True)
    _apply(fig, "📊 Revenue vs Profit by Month")
    fig.update_yaxes(title_text="Revenue", secondary_y=False, gridcolor="#21283a")
    fig.update_yaxes(title_text="Profit",  secondary_y=True,  gridcolor="rgba(0,0,0,0)")
    return fig


def generate_report_charts(df: pd.DataFrame) -> dict:
    """Legacy orchestrator used by the PDF path."""
    cols = detect_columns(df)
    date_col    = cols["date"]
    revenue_col = cols["revenue"]
    profit_col  = cols["profit"]
    cat_col     = cols["category"]

    charts: dict = {"_cols": cols}

    if date_col and revenue_col:
        charts["sales_trend"] = chart_sales_trend(df, date_col, revenue_col)
    else:
        charts["sales_trend"] = None

    if cat_col and profit_col:
        charts["profit_by_category"] = chart_profit_comparison(df, cat_col, profit_col)
    elif cat_col and revenue_col:
        charts["profit_by_category"] = chart_profit_comparison(df, cat_col, revenue_col)
    else:
        charts["profit_by_category"] = None

    if cat_col and revenue_col:
        charts["revenue_distribution"] = chart_revenue_distribution(df, cat_col, revenue_col)
    else:
        charts["revenue_distribution"] = None

    if date_col and revenue_col and profit_col:
        charts["revenue_vs_profit"] = chart_revenue_vs_profit(
            df, date_col, revenue_col, profit_col
        )
    else:
        charts["revenue_vs_profit"] = None

    return charts
