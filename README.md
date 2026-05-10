# FactCheck AI — Truth Layer

A Streamlit web app that automatically fact-checks PDF documents by extracting claims and verifying them against live web data using Claude AI.

## Live Demo
> Deploy to Streamlit Cloud (see deployment steps below)

## Features
- **Extract** — Identifies stats, dates, financial figures, and technical claims from any PDF
- **Verify** — Uses Claude's web search to cross-reference claims against live data
- **Report** — Flags each claim as:
  - **Verified** — matches current data
  - **Inaccurate** — outdated or wrong numbers
  - **False** — fabricated or no evidence
  - **Unverifiable** — insufficient evidence found

## Tech Stack
- **Frontend**: Streamlit
- **AI**: Anthropic Claude (claude-opus-4-5) with web_search tool
- **PDF parsing**: Claude's native document understanding

## Setup & Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/factcheck-ai.git
cd factcheck-ai

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

Then open http://localhost:8501, enter your Anthropic API key in the sidebar, and upload a PDF.

## Deploy to Streamlit Cloud (Free)

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select your repo → set main file to `app.py`
4. Click **Deploy** — your app will be live in ~2 minutes

> **Note**: Users enter their own Anthropic API key in the sidebar — no secrets needed in deployment settings.

## File Structure

```
factcheck-ai/
├── app.py              # Main Streamlit app
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Testing with a "Trap Document"

The app is designed to catch intentional lies. Test it by uploading a PDF containing:
- Made-up statistics (e.g. "India has a population of 500 million")
- Outdated figures (e.g. "iPhone was launched in 2010")
- Fabricated financial data

The app will flag these as **Inaccurate** or **False** and provide the correct facts.

## How It Works

1. **Extract Phase**: Claude reads the PDF and identifies all verifiable factual claims using structured JSON output
2. **Verify Phase**: For each claim, Claude uses its `web_search` tool to find current authoritative data
3. **Report Phase**: Each claim is categorized with a verdict, confidence level, explanation, and source links



