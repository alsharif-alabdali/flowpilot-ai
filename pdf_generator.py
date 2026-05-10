"""
pdf_generator.py — Professional PDF export for FlowPilot AI reports.

Layout:
  Page 1  — Full cover page drawn via canvas (navy hero + white details area)
  Page 2+ — Content pages with header stripe, footer, and parsed markdown
  Final   — Visual Analytics section with embedded Plotly charts (requires kaleido)
"""

import io
import re
from datetime import datetime
from typing import Optional

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image as RLImage,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# ─── Page geometry ────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4          # 595.28 × 841.89 pts
MARGIN_X = 2.2 * cm
MARGIN_TOP = 2.2 * cm
MARGIN_BOT = 2.2 * cm
CONTENT_W = PAGE_W - 2 * MARGIN_X
CONTENT_H = PAGE_H - MARGIN_TOP - MARGIN_BOT - 1.5 * cm   # subtract header+footer

# ─── Colour palette ───────────────────────────────────────────────────────────
C_NAV    = HexColor("#0f1a35")   # deep navy  — cover, header bar
C_ACCENT = HexColor("#4f6ef2")   # indigo     — section headers, rule
C_TEAL   = HexColor("#00b4c8")   # teal       — accents, sub-labels
C_DARK   = HexColor("#1e2336")   # near-black — body text
C_TEXT   = HexColor("#2d3557")   # body text
C_LIGHT  = HexColor("#f4f6fb")   # light grey — alternating rows
C_MID    = HexColor("#dde3f0")   # mid grey   — borders, rules
C_WHITE  = white
C_GREEN  = HexColor("#2e7d52")

TIMESTAMP = datetime.now().strftime("%B %d, %Y")


# ─── Paragraph styles ─────────────────────────────────────────────────────────
def _styles() -> dict:
    return {
        "h2": ParagraphStyle(
            "h2", fontName="Helvetica-Bold", fontSize=11,
            textColor=C_WHITE, leading=15,
        ),
        "h3": ParagraphStyle(
            "h3", fontName="Helvetica-Bold", fontSize=11,
            textColor=C_DARK, leading=15, spaceBefore=10, spaceAfter=4,
        ),
        "h4": ParagraphStyle(
            "h4", fontName="Helvetica-Bold", fontSize=10,
            textColor=C_ACCENT, leading=14, spaceBefore=8, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body", fontName="Helvetica", fontSize=10,
            textColor=C_TEXT, leading=15, spaceAfter=5, alignment=TA_JUSTIFY,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName="Helvetica", fontSize=10,
            textColor=C_TEXT, leading=14, leftIndent=14, spaceAfter=3,
        ),
        "caption": ParagraphStyle(
            "caption", fontName="Helvetica-Oblique", fontSize=8.5,
            textColor=HexColor("#5a6478"), leading=11,
            alignment=TA_CENTER, spaceAfter=12,
        ),
        "section_title": ParagraphStyle(
            "section_title", fontName="Helvetica-Bold", fontSize=13,
            textColor=C_ACCENT, leading=17, spaceBefore=14, spaceAfter=4,
        ),
    }


# ─── Main class ───────────────────────────────────────────────────────────────
class ReportPDFGenerator:
    """Builds a professional multi-page PDF with cover, content, and charts."""

    def __init__(self):
        self.st = _styles()

    # ── Public API ────────────────────────────────────────────────────────────

    def generate(
        self,
        report_text: str,
        report_type: str,
        tone: str,
        charts: Optional[dict] = None,
    ) -> bytes:
        buf = io.BytesIO()

        # Cover frame fills the whole page — canvas callback draws everything
        cover_frame = Frame(
            0, 0, PAGE_W, PAGE_H,
            leftPadding=0, rightPadding=0,
            topPadding=0, bottomPadding=0,
            id="cover",
        )
        # Content frame sits inside header+footer chrome
        content_frame = Frame(
            MARGIN_X, MARGIN_BOT + 0.6 * cm,
            CONTENT_W, CONTENT_H,
            id="content",
        )

        doc = BaseDocTemplate(
            buf,
            pagesize=A4,
            pageTemplates=[
                PageTemplate(
                    id="Cover",
                    frames=[cover_frame],
                    onPage=self._on_cover(report_type, tone),
                ),
                PageTemplate(
                    id="Content",
                    frames=[content_frame],
                    onPage=self._on_content(report_type),
                ),
            ],
            title=report_type,
            author="FlowPilot AI",
            creator="FlowPilot AI v1.0.0",
            subject="Business Report",
        )

        doc.build(self._story(report_text, report_type, charts or {}))
        return buf.getvalue()

    # ── Canvas callbacks ──────────────────────────────────────────────────────

    def _on_cover(self, report_type: str, tone: str):
        """Draws the entire cover page using low-level canvas calls."""

        def _draw(cv, doc):
            cv.saveState()

            split_y = PAGE_H * 0.38          # white / navy boundary
            navy_h  = PAGE_H - split_y

            # ── Navy hero area ──────────────────────────────────────────
            cv.setFillColor(C_NAV)
            cv.rect(0, split_y, PAGE_W, navy_h, fill=1, stroke=0)

            # Indigo bottom stripe on navy
            cv.setFillColor(C_ACCENT)
            cv.rect(0, split_y, PAGE_W, 3, fill=1, stroke=0)

            # Teal left accent bar (full height)
            cv.setFillColor(C_TEAL)
            cv.rect(0, 0, 5, PAGE_H, fill=1, stroke=0)

            # ── Top brand bar ───────────────────────────────────────────
            cv.setFillColor(C_WHITE)
            cv.setFont("Helvetica-Bold", 10)
            cv.drawString(MARGIN_X, PAGE_H - 1.35 * cm, "FLOWPILOT AI")
            cv.setFillColor(C_ACCENT)
            cv.drawString(MARGIN_X + 6.3 * cm, PAGE_H - 1.35 * cm, "·")
            cv.setFillColor(HexColor("#7a8fba"))
            cv.setFont("Helvetica", 9)
            cv.drawString(MARGIN_X + 6.8 * cm, PAGE_H - 1.35 * cm,
                          "INTELLIGENCE PLATFORM")
            # Date — right aligned
            cv.setFont("Helvetica", 8)
            cv.setFillColor(HexColor("#5a6e9a"))
            cv.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 1.35 * cm, TIMESTAMP)

            # ── Hero title block ────────────────────────────────────────
            # "GENERATED REPORT" category label
            hero_top = split_y + navy_h * 0.82
            cv.setFillColor(C_TEAL)
            cv.setFont("Helvetica", 8.5)
            cv.drawString(MARGIN_X, hero_top, "GENERATED REPORT")

            # Thin separator
            cv.setStrokeColor(HexColor("#1e3060"))
            cv.setLineWidth(0.5)
            cv.line(MARGIN_X, hero_top - 0.3 * cm,
                    PAGE_W - MARGIN_X, hero_top - 0.3 * cm)

            # Report type (large, may wrap to two lines)
            cv.setFillColor(C_WHITE)
            words = report_type.split()
            if len(report_type) > 26:
                mid = max(1, len(words) // 2)
                line1 = " ".join(words[:mid])
                line2 = " ".join(words[mid:])
                cv.setFont("Helvetica-Bold", 22)
                cv.drawString(MARGIN_X, hero_top - 1.35 * cm, line1)
                cv.drawString(MARGIN_X, hero_top - 2.05 * cm, line2)
                tone_y = hero_top - 2.8 * cm
            else:
                cv.setFont("Helvetica-Bold", 26)
                cv.drawString(MARGIN_X, hero_top - 1.5 * cm, report_type)
                tone_y = hero_top - 2.3 * cm

            cv.setFillColor(HexColor("#a8b8d8"))
            cv.setFont("Helvetica", 11)
            cv.drawString(MARGIN_X, tone_y, f"Tone: {tone}")

            # ── White area — metadata ───────────────────────────────────
            meta_top = split_y - 1.6 * cm
            cv.setFillColor(C_DARK)
            cv.setFont("Helvetica-Bold", 10)
            cv.drawString(MARGIN_X, meta_top, "Report Details")

            details = [
                ("Date",           TIMESTAMP),
                ("Platform",       "FlowPilot AI v1.0.0"),
                ("Powered by",     "OpenAI GPT"),
                ("Classification", "Confidential — Internal Use Only"),
            ]
            for idx, (label, value) in enumerate(details):
                row_y = meta_top - (idx + 1) * 0.58 * cm
                cv.setFont("Helvetica-Bold", 9)
                cv.setFillColor(C_TEXT)
                cv.drawString(MARGIN_X, row_y, f"{label}:")
                cv.setFont("Helvetica", 9)
                cv.setFillColor(HexColor("#5a6478"))
                cv.drawString(MARGIN_X + 3.5 * cm, row_y, value)

            # ── Footer disclaimer ───────────────────────────────────────
            cv.setFont("Helvetica", 7.5)
            cv.setFillColor(HexColor("#b0b8cc"))
            cv.drawString(
                MARGIN_X, 0.9 * cm,
                "Generated by FlowPilot AI · Powered by OpenAI API · "
                "For internal use only · Do not distribute.",
            )

            cv.restoreState()

        return _draw

    def _on_content(self, report_type: str):
        """Draws the header stripe + footer on every content page."""

        def _draw(cv, doc):
            cv.saveState()

            # ── Header bar ──────────────────────────────────────────────
            bar_y = PAGE_H - 1.05 * cm
            cv.setFillColor(C_NAV)
            cv.rect(0, bar_y, PAGE_W, 0.9 * cm, fill=1, stroke=0)
            cv.setFillColor(C_ACCENT)
            cv.rect(0, bar_y, 4, 0.9 * cm, fill=1, stroke=0)

            cv.setFillColor(C_WHITE)
            cv.setFont("Helvetica-Bold", 8)
            cv.drawString(MARGIN_X, bar_y + 0.25 * cm, "FLOWPILOT AI")

            cv.setFillColor(HexColor("#7a8fba"))
            cv.setFont("Helvetica", 7.5)
            cv.drawRightString(PAGE_W - MARGIN_X, bar_y + 0.25 * cm, report_type)

            # ── Footer ──────────────────────────────────────────────────
            foot_y = 0.9 * cm
            cv.setStrokeColor(C_MID)
            cv.setLineWidth(0.4)
            cv.line(MARGIN_X, foot_y, PAGE_W - MARGIN_X, foot_y)

            cv.setFillColor(HexColor("#9aa5bf"))
            cv.setFont("Helvetica", 7.5)
            cv.drawString(
                MARGIN_X, foot_y - 0.38 * cm,
                f"Generated {TIMESTAMP} · FlowPilot AI · Confidential",
            )
            cv.drawRightString(
                PAGE_W - MARGIN_X, foot_y - 0.38 * cm,
                f"Page {doc.page}",
            )

            cv.restoreState()

        return _draw

    # ── Story builder ─────────────────────────────────────────────────────────

    def _story(self, report_text: str, report_type: str, charts: dict) -> list:
        story = []

        # Cover page (all content drawn by canvas; just a spacer to fill frame)
        story.append(Spacer(1, 1))
        story.append(NextPageTemplate("Content"))
        story.append(PageBreak())

        # ── Parsed markdown content ────────────────────────────────────
        story.extend(self._parse_markdown(report_text))

        # ── Visual Analytics ───────────────────────────────────────────
        chart_figs = {
            k: v for k, v in charts.items()
            if k != "_cols" and v is not None
        }

        if chart_figs:
            story.append(PageBreak())
            story.extend(self._section_header("Visual Analytics"))
            story.append(Spacer(1, 0.3 * cm))

            labels = {
                "sales_trend":          "Sales / Revenue Trend by Month",
                "revenue_vs_profit":    "Monthly Revenue vs Profit",
                "profit_by_category":   "Profit Comparison by Category",
                "revenue_distribution": "Revenue Distribution by Category",
            }

            for key, fig in chart_figs.items():
                png = _fig_to_bytes(fig)
                if png is None:
                    continue
                img_w = CONTENT_W
                img_h = img_w * 0.46
                block = [
                    RLImage(io.BytesIO(png), width=img_w, height=img_h),
                    Paragraph(
                        f"Figure: {labels.get(key, key.replace('_', ' ').title())}",
                        self.st["caption"],
                    ),
                    Spacer(1, 0.35 * cm),
                ]
                story.append(KeepTogether(block))

        return story

    # ── Markdown parser ───────────────────────────────────────────────────────

    def _parse_markdown(self, text: str) -> list:
        elements = []
        lines = text.split("\n")
        i = 0

        while i < len(lines):
            raw = lines[i]
            line = raw.rstrip()

            # ── Blank line
            if not line.strip():
                elements.append(Spacer(1, 0.12 * cm))
                i += 1
                continue

            # ── H2 → navy banner
            if line.startswith("## "):
                elements.append(Spacer(1, 0.2 * cm))
                elements.extend(self._section_header(line[3:].strip()))
                i += 1
                continue

            # ── H3 → dark bold + teal underline
            if line.startswith("### "):
                elements.append(Paragraph(_md(line[4:].strip()), self.st["h3"]))
                elements.append(
                    HRFlowable(width=CONTENT_W * 0.22, thickness=1.5,
                               color=C_TEAL, spaceAfter=3)
                )
                i += 1
                continue

            # ── H4
            if line.startswith("#### "):
                elements.append(Paragraph(f"<b>{_md(line[5:].strip())}</b>",
                                           self.st["h4"]))
                i += 1
                continue

            # ── Horizontal rule
            if re.match(r'^[-─]{3,}$', line.strip()):
                elements.append(
                    HRFlowable(width=CONTENT_W, thickness=0.4, color=C_MID,
                               spaceBefore=4, spaceAfter=4)
                )
                i += 1
                continue

            # ── Unordered bullet
            if re.match(r'^[\-\*]\s+', line):
                body = re.sub(r'^[\-\*]\s+', '', line)
                elements.append(
                    Paragraph(
                        f"<bullet>•</bullet>{_md(body)}",
                        self.st["bullet"],
                    )
                )
                i += 1
                continue

            # ── Numbered list
            m = re.match(r'^(\d+)\.\s+(.+)', line)
            if m:
                elements.append(
                    Paragraph(
                        f"<bullet>{m.group(1)}.</bullet>{_md(m.group(2))}",
                        self.st["bullet"],
                    )
                )
                i += 1
                continue

            # ── Markdown table (|...|)
            if line.lstrip().startswith("|"):
                rows, i = self._collect_table(lines, i)
                if rows:
                    elements.append(self._render_table(rows))
                    elements.append(Spacer(1, 0.2 * cm))
                continue

            # ── Body paragraph
            elements.append(Paragraph(_md(line), self.st["body"]))
            i += 1

        return elements

    def _section_header(self, title: str) -> list:
        """Navy banner with white uppercase title."""
        tbl = Table(
            [[Paragraph(title.upper(), self.st["h2"])]],
            colWidths=[CONTENT_W],
            rowHeights=[0.78 * cm],
        )
        tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), C_ACCENT),
            ("LEFTPADDING",   (0, 0), (-1, -1), 10),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
            ("TOPPADDING",    (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        return [tbl, Spacer(1, 0.18 * cm)]

    def _collect_table(self, lines: list, start: int):
        """Gather consecutive | rows and return (parsed_rows, new_index)."""
        rows = []
        i = start
        while i < len(lines) and lines[i].strip().startswith("|"):
            row_raw = lines[i].strip()
            # Skip separator rows like |---|---|
            if not re.match(r'^\|[\s:\-\|]+\|$', row_raw):
                cells = [c.strip() for c in row_raw.strip("|").split("|")]
                rows.append(cells)
            i += 1
        return rows, i

    def _render_table(self, rows: list) -> Table:
        if not rows:
            return Spacer(1, 1)
        col_count = max(len(r) for r in rows)
        col_w = CONTENT_W / col_count
        data = []
        for idx, row in enumerate(rows):
            padded = row + [""] * (col_count - len(row))
            style = self.st["h2"] if idx == 0 else self.st["body"]
            data.append([Paragraph(_md(c), style) for c in padded])

        tbl = Table(data, colWidths=[col_w] * col_count, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND",     (0, 0), (-1, 0),  C_ACCENT),
            ("FONTNAME",       (0, 0), (-1, 0),  "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_WHITE, C_LIGHT]),
            ("GRID",           (0, 0), (-1, -1), 0.3, C_MID),
            ("LEFTPADDING",    (0, 0), (-1, -1), 6),
            ("RIGHTPADDING",   (0, 0), (-1, -1), 6),
            ("TOPPADDING",     (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING",  (0, 0), (-1, -1), 4),
            ("VALIGN",         (0, 0), (-1, -1), "MIDDLE"),
        ]))
        return tbl


# ─── Inline markdown → ReportLab XML ─────────────────────────────────────────

def _md(text: str) -> str:
    """Escape XML special chars then convert **bold**, *italic*, `code`."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.+?)\*',     r'<i>\1</i>', text)
    text = re.sub(r'_(.+?)_',       r'<i>\1</i>', text)
    text = re.sub(r'`(.+?)`',
                  r'<font name="Courier" fontSize="9">\1</font>', text)
    text = re.sub(r'^#+\s*', '', text)   # stray heading markers
    return text


# ─── Plotly → PNG ────────────────────────────────────────────────────────────

def _fig_to_bytes(fig) -> Optional[bytes]:
    """Export Plotly figure to PNG via kaleido. Returns None if unavailable."""
    try:
        return fig.to_image(format="png", width=1200, height=560, scale=2)
    except Exception:
        return None


# ─── Public convenience function ─────────────────────────────────────────────

def generate_pdf(
    report_text: str,
    report_type: str,
    tone: str,
    charts: Optional[dict] = None,
) -> bytes:
    """Called from app.py — returns raw PDF bytes ready for st.download_button."""
    return ReportPDFGenerator().generate(
        report_text=report_text,
        report_type=report_type,
        tone=tone,
        charts=charts or {},
    )
