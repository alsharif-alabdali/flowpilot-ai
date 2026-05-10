import os
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

import io

import docx as python_docx

from ai_engine import AIEngine
from data_analyzer import DataAnalyzer
from database import Database
from pdf_generator import generate_pdf
from report_charts import generate_analytics_charts
from report_generator import ReportGenerator
from utils import extract_pdf_text, word_count

load_dotenv()

# ─────────────────────────────────────────────────────────────────────────────
# Page config — must be the very first Streamlit call
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FlowPilot AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# Global CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
/* ── Layout ───────────────────────────────────── */
.stApp { background-color: #0d1117; }

section[data-testid="stSidebar"] {
    background-color: #161b27;
    border-right: 1px solid #21283a;
}

/* ── KPI cards ───────────────────────────────── */
.kpi-card {
    background: linear-gradient(135deg, #1c2233 0%, #202840 100%);
    border: 1px solid #2d3a55;
    border-radius: 14px;
    padding: 22px 18px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.35);
    transition: transform .15s ease;
}
.kpi-card:hover { transform: translateY(-2px); }
.kpi-icon  { font-size: 1.7rem; line-height: 1; }
.kpi-value { font-size: 2rem; font-weight: 700; color: #7c83fd; margin: 6px 0 4px; }
.kpi-label { font-size: 0.82rem; color: #8892a4; letter-spacing: .03em; }

/* ── Feature / info cards ────────────────────── */
.feature-card {
    background: #181e2e;
    border: 1px solid #232d42;
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 10px;
    line-height: 1.55;
}
.feature-card b { color: #c9d1e0; }

/* ── AI output box ───────────────────────────── */
.output-box {
    background: #181e2e;
    border: 1px solid #2d3a55;
    border-left: 4px solid #7c83fd;
    border-radius: 10px;
    padding: 22px 24px;
    line-height: 1.75;
    white-space: pre-wrap;
    color: #c9d1e0;
    font-size: 0.94rem;
}

/* ── Section heading gradient ────────────────── */
.page-title {
    background: linear-gradient(90deg, #7c83fd 0%, #00cfff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 1.9rem;
    font-weight: 800;
    margin-bottom: 4px;
}

/* ── Streamlit chrome ────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Table ───────────────────────────────────── */
.stDataFrame { border-radius: 10px; overflow: hidden; }

/* ── Buttons ─────────────────────────────────── */
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #7c83fd, #00cfff);
    border: none;
    border-radius: 8px;
    font-weight: 600;
    color: #0d1117;
}
.stButton > button[kind="primary"]:hover { opacity: 0.9; }

/* ── Section label (title + trailing rule) ───── */
.section-label {
    display: flex;
    align-items: center;
    gap: 14px;
    margin: 30px 0 14px;
}
.section-label-text {
    font-size: 1rem;
    font-weight: 700;
    color: #c9d1e0;
    white-space: nowrap;
}
.section-label-rule {
    flex: 1;
    height: 1px;
    background: #2d3a55;
}

/* ── Dataset ready badge ─────────────────────── */
.dataset-badge {
    background: linear-gradient(135deg, #0f2318 0%, #122a1f 100%);
    border: 1px solid #2e5e42;
    border-left: 4px solid #48bb78;
    border-radius: 10px;
    padding: 14px 16px;
    line-height: 1.6;
    color: #c9d1e0;
    font-size: 0.88rem;
}

/* ── BI pipeline hint card ───────────────────── */
.pipeline-hint {
    background: #181e2e;
    border: 1px dashed #2d3a55;
    border-radius: 10px;
    padding: 20px 22px;
    color: #6b7789;
    font-size: 0.9rem;
    line-height: 1.7;
}

/* ── Dashboard subtitle ──────────────────────── */
.dash-subtitle {
    color: #5a6478;
    font-size: 0.93rem;
    margin: 2px 0 0;
    letter-spacing: 0.01em;
}

/* ── AI Insights panel ───────────────────────── */
.insight-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    background: #181e2e;
    border: 1px solid #2d3a55;
    border-radius: 10px;
    padding: 11px 14px;
    margin-bottom: 8px;
}
.insight-icon { font-size: 1.05rem; flex-shrink: 0; margin-top: 1px; }
.insight-text { color: #c9d1e0; font-size: 0.87rem; line-height: 1.55; }

/* ── Recent Activity feed ────────────────────── */
.activity-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 13px;
    border-radius: 8px;
    background: #181e2e;
    border: 1px solid #232d42;
    margin-bottom: 6px;
}
.activity-time   { color: #5a6478; font-size: 0.78rem; min-width: 64px; }
.activity-module { color: #c9d1e0; font-size: 0.84rem; flex: 1; padding: 0 8px; }
.activity-status { font-size: 0.85rem; }
.activity-empty  {
    color: #5a6478;
    font-size: 0.87rem;
    padding: 22px;
    text-align: center;
    border: 1px dashed #2d3a55;
    border-radius: 10px;
}

/* ── AI Chat bubbles ─────────────────────────── */
.chat-user {
    background: linear-gradient(135deg, #1e2d54 0%, #253267 100%);
    border: 1px solid #3a4f8c;
    border-radius: 16px 16px 4px 16px;
    padding: 12px 16px;
    margin: 8px 0 8px 60px;
    color: #c9d1e0;
    font-size: 0.9rem;
    line-height: 1.55;
}
.chat-ai {
    background: #181e2e;
    border: 1px solid #2d3a55;
    border-left: 3px solid #7c83fd;
    border-radius: 4px 16px 16px 16px;
    padding: 12px 16px;
    margin: 8px 60px 8px 0;
    color: #c9d1e0;
    font-size: 0.9rem;
    line-height: 1.65;
    white-space: pre-wrap;
}
.chat-ai-label {
    display: inline-block;
    background: rgba(124,131,253,0.15);
    color: #7c83fd;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: .06em;
    padding: 2px 8px;
    border-radius: 4px;
    margin-bottom: 8px;
}

/* ── History activity cards ──────────────────── */
.hist-card {
    background: #181e2e;
    border: 1px solid #232d42;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 8px;
    transition: border-color .15s ease;
}
.hist-card:hover { border-color: #3d4f8a; }
.hist-title { color: #c9d1e0; font-weight: 600; font-size: 0.93rem; }
.hist-task  { color: #7c83fd; font-size: 0.80rem; margin-top: 2px; }
.hist-meta  { color: #5a6478; font-size: 0.78rem; margin-top: 4px; }
.hist-badge {
    display: inline-block;
    background: #1c2233;
    border: 1px solid #2d3a55;
    border-radius: 6px;
    padding: 2px 9px;
    font-size: 0.74rem;
    color: #8892a4;
    margin-right: 5px;
}
.hist-ok  { color: #48bb78; font-size: 0.78rem; font-weight: 600; }
.hist-err { color: #fc8181; font-size: 0.78rem; font-weight: 600; }

/* ── Detail pane ─────────────────────────────── */
.detail-pane {
    background: linear-gradient(135deg, #111827 0%, #161d2f 100%);
    border: 1px solid #2d3a55;
    border-left: 4px solid #7c83fd;
    border-radius: 12px;
    padding: 22px 26px;
    margin-bottom: 20px;
}
.detail-header { color: #c9d1e0; font-size: 1.1rem; font-weight: 700; margin-bottom: 6px; }
.detail-meta   { color: #5a6478; font-size: 0.83rem; margin-bottom: 16px; }

/* ── Confirm-delete warning ──────────────────── */
.confirm-box {
    background: #2d1010;
    border: 1px solid #7b2020;
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 8px;
    color: #fc8181;
    font-size: 0.88rem;
}

/* ── Settings info card ──────────────────────── */
.settings-card {
    background: #181e2e;
    border: 1px solid #232d42;
    border-radius: 12px;
    padding: 20px 22px;
    margin-bottom: 12px;
}
.settings-card-title {
    color: #8892a4;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
    margin-bottom: 10px;
}
</style>
""",
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────────────────────
# Shared state
# ─────────────────────────────────────────────────────────────────────────────
db = Database()
db.init_db()


def _api_key() -> str:
    return os.getenv("OPENAI_API_KEY", "")


def _require_api_key() -> bool:
    if not _api_key():
        st.error(
            "OpenAI API key not configured. "
            "Add `OPENAI_API_KEY=your_key` to your `.env` file and restart the app."
        )
        return False
    return True


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center;padding:24px 0 12px">
            <div style="font-size:2.6rem">⚡</div>
            <div style="font-size:1.35rem;font-weight:800;color:#7c83fd;margin:4px 0 2px">
                FlowPilot AI
            </div>
            <div style="font-size:0.75rem;color:#5a6478;letter-spacing:.06em">
                WORKFLOW AUTOMATION PLATFORM
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

    NAV_LABELS = [
        "🏠  Dashboard",
        "📊  AI Analytics Studio",
        "🧠  Document Intelligence",
        "🕓  Workflow History",
        "⚙️  Settings",
    ]
    page = st.radio("Navigate", NAV_LABELS, label_visibility="collapsed")

    st.divider()
    api_status = "✅  Connected" if _api_key() else "❌  No API Key"
    st.caption(f"API Status: {api_status}")
    st.caption("FlowPilot AI · v2.0.0")


# ─────────────────────────────────────────────────────────────────────────────
# Page-level helpers
# ─────────────────────────────────────────────────────────────────────────────

def _section_label(title: str) -> str:
    return (
        '<div class="section-label">'
        f'<span class="section-label-text">{title}</span>'
        '<div class="section-label-rule"></div>'
        "</div>"
    )


def _compute_kpis(df: pd.DataFrame) -> dict:
    col = {c.lower(): c for c in df.columns}
    sal = col.get("sales")
    prf = col.get("profit")
    cat = col.get("category")
    mon = col.get("month")

    kpis: dict = {"rows": df.shape[0]}
    kpis["total_sales"]   = f"${df[sal].sum():,.0f}"   if sal else "N/A"
    kpis["total_profit"]  = f"${df[prf].sum():,.0f}"   if prf else "N/A"
    kpis["profit_margin"] = (
        f"{df[prf].sum() / df[sal].sum() * 100:.1f}%"
        if sal and prf and df[sal].sum() > 0 else "N/A"
    )
    kpis["top_category"] = (
        str(df.groupby(cat)[sal].sum().idxmax()) if cat and sal else "N/A"
    )
    kpis["best_month"] = (
        str(df.groupby(mon)[sal].sum().idxmax()) if mon and sal else "N/A"
    )
    return kpis


def _generate_insights(df_all: pd.DataFrame, stats: dict) -> list:
    if df_all.empty:
        return [
            {"icon": "💡", "text": "Run your first workflow to start generating AI insights."},
            {"icon": "📊", "text": "Upload a CSV file to unlock data analysis and chart generation."},
            {"icon": "🚀", "text": "Try AI Analytics Studio for instant data intelligence."},
        ]

    total     = len(df_all)
    completed = int((df_all["Status"] == "Completed").sum())
    rate      = completed / total * 100 if total else 0
    insights: list = []

    if rate == 100:
        insights.append({"icon": "✅", "text": f"Perfect run — all {total} workflow{'s' if total != 1 else ''} completed successfully."})
    elif rate >= 80:
        insights.append({"icon": "✅", "text": f"{rate:.0f}% success rate across {total} workflow runs."})
    else:
        failed = total - completed
        insights.append({"icon": "⚠️", "text": f"{failed} workflow(s) failed. Review Workflow History for details."})

    top_task  = df_all["Task"].mode().iloc[0]
    top_count = int((df_all["Task"] == top_task).sum())
    insights.append({"icon": "🏆", "text": f"'{top_task}' is your most-used module with {top_count} run{'s' if top_count != 1 else ''}."})

    pdf_c = int((df_all["InputType"] == "PDF").sum())
    csv_c = int((df_all["InputType"] == "CSV").sum())
    if pdf_c or csv_c:
        parts = []
        if pdf_c: parts.append(f"{pdf_c} PDF{'s' if pdf_c != 1 else ''}")
        if csv_c: parts.append(f"{csv_c} CSV dataset{'s' if csv_c != 1 else ''}")
        insights.append({"icon": "📁", "text": f"Processed {' and '.join(parts)} through the AI pipeline."})

    rep = stats.get("reports_generated", 0)
    if rep:
        insights.append({"icon": "📋", "text": f"Generated {rep} AI-powered business report{'s' if rep != 1 else ''} ready for export."})

    try:
        last_ts   = pd.to_datetime(df_all["Timestamp"].iloc[0])
        days_back = (datetime.now().date() - last_ts.date()).days
        if days_back == 0:
            insights.append({"icon": "📈", "text": "Platform is active today — workflows are running in real time."})
        elif days_back == 1:
            insights.append({"icon": "📈", "text": "Last activity was yesterday. Keep the momentum going!"})
    except Exception:
        pass

    return insights[:5]


def _render_kpi_cards():
    stats = db.get_stats()
    items = [
        ("⚡", stats["total_workflows"], "Total Workflows"),
        ("📁", stats["uploaded_files"], "Files Uploaded"),
        ("📊", stats["reports_generated"], "Reports Generated"),
        ("✅", stats["last_status"], "Last Status"),
    ]
    cols = st.columns(4)
    for col, (icon, value, label) in zip(cols, items):
        with col:
            st.markdown(
                f"""<div class="kpi-card">
                        <div class="kpi-icon">{icon}</div>
                        <div class="kpi-value">{value}</div>
                        <div class="kpi-label">{label}</div>
                    </div>""",
                unsafe_allow_html=True,
            )


# ─────────────────────────────────────────────────────────────────────────────
# Page: Dashboard
# ─────────────────────────────────────────────────────────────────────────────
def page_dashboard():
    hd_l, hd_r = st.columns([3, 1])
    with hd_l:
        st.markdown('<div class="page-title">⚡ FlowPilot AI</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="dash-subtitle">AI Workflow Automation &amp; Business Intelligence Platform</p>',
            unsafe_allow_html=True,
        )
    with hd_r:
        api_ok  = bool(_api_key())
        dot_c   = "#48bb78" if api_ok else "#fc8181"
        dot_bg  = "#0f2318" if api_ok else "#2d1010"
        dot_lbl = "API Connected" if api_ok else "No API Key"
        st.markdown(
            f'<div style="text-align:right;padding-top:18px">'
            f'<span style="background:{dot_bg};border:1px solid {dot_c};border-radius:20px;'
            f'padding:6px 14px;font-size:0.8rem;color:{dot_c};font-weight:600">'
            f'● {dot_lbl}</span></div>',
            unsafe_allow_html=True,
        )

    st.divider()

    stats       = db.get_stats()
    all_rows    = db.get_workflows(limit=500)
    recent_rows = db.get_recent_workflows(10)

    _COLS = ["ID", "Name", "InputType", "Task", "Timestamp", "Status", "Result"]
    df_all = pd.DataFrame(all_rows, columns=_COLS) if all_rows else pd.DataFrame(columns=_COLS)

    total   = stats["total_workflows"]
    files   = stats["uploaded_files"]
    reports = stats["reports_generated"]

    success_rate  = 0
    most_used     = "N/A"
    last_activity = "N/A"
    ai_count      = 0

    if not df_all.empty:
        completed    = int((df_all["Status"] == "Completed").sum())
        success_rate = round(completed / len(df_all) * 100)
        most_used    = df_all["Task"].mode().iloc[0]
        ai_count     = completed
        try:
            last_ts   = datetime.strptime(df_all["Timestamp"].iloc[0], "%Y-%m-%d %H:%M:%S")
            tot_s     = int((datetime.now() - last_ts).total_seconds())
            if tot_s < 60:               last_activity = "Just now"
            elif tot_s < 3600:           last_activity = f"{tot_s // 60}m ago"
            elif tot_s < 86400:          last_activity = f"{tot_s // 3600}h ago"
            else:                        last_activity = f"{tot_s // 86400}d ago"
        except Exception:
            pass

    # KPI Row 1
    c1, c2, c3, c4 = st.columns(4, gap="small")
    for col, icon, value, label, accent in [
        (c1, "⚡", str(total),          "Total Workflows",   "#7c83fd"),
        (c2, "📁", str(files),          "Files Processed",   "#00cfff"),
        (c3, "📋", str(reports),        "Reports Generated", "#f6ad55"),
        (c4, "✅", f"{success_rate}%",  "Success Rate",      "#48bb78"),
    ]:
        col.markdown(
            f'<div class="kpi-card" style="border-top:3px solid {accent}">'
            f'<div class="kpi-icon">{icon}</div>'
            f'<div class="kpi-value" style="color:{accent}">{value}</div>'
            f'<div class="kpi-label">{label}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # KPI Row 2
    _short = {
        "Document Summarization":        "Doc Summary",
        "Data Analysis":                 "Data Analysis",
        "Invoice Information Extraction":"Invoice Extract",
        "Business Report Generation":    "Report Gen",
        "Email Draft Generation":        "Email Draft",
        "Report Generation":             "Report Gen",
        "Data Q&A":                      "Data Q&A",
    }
    mu_short = _short.get(most_used, most_used[:11] + "…" if len(most_used) > 11 else most_used)

    c5, c6, c7 = st.columns(3, gap="small")
    for col, icon, value, label, accent in [
        (c5, "🤖", str(ai_count),  "AI Insights Generated", "#b794f4"),
        (c6, "🏆", mu_short,       "Most Used Module",      "#f687b3"),
        (c7, "🕐", last_activity,  "Last Activity",         "#68d391"),
    ]:
        col.markdown(
            f'<div class="kpi-card" style="border-top:3px solid {accent}">'
            f'<div class="kpi-icon">{icon}</div>'
            f'<div class="kpi-value" style="color:{accent};font-size:1.45rem">{value}</div>'
            f'<div class="kpi-label">{label}</div></div>',
            unsafe_allow_html=True,
        )

    st.divider()

    chart_col, right_col = st.columns([3, 2], gap="large")
    _CHART_BG   = "rgba(0,0,0,0)"
    _FONT_LIGHT = "#c9d1e0"
    _FONT_DIM   = "#8892a4"

    with chart_col:
        st.markdown(_section_label("Analytics Overview"), unsafe_allow_html=True)

        if df_all.empty:
            st.markdown(
                '<div class="activity-empty" style="margin-top:20px">'
                "No workflow data yet — run your first analysis to see live analytics here."
                "</div>",
                unsafe_allow_html=True,
            )
        else:
            mod_cnt = df_all["Task"].value_counts().reset_index()
            mod_cnt.columns = ["Module", "Count"]

            fig_mod = go.Figure(
                go.Bar(
                    x=mod_cnt["Count"],
                    y=mod_cnt["Module"],
                    orientation="h",
                    marker=dict(
                        color=mod_cnt["Count"],
                        colorscale=[[0, "#2d3a55"], [0.5, "#7c83fd"], [1.0, "#00cfff"]],
                    ),
                    text=mod_cnt["Count"],
                    textposition="outside",
                    textfont=dict(color=_FONT_LIGHT, size=12),
                )
            )
            fig_mod.update_layout(
                title=dict(text="Workflow Runs by Module", font=dict(color=_FONT_LIGHT, size=13)),
                paper_bgcolor=_CHART_BG, plot_bgcolor=_CHART_BG,
                font=dict(color=_FONT_DIM),
                margin=dict(l=10, r=50, t=40, b=10),
                height=250,
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, color=_FONT_LIGHT),
            )
            st.plotly_chart(fig_mod, use_container_width=True, config={"displayModeBar": False}, key="dash_fig_mod")

            cc1, cc2 = st.columns(2, gap="medium")

            with cc1:
                tc = df_all["InputType"].value_counts()
                fig_types = go.Figure(
                    go.Pie(
                        labels=tc.index.tolist(),
                        values=tc.values.tolist(),
                        hole=0.58,
                        marker=dict(colors=["#7c83fd", "#00cfff", "#f6ad55", "#48bb78", "#b794f4"]),
                        textinfo="label+percent",
                        textfont=dict(color=_FONT_LIGHT, size=11),
                        hovertemplate="%{label}: %{value}<extra></extra>",
                    )
                )
                fig_types.update_layout(
                    title=dict(text="Input Types", font=dict(color=_FONT_LIGHT, size=13)),
                    paper_bgcolor=_CHART_BG, plot_bgcolor=_CHART_BG,
                    margin=dict(l=0, r=0, t=36, b=0),
                    height=210,
                    showlegend=False,
                )
                st.plotly_chart(fig_types, use_container_width=True, config={"displayModeBar": False}, key="dash_fig_types")

            with cc2:
                sc = df_all["Status"].value_counts()
                _sc_colors = {"Completed": "#48bb78", "Failed": "#fc8181", "Pending": "#f6ad55"}
                fig_status = go.Figure(
                    go.Bar(
                        x=sc.index.tolist(),
                        y=sc.values.tolist(),
                        marker=dict(color=[_sc_colors.get(s, "#7c83fd") for s in sc.index]),
                        text=sc.values.tolist(),
                        textposition="outside",
                        textfont=dict(color=_FONT_LIGHT, size=13),
                    )
                )
                fig_status.update_layout(
                    title=dict(text="Run Status", font=dict(color=_FONT_LIGHT, size=13)),
                    paper_bgcolor=_CHART_BG, plot_bgcolor=_CHART_BG,
                    font=dict(color=_FONT_DIM),
                    margin=dict(l=10, r=10, t=36, b=10),
                    height=210,
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                )
                st.plotly_chart(fig_status, use_container_width=True, config={"displayModeBar": False}, key="dash_fig_status")

    with right_col:
        st.markdown(_section_label("AI Insights"), unsafe_allow_html=True)
        for ins in _generate_insights(df_all, stats):
            st.markdown(
                f'<div class="insight-item">'
                f'<span class="insight-icon">{ins["icon"]}</span>'
                f'<span class="insight-text">{ins["text"]}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown(_section_label("Recent Activity"), unsafe_allow_html=True)

        if not recent_rows:
            st.markdown(
                '<div class="activity-empty">No activity yet. Run a workflow to see it here.</div>',
                unsafe_allow_html=True,
            )
        else:
            df_rec = pd.DataFrame(recent_rows, columns=_COLS)
            for _, row in df_rec.head(8).iterrows():
                try:
                    ts    = datetime.strptime(row["Timestamp"], "%Y-%m-%d %H:%M:%S")
                    tot_s = int((datetime.now() - ts).total_seconds())
                    if tot_s < 60:      time_ago = "Just now"
                    elif tot_s < 3600:  time_ago = f"{tot_s // 60}m ago"
                    elif tot_s < 86400: time_ago = f"{tot_s // 3600}h ago"
                    else:               time_ago = f"{tot_s // 86400}d ago"
                except Exception:
                    time_ago = str(row["Timestamp"])[:10]

                dot  = "🟢" if row["Status"] == "Completed" else "🔴"
                task = (
                    row["Task"]
                    .replace(" Generation", "")
                    .replace(" Extraction", "")
                    .replace(" Intelligence", "")
                    .replace("Business Report ", "Report ")
                    .replace("Document ", "Doc ")
                )
                st.markdown(
                    f'<div class="activity-row">'
                    f'<span class="activity-time">{time_ago}</span>'
                    f'<span class="activity-module">{task}</span>'
                    f'<span class="activity-status">{dot}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )


# ─────────────────────────────────────────────────────────────────────────────
# Page: AI Analytics Studio  (unified CSV → explore → chart → AI → report)
# ─────────────────────────────────────────────────────────────────────────────
def page_analytics_studio():
    st.markdown('<div class="page-title">📊 AI Analytics Studio</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="dash-subtitle">Upload a dataset — explore, visualise, query with AI, '
        "and generate boardroom-ready reports in one place.</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    # ── CSV upload ────────────────────────────────────────────────────────────
    up_col, hint_col = st.columns([2, 1], gap="large")
    with up_col:
        csv_file = st.file_uploader(
            "Upload CSV Dataset",
            type=["csv"],
            help="Sample: sample_data/sample_sales.csv",
        )
    with hint_col:
        if csv_file is None:
            st.markdown(
                '<div class="pipeline-hint" style="margin-top:28px">'
                "📁 Drag &amp; drop a CSV or click Browse.<br>"
                '<span style="color:#5a6478;font-size:0.82rem">Try: '
                "<code>sample_data/sample_sales.csv</code></span></div>",
                unsafe_allow_html=True,
            )

    # ── Empty state ───────────────────────────────────────────────────────────
    if csv_file is None:
        st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)
        e1, e2, e3 = st.columns(3, gap="medium")
        for col, icon, title, desc in [
            (e1, "📊", "Dataset Explorer",
             "Preview rows, inspect columns, and analyse missing values."),
            (e2, "📈", "Visual Analytics",
             "Auto-generated Plotly charts — sales trends, profit, distributions."),
            (e3, "🤖", "AI Intelligence",
             "Ask questions in natural language and generate full BI reports."),
        ]:
            col.markdown(
                f'<div class="feature-card" style="text-align:center;padding:30px 16px">'
                f'<div style="font-size:2.2rem;margin-bottom:12px">{icon}</div>'
                f'<div style="color:#c9d1e0;font-weight:700;font-size:1rem;margin-bottom:8px">{title}</div>'
                f'<div style="color:#5a6478;font-size:0.85rem;line-height:1.55">{desc}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        return

    # ── Load data ─────────────────────────────────────────────────────────────
    try:
        csv_file.seek(0)
        df = pd.read_csv(csv_file)
    except Exception as exc:
        st.error(f"Could not read CSV: {exc}")
        return

    analyzer = DataAnalyzer(df)

    # ── Quick-stat strip ──────────────────────────────────────────────────────
    missing_total = int(df.isnull().sum().sum())
    numeric_cols  = len(df.select_dtypes(include="number").columns)

    s1, s2, s3, s4 = st.columns(4, gap="small")
    for col, icon, val, lbl, accent in [
        (s1, "📂", csv_file.name,              "Dataset",       "#7c83fd"),
        (s2, "📋", f"{df.shape[0]:,} × {df.shape[1]}", "Shape", "#00cfff"),
        (s3, "🔢", str(numeric_cols),           "Numeric Cols",  "#f6ad55"),
        (s4, "❗", str(missing_total),          "Missing Values",
         "#fc8181" if missing_total else "#48bb78"),
    ]:
        col.markdown(
            f'<div class="kpi-card" style="border-top:3px solid {accent};padding:14px 16px">'
            f'<div class="kpi-icon">{icon}</div>'
            f'<div class="kpi-value" style="color:{accent};font-size:1rem;word-break:break-all">{val}</div>'
            f'<div class="kpi-label">{lbl}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab_explore, tab_charts, tab_ai, tab_report = st.tabs(
        ["📊 Explorer", "📈 Visual Analytics", "🤖 AI Insights", "📋 Report & Export"]
    )

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1 — Explorer
    # ══════════════════════════════════════════════════════════════════════════
    with tab_explore:
        st.markdown(_section_label("Data Preview"), unsafe_allow_html=True)
        st.dataframe(df.head(20), use_container_width=True)

        ec1, ec2 = st.columns(2, gap="large")
        with ec1:
            st.markdown(_section_label("Column Metadata"), unsafe_allow_html=True)
            st.dataframe(analyzer.get_column_info(), use_container_width=True, hide_index=True)
        with ec2:
            st.markdown(_section_label("Missing Values Report"), unsafe_allow_html=True)
            st.dataframe(
                analyzer.get_missing_values_report(), use_container_width=True, hide_index=True
            )

        st.markdown(_section_label("Descriptive Statistics"), unsafe_allow_html=True)
        st.dataframe(df.describe(include="all").T, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2 — Visual Analytics
    # ══════════════════════════════════════════════════════════════════════════
    with tab_charts:
        analytics         = generate_analytics_charts(df)
        figs              = analytics["figures"]
        warns             = analytics["warnings"]
        missing           = analytics["missing"]
        has_biz_charts    = any(v is not None for v in figs.values())

        if has_biz_charts:
            st.markdown(_section_label("Business Analytics"), unsafe_allow_html=True)

            if warns:
                with st.expander(
                    f"⚠️ {len(warns)} chart(s) skipped — missing columns", expanded=False
                ):
                    for w in warns:
                        st.markdown(f"- {w}")
                    st.caption(
                        "Expected columns (case-insensitive): `Month`, `Category`, `Sales`, `Profit`"
                    )

            ch1, ch2 = st.columns(2, gap="medium")
            with ch1:
                if figs.get("sales_by_category"):
                    st.plotly_chart(
                        figs["sales_by_category"], use_container_width=True,
                        config={"displayModeBar": False}, key="da_sales_by_category"
                    )
                elif "sales_by_category" in missing:
                    st.info("Sales by Category needs: " +
                            ", ".join(f"`{c}`" for c in missing["sales_by_category"]))
            with ch2:
                if figs.get("profit_by_category"):
                    st.plotly_chart(
                        figs["profit_by_category"], use_container_width=True,
                        config={"displayModeBar": False}, key="da_profit_by_category"
                    )
                elif "profit_by_category" in missing:
                    st.info("Profit by Category needs: " +
                            ", ".join(f"`{c}`" for c in missing["profit_by_category"]))

            ch3, ch4 = st.columns(2, gap="medium")
            with ch3:
                if figs.get("sales_trend"):
                    st.plotly_chart(
                        figs["sales_trend"], use_container_width=True,
                        config={"displayModeBar": False}, key="da_sales_trend"
                    )
                elif "sales_trend" in missing:
                    st.info("Sales Trend needs: " +
                            ", ".join(f"`{c}`" for c in missing["sales_trend"]))
            with ch4:
                if figs.get("profit_trend"):
                    st.plotly_chart(
                        figs["profit_trend"], use_container_width=True,
                        config={"displayModeBar": False}, key="da_profit_trend"
                    )
                elif "profit_trend" in missing:
                    st.info("Profit Trend needs: " +
                            ", ".join(f"`{c}`" for c in missing["profit_trend"]))

            if figs.get("sales_vs_profit"):
                st.plotly_chart(
                    figs["sales_vs_profit"], use_container_width=True,
                    config={"displayModeBar": False}, key="da_sales_vs_profit"
                )
            elif "sales_vs_profit" in missing:
                st.info("Sales vs Profit needs: " +
                        ", ".join(f"`{c}`" for c in missing["sales_vs_profit"]))

        auto_charts = analyzer.generate_charts()
        if auto_charts:
            st.markdown(_section_label("Column Analytics"), unsafe_allow_html=True)
            for i, fig in enumerate(auto_charts):
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key=f"da_auto_chart_{i}")

        if not has_biz_charts and not auto_charts:
            st.info(
                "No numeric columns detected — upload a dataset with numeric data to see charts."
            )

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3 — AI Insights (chat + data context)
    # ══════════════════════════════════════════════════════════════════════════
    with tab_ai:
        if not _require_api_key():
            st.stop()

        ai = AIEngine(_api_key())

        chat_key = f"chat_{csv_file.name}_{df.shape[0]}"
        if chat_key not in st.session_state:
            st.session_state[chat_key] = []

        st.markdown(_section_label("AI Data Chat"), unsafe_allow_html=True)

        if not st.session_state[chat_key]:
            st.markdown(
                '<div class="activity-empty">Ask a question about your dataset below — '
                "the AI has full context of your data including schema, "
                "statistics, and sample rows.</div>",
                unsafe_allow_html=True,
            )
        else:
            for msg in st.session_state[chat_key]:
                if msg["role"] == "user":
                    st.markdown(
                        f'<div class="chat-user">{msg["content"]}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="chat-ai">'
                        f'<div><span class="chat-ai-label">AI</span></div>'
                        f'{msg["content"]}</div>',
                        unsafe_allow_html=True,
                    )

        q_col, btn_col = st.columns([5, 1], gap="small")
        with q_col:
            question = st.text_input(
                "question",
                label_visibility="collapsed",
                placeholder="e.g. Which category is most profitable? What's the MoM growth trend?",
                key=f"q_{csv_file.name}",
            )
        with btn_col:
            ask_clicked = st.button("Ask AI", type="primary", use_container_width=True)

        if ask_clicked and question.strip():
            with st.spinner("Analysing…"):
                answer = ai.answer_data_question(df, question.strip())
            st.session_state[chat_key].append({"role": "user",  "content": question.strip()})
            st.session_state[chat_key].append({"role": "ai",    "content": answer})
            db.save_workflow(
                name=f"AI Q&A — {csv_file.name}",
                input_type="CSV",
                task_type="Data Q&A",
                status="Completed",
                result=answer,
            )
            st.rerun()

        if st.session_state[chat_key]:
            if st.button("Clear Chat", type="secondary"):
                st.session_state[chat_key] = []
                st.rerun()

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 4 — Report & Export (single-click BI pipeline)
    # ══════════════════════════════════════════════════════════════════════════
    with tab_report:
        if not _require_api_key():
            st.stop()

        rp_col, br_col = st.columns([1, 1], gap="large")

        with rp_col:
            report_type = st.selectbox(
                "Report Type",
                [
                    "Business Performance Report",
                    "Market Analysis Report",
                    "Executive Briefing",
                    "Strategic Planning Report",
                    "Risk Assessment Report",
                    "Project Status Report",
                ],
            )
            kpis = _compute_kpis(df)
            st.markdown(
                f'<div class="dataset-badge">📂 {csv_file.name}'
                f' &nbsp;·&nbsp; {df.shape[0]} rows × {df.shape[1]} cols'
                f' &nbsp;·&nbsp; Sales: {kpis["total_sales"]}'
                f' &nbsp;·&nbsp; Profit: {kpis["total_profit"]}</div>',
                unsafe_allow_html=True,
            )

        with br_col:
            user_brief = st.text_area(
                "Report Brief (optional)",
                height=130,
                placeholder=(
                    "Describe the objective or audience. "
                    "Leave blank for auto-generation from your data."
                ),
            )

        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
        generate_clicked = st.button(
            "🚀 Generate Full Business Intelligence Report",
            type="primary",
            use_container_width=True,
        )

        if not generate_clicked:
            st.caption(
                "The AI will auto-analyse your dataset, build 5 charts, write a full "
                "BI report, and render a downloadable PDF — all in one click."
            )
            return

        # Pipeline
        result_output: str = ""
        report_analytics: dict = {}
        pdf_bytes: bytes   = b""
        pdf_ok: bool       = False
        pdf_error_msg: str = ""

        with st.status("Running AI pipeline…", expanded=True) as pipeline_status:
            st.write("📊 Step 1 of 4 — Analysing dataset…")
            brief_used = (
                user_brief.strip() if user_brief.strip()
                else AIEngine.build_auto_brief(df)
            )

            st.write("📈 Step 2 of 4 — Building interactive charts…")
            report_analytics = generate_analytics_charts(df)

            st.write("🤖 Step 3 of 4 — Generating AI business intelligence report…")
            result = ai.generate_business_report_from_data(
                df=df, brief=brief_used, report_type=report_type
            )
            if not result["success"]:
                pipeline_status.update(label="Pipeline failed", state="error")
                st.error(f"Report generation failed: {result.get('error', 'Unknown error')}")
                return
            result_output = result["output"]

            st.write("📕 Step 4 of 4 — Rendering PDF…")
            pdf_figs = {k: v for k, v in report_analytics["figures"].items() if v is not None}
            try:
                pdf_bytes = generate_pdf(
                    report_text=result_output,
                    report_type=report_type,
                    tone="Executive",
                    charts=pdf_figs,
                )
                pdf_ok = True
            except Exception as pdf_err:
                pdf_error_msg = str(pdf_err)

            pipeline_status.update(label="✅ Report ready!", state="complete", expanded=False)

        db.save_workflow(
            name=report_type,
            input_type="CSV",
            task_type="Report Generation",
            status="Completed",
            result=result_output,
        )

        # KPI strip
        st.divider()
        st.markdown(_section_label("Dataset KPIs"), unsafe_allow_html=True)
        k1, k2, k3, k4, k5 = st.columns(5, gap="small")
        k1.metric("Rows",          f"{kpis['rows']:,}")
        k2.metric("Total Sales",   kpis["total_sales"])
        k3.metric("Total Profit",  kpis["total_profit"])
        k4.metric("Profit Margin", kpis["profit_margin"])
        k5.metric("Top Category",  kpis["top_category"])

        # Charts
        r_figs    = report_analytics["figures"]
        r_warns   = report_analytics["warnings"]
        r_missing = report_analytics["missing"]

        st.markdown(_section_label("Visual Analytics"), unsafe_allow_html=True)
        if r_warns:
            with st.expander(f"⚠️ {len(r_warns)} chart(s) skipped", expanded=False):
                for w in r_warns:
                    st.markdown(f"- {w}")

        rc1, rc2 = st.columns(2, gap="medium")
        with rc1:
            if r_figs.get("sales_by_category"):
                st.plotly_chart(r_figs["sales_by_category"], use_container_width=True,
                                config={"displayModeBar": False}, key="as_sales_by_category")
        with rc2:
            if r_figs.get("profit_by_category"):
                st.plotly_chart(r_figs["profit_by_category"], use_container_width=True,
                                config={"displayModeBar": False}, key="as_profit_by_category")
        rc3, rc4 = st.columns(2, gap="medium")
        with rc3:
            if r_figs.get("sales_trend"):
                st.plotly_chart(r_figs["sales_trend"], use_container_width=True,
                                config={"displayModeBar": False}, key="as_sales_trend")
        with rc4:
            if r_figs.get("profit_trend"):
                st.plotly_chart(r_figs["profit_trend"], use_container_width=True,
                                config={"displayModeBar": False}, key="as_profit_trend")
        if r_figs.get("sales_vs_profit"):
            st.plotly_chart(r_figs["sales_vs_profit"], use_container_width=True,
                            config={"displayModeBar": False}, key="as_sales_vs_profit")

        # Full report
        st.markdown(_section_label("AI Business Intelligence Report"), unsafe_allow_html=True)
        gen           = ReportGenerator()
        formatted_txt = gen.wrap_report(result_output, report_type, "Executive")
        reading_time  = gen.estimate_reading_time(formatted_txt)
        st.caption(f"Estimated reading time: {reading_time}")
        st.markdown(
            f'<div class="output-box">{result_output}</div>',
            unsafe_allow_html=True,
        )

        # Export
        st.divider()
        st.markdown(_section_label("Export Report"), unsafe_allow_html=True)
        dl1, dl2 = st.columns(2, gap="medium")
        with dl1:
            if pdf_ok and pdf_bytes:
                st.download_button(
                    "📕 Download PDF Report",
                    data=pdf_bytes,
                    file_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary",
                )
            else:
                st.warning(
                    f"PDF export unavailable: {pdf_error_msg or 'unknown error'}. "
                    "Ensure `reportlab` and `kaleido` are installed."
                )
        with dl2:
            st.download_button(
                "📄 Download as .txt",
                data=formatted_txt,
                file_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True,
            )

        if pdf_ok:
            n = len(pdf_figs)
            st.caption(
                "✅ PDF includes: text report"
                + (f" · {n} embedded chart{'s' if n != 1 else ''}" if n else "")
                + " · cover page · page numbers"
            )


# ─────────────────────────────────────────────────────────────────────────────
# Page: Document Intelligence
# ─────────────────────────────────────────────────────────────────────────────
def _extract_docx(uploaded_file) -> str:
    try:
        doc = python_docx.Document(io.BytesIO(uploaded_file.read()))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs) if paragraphs else "No extractable text found in this DOCX."
    except Exception as exc:
        return f"DOCX extraction error: {exc}"


def _extract_txt(uploaded_file) -> str:
    try:
        raw = uploaded_file.read()
        for enc in ("utf-8", "utf-16", "latin-1"):
            try:
                return raw.decode(enc)
            except UnicodeDecodeError:
                continue
        return raw.decode("utf-8", errors="replace")
    except Exception as exc:
        return f"TXT extraction error: {exc}"


def page_document_intelligence():
    st.markdown('<div class="page-title">🧠 Document Intelligence</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="dash-subtitle">Upload a document or paste text — the AI detects its type, '
        "extracts key insights, action items, and generates structured recommendations.</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    # ── Input method ──────────────────────────────────────────────────────────
    method = st.radio(
        "Input method",
        ["📄 Upload PDF", "📝 Upload DOCX", "📃 Upload TXT", "✍️ Paste Text"],
        horizontal=True,
        label_visibility="collapsed",
    )

    content: str | None = None
    source_name: str    = "Document"

    if method == "📄 Upload PDF":
        up = st.file_uploader("Upload PDF", type=["pdf"])
        if up:
            with st.spinner("Extracting text from PDF…"):
                content = extract_pdf_text(up)
            source_name = up.name
            wc = word_count(content)
            st.markdown(
                f'<div class="dataset-badge">📄 {up.name} &nbsp;·&nbsp; '
                f'{wc:,} words extracted</div>',
                unsafe_allow_html=True,
            )
            with st.expander("Preview extracted text", expanded=False):
                st.text(content[:1500] + ("…" if len(content) > 1500 else ""))

    elif method == "📝 Upload DOCX":
        up = st.file_uploader("Upload DOCX", type=["docx"])
        if up:
            with st.spinner("Extracting text from DOCX…"):
                content = _extract_docx(up)
            source_name = up.name
            wc = word_count(content)
            st.markdown(
                f'<div class="dataset-badge">📝 {up.name} &nbsp;·&nbsp; '
                f'{wc:,} words extracted</div>',
                unsafe_allow_html=True,
            )
            with st.expander("Preview extracted text", expanded=False):
                st.text(content[:1500] + ("…" if len(content) > 1500 else ""))

    elif method == "📃 Upload TXT":
        up = st.file_uploader("Upload TXT", type=["txt"])
        if up:
            content = _extract_txt(up)
            source_name = up.name
            wc = word_count(content)
            st.markdown(
                f'<div class="dataset-badge">📃 {up.name} &nbsp;·&nbsp; '
                f'{wc:,} words</div>',
                unsafe_allow_html=True,
            )
            with st.expander("Preview text", expanded=False):
                st.text(content[:1500] + ("…" if len(content) > 1500 else ""))

    else:  # Paste Text
        content = st.text_area(
            "Paste document text",
            height=220,
            placeholder=(
                "Paste any report, contract, article, email thread, "
                "meeting notes, or business document…"
            ),
        )
        if content and content.strip():
            source_name = "Pasted Text"

    st.divider()

    # ── Analysis selector ─────────────────────────────────────────────────────
    st.markdown(_section_label("Select Analyses"), unsafe_allow_html=True)

    all_analyses = [
        "Document Type Detection",
        "Executive Summary",
        "Key Points Extraction",
        "Action Items",
        "Structured Business Summary",
    ]

    sel_col1, sel_col2 = st.columns(2, gap="large")
    selected: list[str] = []

    with sel_col1:
        for opt in all_analyses[:3]:
            if st.checkbox(opt, value=(opt in ("Executive Summary", "Key Points Extraction"))):
                selected.append(opt)

    with sel_col2:
        for opt in all_analyses[3:]:
            if st.checkbox(opt, value=(opt == "Action Items")):
                selected.append(opt)
        add_recs = st.checkbox("Recommendations", value=True)

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    analyse_clicked = st.button(
        "🔍 Analyse Document",
        type="primary",
        use_container_width=True,
        disabled=(not content or not content.strip()),
    )

    if not content or not content.strip():
        st.caption("⬆️ Upload or paste a document above to enable analysis.")
        return

    if not analyse_clicked:
        return

    if not selected and not add_recs:
        st.warning("Select at least one analysis type.")
        return

    if not _require_api_key():
        return

    ai = AIEngine(_api_key())

    # ── Run selected analyses ─────────────────────────────────────────────────
    st.divider()
    st.markdown(_section_label(f"Analysis Results — {source_name}"), unsafe_allow_html=True)

    with st.status("Running document analyses…", expanded=True) as doc_status:
        results: list[dict] = []

        for a_type in selected:
            st.write(f"Running: {a_type}…")
            res = ai.analyze_document(content, a_type)
            results.append({"label": a_type, **res})

        if add_recs:
            st.write("Generating recommendations…")
            rec_output = ai._chat(
                "You are a senior business consultant. Based on the document content provided, "
                "generate 5–7 specific, prioritised, and actionable recommendations. "
                "Format as a numbered list with a one-line rationale for each.",
                f"Document content:\n\n{content[:4000]}\n\n"
                "Provide strategic recommendations based on this document.",
            )
            results.append({
                "label": "Recommendations",
                "icon": "💡",
                "output": rec_output,
                "success": True,
            })

        doc_status.update(
            label=f"✅ {len(results)} analysis{'es' if len(results) != 1 else ''} complete",
            state="complete",
            expanded=False,
        )

    # ── Render results ────────────────────────────────────────────────────────
    for res in results:
        if not res.get("success"):
            st.error(f"{res['label']}: {res['output']}")
            continue

        st.markdown(
            f'<div class="section-label">'
            f'<span class="section-label-text">{res["icon"]} {res["label"]}</span>'
            f'<div class="section-label-rule"></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="output-box">{res["output"]}</div>',
            unsafe_allow_html=True,
        )

    # ── Save to history (full output, not metadata stub) ─────────────────────
    combined_result = "\n\n---\n\n".join(
        f"## {r['icon']} {r['label']}\n\n{r['output']}"
        for r in results if r.get("success")
    )
    db.save_workflow(
        name=source_name,
        input_type=(
            "PDF"  if method == "📄 Upload PDF"  else
            "DOCX" if method == "📝 Upload DOCX" else
            "TXT"  if method == "📃 Upload TXT"  else "Text"
        ),
        task_type=", ".join(r["label"] for r in results),
        status="Completed",
        result=combined_result,
    )

    # ── Plain-text download ───────────────────────────────────────────────────
    st.divider()
    export_text = f"Document Intelligence Report\nSource: {source_name}\n"
    export_text += f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    export_text += "=" * 60 + "\n\n"
    for res in results:
        export_text += f"{'─' * 40}\n{res['icon']} {res['label']}\n{'─' * 40}\n"
        export_text += res["output"] + "\n\n"

    st.download_button(
        "📄 Download Analysis as .txt",
        data=export_text,
        file_name=f"doc_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        mime="text/plain",
        use_container_width=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# History helpers
# ─────────────────────────────────────────────────────────────────────────────
def _build_txt_export(row: "pd.Series") -> str:
    lines = [
        "=" * 60,
        f"FlowPilot AI — Workflow Record",
        "=" * 60,
        f"Name        : {row['Name']}",
        f"Module      : {row['Task']}",
        f"Input Type  : {row['Input Type']}",
        f"Status      : {row['Status']}",
        f"Timestamp   : {row['Timestamp']}",
        "=" * 60,
        "",
        row["Result"] or "(no content saved)",
    ]
    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Page: Workflow History
# ─────────────────────────────────────────────────────────────────────────────
def page_workflow_history():
    # ── Session state ─────────────────────────────────────────────────────────
    if "hist_view_id"    not in st.session_state: st.session_state.hist_view_id    = None
    if "hist_confirm_id" not in st.session_state: st.session_state.hist_confirm_id = None
    if "hist_clear_all"  not in st.session_state: st.session_state.hist_clear_all  = False

    # ── Header ────────────────────────────────────────────────────────────────
    hd_l, hd_r = st.columns([3, 1])
    with hd_l:
        st.markdown('<div class="page-title">🕓 Activity Center</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="dash-subtitle">Full history of every AI workflow, report, '
            "and document analysis run on this platform.</p>",
            unsafe_allow_html=True,
        )
    with hd_r:
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        if st.button("🗑️ Clear All", type="secondary", use_container_width=True):
            st.session_state.hist_clear_all  = True
            st.session_state.hist_confirm_id = None

    st.divider()

    # ── Clear-all confirmation ────────────────────────────────────────────────
    if st.session_state.hist_clear_all:
        st.markdown(
            '<div class="confirm-box">⚠️ This will permanently delete <strong>all</strong> '
            "workflow history. This action cannot be undone.</div>",
            unsafe_allow_html=True,
        )
        ca1, ca2 = st.columns(2, gap="small")
        with ca1:
            if st.button("Yes, delete everything", type="primary", use_container_width=True):
                db.clear_history()
                st.session_state.hist_clear_all = False
                st.session_state.hist_view_id   = None
                st.rerun()
        with ca2:
            if st.button("Cancel", use_container_width=True):
                st.session_state.hist_clear_all = False
                st.rerun()
        return

    # ── Filters ───────────────────────────────────────────────────────────────
    fc1, fc2, fc3 = st.columns(3, gap="medium")
    with fc1:
        f_type   = st.selectbox("Input Type", ["All", "Text", "PDF", "CSV", "DOCX", "TXT"])
    with fc2:
        f_status = st.selectbox("Status", ["All", "Completed", "Failed"])
    with fc3:
        limit    = st.selectbox("Show", [10, 25, 50, 100], index=1)

    rows = db.get_workflows(f_type, f_status, limit)

    if not rows:
        st.markdown(
            '<div class="activity-empty" style="margin-top:32px">'
            "No workflow records match the current filters."
            "</div>",
            unsafe_allow_html=True,
        )
        return

    df = pd.DataFrame(
        rows, columns=["ID", "Name", "Input Type", "Task", "Timestamp", "Status", "Result"]
    )

    # ── KPI strip ─────────────────────────────────────────────────────────────
    total     = len(df)
    completed = int((df["Status"] == "Completed").sum())
    failed    = int((df["Status"] == "Failed").sum())

    k1, k2, k3 = st.columns(3, gap="small")
    for col, icon, val, lbl, accent in [
        (k1, "📋", str(total),     "Total Records",  "#7c83fd"),
        (k2, "✅", str(completed), "Completed",      "#48bb78"),
        (k3, "❌", str(failed),    "Failed",         "#fc8181" if failed else "#5a6478"),
    ]:
        col.markdown(
            f'<div class="kpi-card" style="border-top:3px solid {accent};padding:14px 18px">'
            f'<div class="kpi-icon">{icon}</div>'
            f'<div class="kpi-value" style="color:{accent}">{val}</div>'
            f'<div class="kpi-label">{lbl}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Detail pane (shown above list when a workflow is selected) ────────────
    if st.session_state.hist_view_id is not None:
        # Fetch fresh from DB (id, name, input_type, task_type, timestamp, status, result)
        db_row = db.get_workflow_by_id(st.session_state.hist_view_id)
        if db_row is not None:
            rid, wf_name, wf_input, wf_task, wf_ts, wf_status, wf_result = db_row
            result_txt  = wf_result or ""
            status_dot  = "🟢" if wf_status == "Completed" else "🔴"
            status_cls  = "hist-ok" if wf_status == "Completed" else "hist-err"

            # Stub detection: old records saved only a label string, not real output
            _stripped = result_txt.strip()
            is_stub = (
                _stripped.startswith("Analyses:") or
                _stripped.startswith("Analyses run:") or
                (len(_stripped) > 0 and len(_stripped) < 80 and "\n" not in _stripped)
            )

            st.markdown(_section_label("Workflow Detail"), unsafe_allow_html=True)

            # Metadata header
            st.markdown(
                f'<div class="detail-pane">'
                f'<div class="detail-header">{status_dot} {wf_name}</div>'
                f'<div class="detail-meta">'
                f'<span class="hist-badge">{wf_input}</span>'
                f'<span class="hist-badge">{wf_task}</span>'
                f'&nbsp;&nbsp;'
                f'<span class="{status_cls}">{wf_status}</span>'
                f'&nbsp;·&nbsp; {wf_ts}'
                f'</div></div>',
                unsafe_allow_html=True,
            )

            # Content area
            if not _stripped:
                st.info("No AI output content was saved for this workflow.")
            elif is_stub:
                st.warning(
                    "This record was saved before full-output storage was enabled. "
                    "Re-run this workflow to generate a complete, viewable record.",
                    icon="⚠️",
                )
                st.caption(f"Saved label: {_stripped}")
            else:
                with st.container(border=True):
                    st.markdown(result_txt)

            # Action row — Download TXT | Copy (raw) | Close
            st.divider()
            act1, act2, act3 = st.columns(3, gap="small")

            _export_txt = "\n".join([
                "=" * 60,
                "FlowPilot AI — Workflow Record",
                "=" * 60,
                f"Name        : {wf_name}",
                f"Module      : {wf_task}",
                f"Input Type  : {wf_input}",
                f"Status      : {wf_status}",
                f"Timestamp   : {wf_ts}",
                "=" * 60,
                "",
                result_txt or "(no content saved)",
            ])

            with act1:
                st.download_button(
                    "📄 Download as .txt",
                    data=_export_txt,
                    file_name=f"workflow_{rid}_{datetime.now().strftime('%Y%m%d')}.txt",
                    mime="text/plain",
                    use_container_width=True,
                    key=f"dl_txt_{rid}",
                )

            with act2:
                with st.expander("📋 Copy raw text"):
                    st.code(result_txt or "(empty)", language=None)

            with act3:
                if st.button(
                    "✕ Close", key="close_detail",
                    use_container_width=True, type="secondary"
                ):
                    st.session_state.hist_view_id = None
                    st.rerun()

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Confirm-delete pane ───────────────────────────────────────────────────
    if st.session_state.hist_confirm_id is not None:
        cid  = st.session_state.hist_confirm_id
        crows = df[df["ID"] == cid]
        cname = crows.iloc[0]["Name"] if not crows.empty else f"#{cid}"

        st.markdown(
            f'<div class="confirm-box">⚠️ Delete <strong>"{cname}"</strong>? '
            "This cannot be undone.</div>",
            unsafe_allow_html=True,
        )
        cd1, cd2 = st.columns(2, gap="small")
        with cd1:
            if st.button("Yes, delete", type="primary", use_container_width=True,
                         key=f"del_yes_{cid}"):
                db.delete_workflow(cid)
                if st.session_state.hist_view_id == cid:
                    st.session_state.hist_view_id = None
                st.session_state.hist_confirm_id = None
                st.rerun()
        with cd2:
            if st.button("Cancel", use_container_width=True, key=f"del_no_{cid}"):
                st.session_state.hist_confirm_id = None
                st.rerun()

        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    # ── Activity cards ────────────────────────────────────────────────────────
    st.markdown(_section_label("All Activity"), unsafe_allow_html=True)

    for _, row in df.iterrows():
        rid = int(row["ID"])

        # Relative time
        try:
            ts    = datetime.strptime(row["Timestamp"], "%Y-%m-%d %H:%M:%S")
            tot_s = int((datetime.now() - ts).total_seconds())
            if tot_s < 60:      time_str = "Just now"
            elif tot_s < 3600:  time_str = f"{tot_s // 60}m ago"
            elif tot_s < 86400: time_str = f"{tot_s // 3600}h ago"
            else:               time_str = f"{tot_s // 86400}d ago"
        except Exception:
            time_str = row["Timestamp"][:10]

        status_dot = "🟢" if row["Status"] == "Completed" else "🔴"
        status_cls = "hist-ok" if row["Status"] == "Completed" else "hist-err"

        # Card content + action buttons in one row
        card_col, btn_col = st.columns([5, 1], gap="small")

        with card_col:
            st.markdown(
                f'<div class="hist-card">'
                f'<div class="hist-title">{status_dot} {row["Name"]}</div>'
                f'<div class="hist-task">{row["Task"]}</div>'
                f'<div class="hist-meta">'
                f'<span class="hist-badge">{row["Input Type"]}</span>'
                f'<span class="{status_cls}">{row["Status"]}</span>'
                f'&nbsp;·&nbsp; {time_str} &nbsp;·&nbsp; {row["Timestamp"][:10]}'
                f'</div></div>',
                unsafe_allow_html=True,
            )

        with btn_col:
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            if st.button("👁 View", key=f"view_{rid}", use_container_width=True):
                st.session_state.hist_view_id    = rid
                st.session_state.hist_confirm_id = None
                st.rerun()
            if st.button("🗑 Delete", key=f"del_{rid}", use_container_width=True):
                st.session_state.hist_confirm_id = rid
                st.session_state.hist_clear_all  = False
                st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# Page: Settings
# ─────────────────────────────────────────────────────────────────────────────
def page_settings():
    st.markdown('<div class="page-title">⚙️ Settings</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="dash-subtitle">Platform configuration and system information.</p>',
        unsafe_allow_html=True,
    )
    st.divider()

    # ── API Configuration ─────────────────────────────────────────────────────
    st.markdown(_section_label("API Configuration"), unsafe_allow_html=True)

    key = _api_key()
    if key:
        masked = key[:8] + "•" * max(0, len(key) - 12) + key[-4:]
        api_ok  = True
        dot_c   = "#48bb78"
        dot_bg  = "#0f2318"
        dot_lbl = "Connected"
    else:
        masked  = None
        api_ok  = False
        dot_c   = "#fc8181"
        dot_bg  = "#2d1010"
        dot_lbl = "Not configured"

    st.markdown(
        f'<div class="settings-card">'
        f'<div class="settings-card-title">OpenAI API Key</div>'
        f'<div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">'
        f'<span style="background:{dot_bg};border:1px solid {dot_c};border-radius:20px;'
        f'padding:5px 14px;font-size:0.82rem;color:{dot_c};font-weight:600">● {dot_lbl}</span>'
        + (f'<code style="color:#8892a4;font-size:0.85rem">{masked}</code>' if masked else
           '<span style="color:#5a6478;font-size:0.85rem">Add key to <code>.env</code> file</span>')
        + '</div></div>',
        unsafe_allow_html=True,
    )

    if api_ok:
        if st.button("🔌 Test API Connection", use_container_width=False):
            with st.spinner("Testing…"):
                ok = AIEngine(key).test_connection()
            if ok:
                st.success("Connection successful — OpenAI API is reachable.")
            else:
                st.error("Connection failed. Verify your API key and network access.")
    else:
        st.markdown(
            '<div class="settings-card">'
            '<div class="settings-card-title">How to configure</div>'
            '<ol style="color:#8892a4;font-size:0.88rem;margin:0;padding-left:18px;line-height:1.8">'
            "<li>Copy <code>.env.example</code> → <code>.env</code> in the project root</li>"
            "<li>Set <code>OPENAI_API_KEY=sk-…your-key…</code></li>"
            "<li>Restart the Streamlit server</li>"
            "</ol></div>",
            unsafe_allow_html=True,
        )

    # ── Platform Information ──────────────────────────────────────────────────
    st.markdown(_section_label("Platform Information"), unsafe_allow_html=True)

    info_rows = [
        ("Version",       "2.0.0"),
        ("AI Engine",     "OpenAI GPT — Chat Completions API"),
        ("UI Framework",  "Streamlit ≥ 1.35"),
        ("Data Layer",    "Pandas · Plotly · SQLite"),
        ("PDF Export",    "ReportLab · Kaleido"),
        ("Doc Parsing",   "PyPDF2 · python-docx"),
        ("License",       "MIT"),
    ]

    rows_html = "".join(
        f'<tr><td style="color:#5a6478;font-size:0.83rem;padding:7px 14px 7px 0;'
        f'white-space:nowrap;border-bottom:1px solid #21283a">{k}</td>'
        f'<td style="color:#c9d1e0;font-size:0.83rem;padding:7px 0;'
        f'border-bottom:1px solid #21283a">{v}</td></tr>'
        for k, v in info_rows
    )
    st.markdown(
        f'<div class="settings-card">'
        f'<div class="settings-card-title">Stack &amp; Dependencies</div>'
        f'<table style="width:100%;border-collapse:collapse">{rows_html}</table>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── Usage notes ───────────────────────────────────────────────────────────
    st.markdown(_section_label("Usage Notes"), unsafe_allow_html=True)
    st.markdown(
        '<div class="settings-card">'
        '<div class="settings-card-title">Tips</div>'
        '<ul style="color:#8892a4;font-size:0.87rem;margin:0;padding-left:18px;line-height:1.9">'
        "<li>Upload CSV files with <code>Month</code>, <code>Category</code>, <code>Sales</code>, "
        "<code>Profit</code> columns for full BI chart support.</li>"
        "<li>Workflow history and delete actions are managed in the <strong>Activity Center</strong> "
        "page.</li>"
        "<li>Generated PDFs include a cover page, embedded charts, and page numbers.</li>"
        "<li>The AI Q&amp;A chat persists within a session — refresh the page to reset it.</li>"
        "</ul></div>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Router
# ─────────────────────────────────────────────────────────────────────────────
PAGES = {
    "🏠  Dashboard":           page_dashboard,
    "📊  AI Analytics Studio": page_analytics_studio,
    "🧠  Document Intelligence": page_document_intelligence,
    "🕓  Workflow History":    page_workflow_history,
    "⚙️  Settings":            page_settings,
}

PAGES[page]()
