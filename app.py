import subprocess
subprocess.run(["pip", "install", "anthropic"], capture_output=True)
import streamlit as st
import anthropic
import json
import re
import time
import io
import base64

# Page config
st.set_page_config(
    page_title="FactCheck AI — Truth Layer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)


st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

  .hero {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #0f172a 100%);
    border-radius: 16px;
    padding: 2.5rem 2rem;
    text-align: center;
    margin-bottom: 1.5rem;
  }
  .hero h1 { color: #f8fafc; font-size: 2.2rem; font-weight: 700; margin: 0; }
  .hero p  { color: #94a3b8; font-size: 1rem; margin: 0.5rem 0 0; }

  .upload-box {
    border: 2px dashed #334155;
    border-radius: 12px;
    padding: 1.5rem;
    background: #0f172a;
    text-align: center;
  }

  .claim-card {
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.75rem;
    border-left: 4px solid;
  }
  .verified   { background: #052e16; border-color: #22c55e; }
  .inaccurate { background: #431407; border-color: #f97316; }
  .false      { background: #450a0a; border-color: #ef4444; }
  .unknown    { background: #1e293b; border-color: #64748b; }

  .badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 99px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.4rem;
  }
  .badge-verified   { background: #166534; color: #bbf7d0; }
  .badge-inaccurate { background: #9a3412; color: #fed7aa; }
  .badge-false      { background: #991b1b; color: #fecaca; }
  .badge-unknown    { background: #334155; color: #cbd5e1; }

  .claim-text  { color: #e2e8f0; font-size: 0.95rem; font-weight: 500; }
  .verdict-text{ color: #94a3b8; font-size: 0.875rem; margin-top: 0.3rem; }
  .source-link { color: #38bdf8; font-size: 0.8rem; }

  .stat-box {
    background: #1e293b;
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
  }
  .stat-num  { font-size: 2rem; font-weight: 700; }
  .stat-label{ color: #64748b; font-size: 0.8rem; }

  .stButton>button {
    background: linear-gradient(90deg, #2563eb, #1d4ed8);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.6rem 2rem;
    font-weight: 600;
    font-size: 1rem;
    width: 100%;
    transition: opacity 0.2s;
  }
  .stButton>button:hover { opacity: 0.85; }
</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="hero">
  <h1>FactCheck AI — Truth Layer</h1>
  <p>Upload a PDF · Extract claims · Verify against live web · Flag inaccuracies</p>
</div>
""", unsafe_allow_html=True)


with st.sidebar:
    st.markdown("Settings")
    api_key = st.text_input("Anthropic API Key", type="password",
                            help="Get your key at console.anthropic.com")
    st.markdown("---")
    st.markdown("**How it works**")
    st.markdown("1. Upload a PDF\n2. AI extracts all factual claims\n3. Web search verifies each one\n4. Results flagged as ✅ Verified / ⚠️ Inaccurate / ❌ False")

# ── Main upload area ─────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    uploaded_file = st.file_uploader("", type=["pdf"], label_visibility="collapsed")
    if not uploaded_file:
        st.markdown('<div class="upload-box">📄 <b>Drop a PDF here</b> or click Browse<br><small style="color:#64748b">Stats, dates, financial figures will be extracted and verified</small></div>', unsafe_allow_html=True)

if uploaded_file and not api_key:
    st.warning("⚠️ Please enter your Anthropic API key in the sidebar to proceed.")

# ── Run fact-check ───────────────────────────────────────────────────────────
if uploaded_file and api_key:
    if st.button("🚀 Run Fact-Check", use_container_width=True):
        client = anthropic.Anthropic(api_key=api_key)

        # Read PDF bytes & encode
        pdf_bytes = uploaded_file.read()
        pdf_b64   = base64.standard_b64encode(pdf_bytes).decode("utf-8")

        # ── Step 1: Extract claims ────────────────────────────────────────────
        with st.status("📖 Extracting claims from PDF…", expanded=True) as status:
            extraction_prompt = """You are a fact-extraction agent. Analyze this PDF and extract ONLY verifiable factual claims — statistics, percentages, dates, financial figures, technical specs, named entities with attributed facts.

Return ONLY valid JSON (no markdown fences, no extra text):
{
  "claims": [
    {
      "id": 1,
      "claim": "exact claim text from document",
      "type": "statistic|date|financial|technical|general",
      "context": "brief surrounding context"
    }
  ]
}

Extract 5-15 most important verifiable claims. Skip opinions and subjective statements."""

            try:
                resp = client.messages.create(
                    model="claude-opus-4-5",
                    max_tokens=2000,
                    messages=[{
                        "role": "user",
                        "content": [
                            {"type": "document",
                             "source": {"type": "base64", "media_type": "application/pdf", "data": pdf_b64}},
                            {"type": "text", "text": extraction_prompt}
                        ]
                    }]
                )
                raw = resp.content[0].text.strip()
                raw = re.sub(r"```json|```", "", raw).strip()
                extracted = json.loads(raw)
                claims = extracted.get("claims", [])
                status.update(label=f"✅ Extracted {len(claims)} claims", state="complete")
            except Exception as e:
                st.error(f"Extraction failed: {e}")
                st.stop()

        # ── Step 2: Verify each claim via web search ──────────────────────────
        results = []
        progress = st.progress(0, text="Verifying claims against live web…")

        for i, claim in enumerate(claims):
            with st.status(f"🔎 Verifying: {claim['claim'][:70]}…", expanded=False):
                verify_prompt = f"""You are a fact-checking agent with access to web search. Your job is to verify the following claim by searching the web.

CLAIM: "{claim['claim']}"
TYPE: {claim['type']}
CONTEXT: {claim['context']}

Instructions:
1. Search the web for current, authoritative data related to this claim
2. Compare what you find against the claim
3. Return ONLY valid JSON (no markdown, no extra text):
{{
  "verdict": "Verified|Inaccurate|False|Unverifiable",
  "confidence": "High|Medium|Low",
  "explanation": "1-2 sentence explanation of your finding",
  "correct_fact": "The accurate version of this fact (if claim is wrong), or null if verified",
  "sources": ["url or source name 1", "url or source name 2"]
}}

Verdicts:
- Verified: claim matches current data
- Inaccurate: claim is outdated or has wrong numbers  
- False: claim is factually wrong or fabricated
- Unverifiable: cannot find sufficient evidence"""

                try:
                    vresp = client.messages.create(
                        model="claude-opus-4-5",
                        max_tokens=800,
                        tools=[{"type": "web_search_20250305", "name": "web_search"}],
                        messages=[{"role": "user", "content": verify_prompt}]
                    )
                    # Collect all text blocks
                    full_text = " ".join(
                        b.text for b in vresp.content if hasattr(b, "text")
                    )
                    raw_v = re.sub(r"```json|```", "", full_text).strip()
                    # Extract JSON object
                    json_match = re.search(r'\{.*\}', raw_v, re.DOTALL)
                    if json_match:
                        verdict_data = json.loads(json_match.group())
                    else:
                        verdict_data = {"verdict": "Unverifiable", "confidence": "Low",
                                        "explanation": "Could not parse response.", "correct_fact": None, "sources": []}
                except Exception as ex:
                    verdict_data = {"verdict": "Unverifiable", "confidence": "Low",
                                    "explanation": str(ex), "correct_fact": None, "sources": []}

                results.append({**claim, **verdict_data})

            progress.progress((i + 1) / len(claims),
                              text=f"Verified {i+1}/{len(claims)} claims…")
            time.sleep(0.3)

        progress.empty()

        # ── Step 3: Display results ───────────────────────────────────────────
        st.markdown("---")
        st.markdown("## 📋 Fact-Check Report")

        # Summary stats
        counts = {"Verified": 0, "Inaccurate": 0, "False": 0, "Unverifiable": 0}
        for r in results:
            v = r.get("verdict", "Unverifiable")
            counts[v] = counts.get(v, 0) + 1

        c1, c2, c3, c4 = st.columns(4)
        for col, (label, color, emoji) in zip(
            [c1, c2, c3, c4],
            [("Verified","#22c55e","✅"), ("Inaccurate","#f97316","⚠️"),
             ("False","#ef4444","❌"), ("Unverifiable","#64748b","❓")]
        ):
            with col:
                st.markdown(f"""<div class="stat-box">
  <div class="stat-num" style="color:{color}">{emoji} {counts[label]}</div>
  <div class="stat-label">{label}</div>
</div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Individual claim cards
        verdict_css = {"Verified":"verified","Inaccurate":"inaccurate",
                       "False":"false","Unverifiable":"unknown"}
        badge_css   = {"Verified":"badge-verified","Inaccurate":"badge-inaccurate",
                       "False":"badge-false","Unverifiable":"badge-unknown"}
        emoji_map   = {"Verified":"✅","Inaccurate":"⚠️","False":"❌","Unverifiable":"❓"}

        for r in results:
            v   = r.get("verdict", "Unverifiable")
            css = verdict_css.get(v, "unknown")
            bc  = badge_css.get(v, "badge-unknown")
            em  = emoji_map.get(v, "❓")
            correct = r.get("correct_fact")
            sources = r.get("sources", [])

            correct_html = f'<div class="verdict-text">📌 <b>Correct fact:</b> {correct}</div>' if correct else ""
            src_html = ""
            if sources:
                links = " · ".join(f'<span class="source-link">{s}</span>' for s in sources[:2])
                src_html = f'<div class="verdict-text" style="margin-top:0.3rem">🔗 {links}</div>'

            st.markdown(f"""<div class="claim-card {css}">
  <span class="badge {bc}">{em} {v}</span>
  <span style="color:#64748b;font-size:0.75rem;margin-left:0.5rem">{r.get('confidence','')}</span>
  <div class="claim-text">"{r['claim']}"</div>
  <div class="verdict-text">{r.get('explanation','')}</div>
  {correct_html}
  {src_html}
</div>""", unsafe_allow_html=True)

        # Download JSON report
        report_json = json.dumps({"summary": counts, "claims": results}, indent=2)
        st.download_button("⬇️ Download Full Report (JSON)",
                           data=report_json,
                           file_name="factcheck_report.json",
                           mime="application/json")
