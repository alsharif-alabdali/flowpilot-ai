# ⚡ FlowPilot AI

> **AI Workflow Automation & Business Intelligence Platform**  
> Analyse documents, explore datasets, generate boardroom-ready reports, and chat with your data — all in one dark-themed Streamlit app powered by OpenAI GPT.

---

## Overview

FlowPilot AI is a full-stack, single-file Streamlit application that turns raw documents and CSV datasets into structured AI insights with zero configuration. Upload a file, click a button, and receive executive summaries, interactive Plotly charts, and a downloadable PDF report — all generated automatically through a four-step AI pipeline.

---

## Features

| Module | What it does |
|--------|-------------|
| **Dashboard** | Live KPI cards, workflow charts (bar, pie, status), AI insight feed, and recent activity timeline |
| **AI Analytics Studio** | CSV upload → data explorer → 5 Plotly charts → AI data chat → one-click BI report + PDF export |
| **Document Intelligence** | PDF / DOCX / TXT / pasted text → document type detection, executive summary, key points, action items, recommendations |
| **Workflow History** | Full activity log with filters, per-record detail view, TXT export, and delete controls |
| **Settings** | API key status, connection test, platform info, and usage tips |

**Highlights:**
- Dark-mode UI with gradient KPI cards and animated transitions
- GPT-powered data Q&A chat with full dataset context
- Automated PDF export (cover page + embedded charts + page numbers) via ReportLab & Kaleido
- SQLite persistence — all workflow runs stored and queryable without any setup
- Supports PDF, DOCX, TXT, and CSV inputs

---

## Screenshots

> Add screenshots to `assets/screenshots/` and update the paths below.

| Dashboard | Analytics Studio |
|-----------|-----------------|
| ![Dashboard](assets/screenshots/dashboard.png) | ![Analytics](assets/screenshots/analytics.png) |

| Document Intelligence | Workflow History |
|----------------------|-----------------|
| ![Documents](assets/screenshots/documents.png) | ![History](assets/screenshots/history.png) |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| UI Framework | [Streamlit](https://streamlit.io) ≥ 1.35 |
| AI Engine | [OpenAI](https://openai.com) GPT — Chat Completions API |
| Data Layer | [Pandas](https://pandas.pydata.org) · [NumPy](https://numpy.org) |
| Charts | [Plotly](https://plotly.com/python/) |
| PDF Export | [ReportLab](https://www.reportlab.com) · [Kaleido](https://github.com/plotly/Kaleido) |
| Document Parsing | [PyPDF2](https://pypdf2.readthedocs.io) · [python-docx](https://python-docx.readthedocs.io) |
| Database | SQLite (via Python `sqlite3`) |
| Config | [python-dotenv](https://github.com/theskumar/python-dotenv) |

---

## Installation

### Prerequisites

- Python 3.10 or higher
- An [OpenAI API key](https://platform.openai.com/api-keys)

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/your-username/flowpilot-ai.git
cd flowpilot-ai

# 2. Create and activate a virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure your API key
cp .env.example .env
# Open .env and set: OPENAI_API_KEY=sk-...your-key...
```

---

## Running Locally

```bash
streamlit run app.py
```

The app opens automatically at **http://localhost:8501**.

---

## Example Use Cases

1. **Sales Performance Review** — Upload `sample_data/sample_sales.csv`, navigate to AI Analytics Studio, click *Generate Full Business Intelligence Report*, and download the PDF.

2. **Contract Analysis** — Go to Document Intelligence, upload a PDF contract, select *Key Points Extraction* + *Action Items* + *Recommendations*, and click *Analyse Document*.

3. **Data Q&A** — Upload any CSV, open the *AI Insights* tab, and ask plain-English questions like *"Which category had the highest profit margin in Q3?"*

4. **Executive Briefing** — Paste meeting notes into Document Intelligence, select *Executive Summary* + *Structured Business Summary*, and export the analysis as a `.txt` file.

---

## Folder Structure

```
flowpilot-ai/
├── app.py                  # Main Streamlit application & all page logic
├── ai_engine.py            # OpenAI API wrapper (chat, reports, Q&A, document analysis)
├── data_analyzer.py        # DataFrame statistics and auto-generated Plotly charts
├── database.py             # SQLite persistence layer (CRUD for workflow history)
├── report_charts.py        # 5 specific BI charts + legacy smart-detection charts
├── report_generator.py     # Report formatting and reading-time estimation
├── pdf_generator.py        # ReportLab PDF builder (cover page, content, chart embed)
├── workflow_engine.py      # Orchestrator that wraps AIEngine into a clean result dict
├── utils.py                # PDF text extraction, word count, file size helpers
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .gitignore
├── sample_data/
│   ├── sample_sales.csv    # 60-row sales dataset (Month × Category × Sales × Profit)
│   └── sample_report.txt   # Sample business report for Document Intelligence testing
└── assets/
    └── screenshots/        # Place app screenshots here for the README
```

---

## Future Improvements

- [ ] Multi-file batch processing
- [ ] User authentication and per-user workflow isolation
- [ ] Export reports as Word (.docx) in addition to PDF and TXT
- [ ] GPT-4o vision support for image-embedded documents
- [ ] Scheduled report generation via cron / cloud functions
- [ ] REST API layer so the AI pipeline can be called programmatically
- [ ] Dark / light mode toggle
- [ ] Deploy-to-Streamlit-Cloud one-click button

---

## License

This project is licensed under the **MIT License**.  
See [LICENSE](LICENSE) for details.

---

## Author

**Abedulrahman Alabdali**  
[GitHub](https://github.com/your-username) · [LinkedIn](https://linkedin.com/in/your-profile)

---

*Built with Streamlit · Powered by OpenAI · v2.0.0*
