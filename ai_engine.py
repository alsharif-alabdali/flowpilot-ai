import pandas as pd
from openai import OpenAI


class AIEngine:
    """Centralised wrapper around the OpenAI Chat Completions API."""

    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    # ------------------------------------------------------------------ #
    #  Core helper                                                         #
    # ------------------------------------------------------------------ #

    def _chat(
        self,
        system_prompt: str,
        user_message: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return response.choices[0].message.content.strip()

    # ------------------------------------------------------------------ #
    #  Workflow tasks                                                      #
    # ------------------------------------------------------------------ #

    def summarize_document(self, content: str) -> str:
        return self._chat(
            "You are a professional business analyst. Provide clear, concise summaries "
            "structured with an overview, main points, and a brief conclusion.",
            f"Summarize the following document professionally:\n\n{content[:4000]}",
        )

    def analyze_data(self, content: str) -> str:
        return self._chat(
            "You are a senior data analyst. Identify trends, anomalies, and actionable insights.",
            f"Analyze the following data and provide structured findings:\n\n{content[:4000]}",
        )

    def extract_invoice(self, content: str) -> str:
        return self._chat(
            "You are an invoice-processing specialist. Extract and present all invoice "
            "fields in a clean structured format (vendor, date, line items, totals, etc.).",
            f"Extract all invoice information from this document:\n\n{content[:4000]}",
        )

    def generate_email_draft(self, content: str, output_format: str) -> str:
        return self._chat(
            "You are a professional business communication expert. Write polished, "
            "concise business emails with a clear subject, greeting, body, and sign-off.",
            f"Draft a professional business email based on the following context.\n"
            f"Output format requested: {output_format}\n\nContext:\n{content[:3000]}",
        )

    def run_workflow(self, task_type: str, content: str, output_format: str) -> str:
        dispatch = {
            "Document Summarization": lambda: self.summarize_document(content),
            "Data Analysis": lambda: self.analyze_data(content),
            "Invoice Information Extraction": lambda: self.extract_invoice(content),
            "Business Report Generation": lambda: self.generate_report(
                content,
                "Business Report",
                ["Executive Summary", "Key Findings", "Recommendations", "Next Steps"],
                "Formal",
            )["output"],
            "Email Draft Generation": lambda: self.generate_email_draft(
                content, output_format
            ),
        }
        fn = dispatch.get(task_type)
        if fn:
            return fn()
        # Fallback for unlisted tasks
        return self._chat(
            "You are a helpful AI business assistant.",
            f"Task: {task_type}\n\nContent:\n{content[:4000]}",
        )

    # ------------------------------------------------------------------ #
    #  Document Intelligence                                               #
    # ------------------------------------------------------------------ #

    def analyze_document(self, content: str, analysis_type: str) -> dict:
        icons = {
            "Document Type Detection": "🔍",
            "Executive Summary": "📋",
            "Key Points Extraction": "🔑",
            "Action Items": "✅",
            "Structured Business Summary": "🏢",
        }
        systems = {
            "Document Type Detection": (
                "You are a document classification expert."
            ),
            "Executive Summary": (
                "You are a senior analyst writing concise executive briefings."
            ),
            "Key Points Extraction": (
                "You are an expert at distilling documents into essential insights."
            ),
            "Action Items": (
                "You are a project manager who extracts action items with owners and "
                "deadlines from documents."
            ),
            "Structured Business Summary": (
                "You are a management consultant creating structured business summaries."
            ),
        }
        prompts = {
            "Document Type Detection": (
                f"Identify the document type and explain its key characteristics:\n\n{content[:3000]}"
            ),
            "Executive Summary": (
                f"Write a 3-4 paragraph executive summary of this document:\n\n{content[:4000]}"
            ),
            "Key Points Extraction": (
                f"List the top 8–10 key points as a numbered list:\n\n{content[:4000]}"
            ),
            "Action Items": (
                f"Extract all action items, responsibilities, and deadlines:\n\n{content[:4000]}"
            ),
            "Structured Business Summary": (
                f"Create a structured summary with sections — Overview, Main Points, "
                f"Business Impact, Conclusions:\n\n{content[:4000]}"
            ),
        }

        try:
            output = self._chat(
                systems.get(analysis_type, "You are a helpful AI assistant."),
                prompts.get(analysis_type, f"Analyze this document:\n\n{content[:4000]}"),
            )
            return {"icon": icons.get(analysis_type, "📄"), "output": output, "success": True}
        except Exception as exc:
            return {"icon": "❌", "output": f"Analysis failed: {exc}", "success": False}

    # ------------------------------------------------------------------ #
    #  CSV Q&A                                                             #
    # ------------------------------------------------------------------ #

    def answer_data_question(self, df: pd.DataFrame, question: str) -> str:
        data_context = (
            f"Dataset shape: {df.shape[0]} rows × {df.shape[1]} columns\n"
            f"Columns: {', '.join(df.columns.tolist())}\n\n"
            f"Sample (first 5 rows):\n{df.head(5).to_string()}\n\n"
            f"Descriptive statistics:\n{df.describe().to_string()}"
        )
        try:
            return self._chat(
                "You are a senior data analyst. Answer questions about datasets with "
                "specific, data-driven insights. Be concise and accurate.",
                f"Dataset context:\n{data_context}\n\nQuestion: {question}",
            )
        except Exception as exc:
            return f"Error answering question: {exc}"

    # ------------------------------------------------------------------ #
    #  Report generation                                                   #
    # ------------------------------------------------------------------ #

    def generate_report(
        self,
        context: str,
        report_type: str,
        sections: list,
        tone: str,
    ) -> dict:
        sections_block = "\n".join(f"- {s}" for s in sections)
        try:
            output = self._chat(
                f"You are a senior business consultant writing professional reports. "
                f"Use a {tone.lower()} tone. Format output in clean Markdown with "
                f"clearly labelled sections and sub-bullets.",
                f"Generate a comprehensive {report_type} covering these sections:\n"
                f"{sections_block}\n\n"
                f"Context and data:\n{context[:4000]}\n\n"
                f"Be specific, analytical, and actionable.",
                max_tokens=3000,
            )
            return {"output": output, "success": True}
        except Exception as exc:
            return {"output": "", "error": str(exc), "success": False}

    # ------------------------------------------------------------------ #
    #  Data-driven report generation (single-click BI pipeline)           #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _build_data_summary(df: pd.DataFrame) -> str:
        """
        Build a rich structured text summary of a DataFrame.
        Includes per-category and per-month breakdowns for known column names.
        """
        col = {c.lower(): c for c in df.columns}
        sal = col.get("sales")
        prf = col.get("profit")
        cat = col.get("category")
        mon = col.get("month")

        lines: list[str] = [
            "=== DATASET OVERVIEW ===",
            f"Rows: {df.shape[0]:,}  |  Columns: {df.shape[1]}",
            f"Columns: {', '.join(df.columns.tolist())}",
            "",
        ]

        # Numeric descriptive stats
        num = df.select_dtypes(include="number")
        if not num.empty:
            lines += ["=== NUMERIC STATISTICS ===", num.describe().to_string(), ""]

        # Sales by category
        if cat and sal:
            lines.append("=== SALES BY CATEGORY ===")
            cat_sales = df.groupby(cat)[sal].sum().sort_values(ascending=False)
            total_s = cat_sales.sum()
            for c_name, val in cat_sales.items():
                share = val / total_s * 100 if total_s else 0
                lines.append(f"  {c_name}: ${val:,.0f}  ({share:.1f}% of total)")
            lines.append("")

        # Profit by category
        if cat and prf:
            lines.append("=== PROFIT BY CATEGORY ===")
            cat_prf = df.groupby(cat)[prf].sum().sort_values(ascending=False)
            for c_name, val in cat_prf.items():
                margin = ""
                if sal:
                    cat_sales_val = df[df[cat] == c_name][sal].sum()
                    if cat_sales_val > 0:
                        margin = f"  margin {val / cat_sales_val * 100:.1f}%"
                lines.append(f"  {c_name}: ${val:,.0f}{margin}")
            lines.append("")

        # Monthly sales + profit (calendar-ordered)
        if mon and sal:
            from report_charts import MONTH_ORDER
            seen: set = set()
            unique_order = [m for m in MONTH_ORDER if not (m in seen or seen.add(m))]  # type: ignore

            monthly_s = df.groupby(mon)[sal].sum()
            monthly_p = df.groupby(mon)[prf].sum() if prf else None

            ordered_months = [m for m in unique_order if m in monthly_s.index]
            if not ordered_months:
                ordered_months = monthly_s.index.tolist()

            lines.append("=== MONTHLY PERFORMANCE ===")
            prev_s = None
            for m_name in ordered_months:
                s_val = monthly_s.get(m_name, 0)
                growth = ""
                if prev_s and prev_s > 0:
                    g = (s_val - prev_s) / prev_s * 100
                    growth = f"  ({'+' if g >= 0 else ''}{g:.1f}% MoM)"
                p_str = ""
                if monthly_p is not None:
                    p_val = monthly_p.get(m_name, 0)
                    p_str = f"  Profit: ${p_val:,.0f}"
                lines.append(f"  {m_name}: Sales ${s_val:,.0f}{p_str}{growth}")
                prev_s = s_val
            lines.append("")

        # Totals
        if sal:
            lines.append(f"TOTAL SALES:  ${df[sal].sum():,.0f}")
        if prf:
            lines.append(f"TOTAL PROFIT: ${df[prf].sum():,.0f}")
            if sal and df[sal].sum() > 0:
                lines.append(f"OVERALL MARGIN: {df[prf].sum() / df[sal].sum() * 100:.1f}%")

        return "\n".join(lines)

    @staticmethod
    def build_auto_brief(df: pd.DataFrame) -> str:
        """
        Programmatically generate a report brief from dataset statistics.
        Avoids an extra API call while still giving the report AI rich context.
        """
        col = {c.lower(): c for c in df.columns}
        sal = col.get("sales")
        prf = col.get("profit")
        cat = col.get("category")
        mon = col.get("month")

        parts: list[str] = []

        # Scope
        scope = f"Business performance dataset with {df.shape[0]:,} records"
        if mon:
            months = df[mon].dropna().unique().tolist()
            scope += f" spanning {len(months)} months"
        parts.append(scope + ".")

        # Segments
        if cat:
            cats = sorted(df[cat].dropna().unique().tolist(), key=str)
            parts.append(
                f"Covers {len(cats)} business segments: {', '.join(str(c) for c in cats)}."
            )

        # Key metrics
        metrics: list[str] = []
        if sal:
            metrics.append(f"total revenue of ${df[sal].sum():,.0f}")
        if prf:
            total_p = df[prf].sum()
            metrics.append(f"net profit of ${total_p:,.0f}")
            if sal and df[sal].sum() > 0:
                metrics.append(f"profit margin of {total_p / df[sal].sum() * 100:.1f}%")
        if metrics:
            parts.append("Key financial metrics: " + ", ".join(metrics) + ".")

        # Top performer
        if cat and sal:
            top = df.groupby(cat)[sal].sum().idxmax()
            parts.append(f"Top revenue segment: {top}.")

        parts.append(
            "Objective: comprehensive business intelligence analysis covering sales performance, "
            "profitability drivers, growth trends, risk factors, and strategic recommendations."
        )
        return " ".join(parts)

    def generate_business_report_from_data(
        self,
        df: pd.DataFrame,
        brief: str,
        report_type: str,
    ) -> dict:
        """
        Generate a fully data-driven business intelligence report.
        Sections are auto-determined; requires no manual section selection.
        """
        data_summary = self._build_data_summary(df)

        system = (
            "You are a senior business intelligence consultant and financial analyst. "
            "Write precise, data-driven reports using ONLY the numbers provided. "
            "Rules: (1) quote specific figures in every section, "
            "(2) compare top vs bottom performers explicitly, "
            "(3) calculate growth rates from monthly data, "
            "(4) flag risks and opportunities backed by data, "
            "(5) write in professional executive language, "
            "(6) format in clean Markdown with ## section headers and bullet points."
        )

        prompt = f"""Generate a professional {report_type} with ALL of these sections:

## Executive Summary
## Key Performance Metrics
## Sales Performance Analysis
## Profitability Analysis
## Trends & Growth Patterns
## Risks & Challenges
## Strategic Recommendations
## Next Steps & Action Items

REPORT CONTEXT:
{brief}

DATASET — use these exact numbers throughout:
{data_summary[:4500]}

REQUIREMENTS:
- Reference real numbers from the dataset in every single section
- Name specific top and bottom performers with figures
- State month-over-month growth rates where monthly data exists
- Make recommendations specific, prioritised (P1/P2/P3), and actionable
- Executive Summary must include: total revenue, profit, margin, and top finding"""

        try:
            output = self._chat(system, prompt, max_tokens=3500, temperature=0.5)
            return {"output": output, "success": True}
        except Exception as exc:
            return {"output": "", "error": str(exc), "success": False}

    # ------------------------------------------------------------------ #
    #  Connection test                                                     #
    # ------------------------------------------------------------------ #

    def test_connection(self) -> bool:
        try:
            self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=3,
            )
            return True
        except Exception:
            return False
