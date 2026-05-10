# FactCheck AI — Truth Layer

A Streamlit web app that automatically fact-checks PDF documents by extracting claims and verifying them against live web data using Claude AI.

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



