import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List


class DataAnalyzer:
    """Generates statistics and Plotly charts from a pandas DataFrame."""

    DARK_LAYOUT = dict(
        plot_bgcolor="#1a1f2e",
        paper_bgcolor="#1a1f2e",
        font_color="#e2e8f0",
        title_font_size=15,
    )
    PALETTE = ["#7c83fd", "#00cfff", "#48bb78", "#f6ad55", "#fc8181", "#b794f4"]

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.numeric_cols = df.select_dtypes(include="number").columns.tolist()
        self.categorical_cols = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

    # ------------------------------------------------------------------ #
    #  Info helpers                                                        #
    # ------------------------------------------------------------------ #

    def get_column_info(self) -> pd.DataFrame:
        rows = []
        for col in self.df.columns:
            sample = self.df[col].dropna()
            rows.append(
                {
                    "Column": col,
                    "Type": str(self.df[col].dtype),
                    "Non-Null": int(self.df[col].count()),
                    "Null": int(self.df[col].isnull().sum()),
                    "Unique Values": int(self.df[col].nunique()),
                    "Sample": str(sample.iloc[0]) if not sample.empty else "—",
                }
            )
        return pd.DataFrame(rows)

    def get_missing_values_report(self) -> pd.DataFrame:
        missing = self.df.isnull().sum()
        pct = (missing / len(self.df) * 100).round(2)
        df_out = pd.DataFrame(
            {
                "Column": missing.index,
                "Missing Count": missing.values,
                "Missing %": pct.values,
                "Status": [
                    "⚠️ Has missing" if v > 0 else "✅ Complete"
                    for v in missing.values
                ],
            }
        )
        return df_out.sort_values("Missing Count", ascending=False).reset_index(drop=True)

    # ------------------------------------------------------------------ #
    #  Chart generation                                                    #
    # ------------------------------------------------------------------ #

    def generate_charts(self) -> List[go.Figure]:
        charts: List[go.Figure] = []

        if not self.numeric_cols:
            return charts

        # 1. Histograms for up to 4 numeric columns
        for col in self.numeric_cols[:4]:
            fig = px.histogram(
                self.df,
                x=col,
                title=f"Distribution — {col}",
                color_discrete_sequence=[self.PALETTE[0]],
                template="plotly_dark",
                nbins=30,
            )
            fig.update_layout(**self.DARK_LAYOUT)
            charts.append(fig)

        # 2. Correlation heatmap (3+ numeric cols)
        if len(self.numeric_cols) >= 3:
            corr = self.df[self.numeric_cols].corr()
            fig = px.imshow(
                corr,
                title="Correlation Heatmap",
                color_continuous_scale="RdBu_r",
                template="plotly_dark",
                text_auto=".2f",
                zmin=-1,
                zmax=1,
            )
            fig.update_layout(**self.DARK_LAYOUT)
            charts.append(fig)

        # 3. Bar chart: first categorical vs first numeric (if cardinality ≤ 25)
        if self.categorical_cols and self.numeric_cols:
            cat_col = self.categorical_cols[0]
            num_col = self.numeric_cols[0]
            if self.df[cat_col].nunique() <= 25:
                grouped = (
                    self.df.groupby(cat_col)[num_col]
                    .mean()
                    .sort_values(ascending=False)
                    .head(15)
                )
                fig = px.bar(
                    x=grouped.index,
                    y=grouped.values,
                    title=f"Average {num_col} by {cat_col}",
                    labels={"x": cat_col, "y": f"Avg {num_col}"},
                    color_discrete_sequence=[self.PALETTE[1]],
                    template="plotly_dark",
                )
                fig.update_layout(**self.DARK_LAYOUT)
                charts.append(fig)

        # 4. Box plots for numeric distributions
        if len(self.numeric_cols) >= 2:
            fig = go.Figure()
            for i, col in enumerate(self.numeric_cols[:6]):
                fig.add_trace(
                    go.Box(
                        y=self.df[col].dropna(),
                        name=col,
                        marker_color=self.PALETTE[i % len(self.PALETTE)],
                    )
                )
            fig.update_layout(
                title="Box Plot — Numeric Columns",
                template="plotly_dark",
                **self.DARK_LAYOUT,
            )
            charts.append(fig)

        # 5. Time series if a date-like column is detected
        date_keywords = ("date", "time", "year", "month", "day", "period", "quarter")
        date_cols = [
            c for c in self.df.columns if any(kw in c.lower() for kw in date_keywords)
        ]
        if date_cols and self.numeric_cols:
            try:
                date_col = date_cols[0]
                tmp = self.df[[date_col, self.numeric_cols[0]]].copy()
                tmp[date_col] = pd.to_datetime(tmp[date_col])
                tmp = tmp.sort_values(date_col)
                fig = px.line(
                    tmp,
                    x=date_col,
                    y=self.numeric_cols[0],
                    title=f"{self.numeric_cols[0]} Over Time",
                    color_discrete_sequence=[self.PALETTE[2]],
                    template="plotly_dark",
                )
                fig.update_layout(**self.DARK_LAYOUT)
                charts.append(fig)
            except Exception:
                pass  # date parsing failed — skip silently

        # 6. Scatter plot if 2+ numeric columns
        if len(self.numeric_cols) >= 2:
            color_arg = (
                {"color": self.categorical_cols[0]}
                if self.categorical_cols
                and self.df[self.categorical_cols[0]].nunique() <= 12
                else {}
            )
            fig = px.scatter(
                self.df,
                x=self.numeric_cols[0],
                y=self.numeric_cols[1],
                title=f"{self.numeric_cols[0]} vs {self.numeric_cols[1]}",
                template="plotly_dark",
                opacity=0.7,
                **color_arg,
            )
            fig.update_layout(**self.DARK_LAYOUT)
            charts.append(fig)

        return charts
