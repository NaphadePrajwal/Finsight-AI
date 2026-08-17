import streamlit as st
import requests
import re
import time
import plotly.graph_objects as go

st.set_page_config(page_title="FinSimplify AI", page_icon="📊", layout="wide")

BACKEND_URL = "http://127.0.0.1:8000"

KEYWORD_CATEGORIES = {
    "positive": [
        "profit","gain","surplus","increase","growth","healthy","positive",
        "strong","good","excellent","improved","higher","rising","earned",
        "received","credited","income","saved"
    ],
    "negative": [
        "loss","debt","loan","decline","decrease","worry","risk","negative",
        "concern","problem","issue","overdue","deficit","unpaid","liability",
        "borrowed","interest","penalty","fine"
    ],
    "neutral": [
        "total","amount","balance","paid","spent","bought","sold","stock",
        "salary","expense","purchase","sale","closing","opening","period",
        "year","month","account","statement"
    ]
}

SECTION_META = {
    "document type":         ("📄", "Document Type"),
    "document introduction": ("🏢", "Document Introduction"),
    "quick snapshot":        ("⚡", "Quick Snapshot"),
    "simple breakdown":      ("🔍", "Simple Breakdown"),
    "health check":          ("🩺", "Health Check"),
    "things to watch":       ("⚠️", "Things to Watch Out For"),
    "overall verdict":       ("✅", "Overall Verdict"),
}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;}
.stApp{background:#0d1117;color:#e6edf3;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{padding-top:2rem;padding-bottom:3rem;max-width:1150px;}
[data-testid="stTabs"] [data-testid="stTab"]{background:#161b22 !important;border:1px solid #21262d !important;border-radius:10px 10px 0 0 !important;color:#7d8590 !important;font-size:0.95rem !important;font-weight:500 !important;padding:0.6rem 1.8rem !important;margin-right:4px !important;}
[data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"]{background:linear-gradient(135deg,#1a7f64,#0d6efd) !important;color:white !important;border-color:transparent !important;}
[data-testid="stTabContent"]{background:#0d1117 !important;border:1px solid #21262d !important;border-radius:0 12px 12px 12px !important;padding:2rem !important;}
.hero-wrap{display:flex;align-items:flex-start;gap:1.6rem;padding:2.4rem 0 2rem 0;border-bottom:1px solid #21262d;margin-bottom:2.4rem;}
.hero-badge{background:linear-gradient(135deg,#1a7f64 0%,#0d6efd 100%);border-radius:14px;padding:14px 18px;font-size:2.2rem;line-height:1;flex-shrink:0;box-shadow:0 0 40px rgba(26,127,100,0.35);}
.hero-title{font-family:'DM Serif Display',serif;font-size:2.6rem;font-weight:400;color:#e6edf3;line-height:1.1;margin:0 0 0.45rem 0;letter-spacing:-0.02em;}
.hero-title span{color:#3fb950;font-style:italic;}
.hero-sub{font-size:0.98rem;color:#7d8590;font-weight:300;margin:0;line-height:1.6;}
[data-testid="stFileUploader"]>div{background:#161b22 !important;border:1.5px dashed #30363d !important;border-radius:16px !important;padding:1.6rem !important;}
.stButton>button{background:linear-gradient(135deg,#1a7f64 0%,#0d6efd 100%) !important;color:white !important;border:none !important;border-radius:10px !important;padding:0.65rem 2.2rem !important;font-weight:600 !important;font-size:1rem !important;box-shadow:0 0 24px rgba(26,127,100,0.3) !important;}
.stDownloadButton>button{background:linear-gradient(135deg,#0d6efd 0%,#1a7f64 100%) !important;color:white !important;border:none !important;border-radius:10px !important;padding:0.65rem 2rem !important;font-weight:600 !important;}
.section-label{font-family:'JetBrains Mono',monospace;font-size:0.72rem;font-weight:500;text-transform:uppercase;letter-spacing:0.14em;color:#3fb950;margin-bottom:0.6rem;margin-top:2rem;}
.doc-type-badge{display:inline-block;background:linear-gradient(135deg,#1a7f64,#0d6efd);color:white;font-family:'DM Serif Display',serif;font-size:1.1rem;padding:0.5rem 1.4rem;border-radius:30px;margin-bottom:1.4rem;}
.analysis-card{background:#161b22;border:1px solid #21262d;border-radius:16px;padding:2rem 2.4rem;margin-bottom:1.4rem;position:relative;overflow:hidden;}
.analysis-card::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,#1a7f64,#0d6efd);border-radius:16px 16px 0 0;}
.card-header{display:flex;align-items:center;gap:0.8rem;margin-bottom:1.1rem;}
.card-icon{font-size:1.4rem;}
.card-title{font-family:'DM Serif Display',serif;font-size:1.25rem;font-weight:400;color:#e6edf3;margin:0;}
.card-body{color:#c9d1d9;font-size:0.95rem;line-height:1.8;font-weight:300;}
.meta-row{display:flex;gap:0.8rem;flex-wrap:wrap;margin-bottom:1.5rem;}
.meta-chip{background:#21262d;border:1px solid #30363d;border-radius:8px;padding:0.35rem 0.85rem;font-family:'JetBrains Mono',monospace;font-size:0.78rem;color:#7d8590;}
.meta-chip span{color:#3fb950;font-weight:500;}
.result-banner{background:linear-gradient(135deg,#1a2332,#0d1f2d);border:1px solid #1a7f64;border-radius:12px;padding:1.2rem 1.8rem;margin-bottom:2rem;display:flex;align-items:center;justify-content:space-between;}
.verdict-box{background:linear-gradient(135deg,#1a2332,#0d1f2d);border:2px solid #3fb950;border-radius:16px;padding:1.8rem 2rem;text-align:center;margin-bottom:1.4rem;}
.verdict-text{font-family:'DM Serif Display',serif;font-size:1.3rem;color:#e6edf3;line-height:1.6;}
[data-testid="stExpander"]{background:#161b22 !important;border:1px solid #21262d !important;border-radius:12px !important;}
</style>
""", unsafe_allow_html=True)

# Session state
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "analysis_data" not in st.session_state:
    st.session_state.analysis_data = {}


def parse_sections(text):
    pattern  = re.compile(r"##\s+(.*?)\n(.*?)(?=\n##\s+|\Z)", re.DOTALL)
    sections = []
    for title, body in pattern.findall(text):
        title_clean = title.strip()
        icon = "📄"
        for key, (ic, _) in SECTION_META.items():
            if key in title_clean.lower():
                icon = ic
                break
        sections.append({"title": title_clean, "body": body.strip(), "icon": icon})
    return sections


def detect_currency(text):
    if "₹" in text or "rs." in text.lower() or "rupee" in text.lower() or "inr" in text.lower():
        return "₹", "INR"
    elif "$" in text or "dollar" in text.lower() or "usd" in text.lower():
        return "$", "USD"
    elif "€" in text or "euro" in text.lower():
        return "€", "EUR"
    elif "£" in text or "pound" in text.lower():
        return "£", "GBP"
    return "₹", "INR"


def detect_doc_type(text):
    t = text.lower()
    if "profit" in t and "loss" in t:
        return "📊 Profit & Loss Statement"
    elif "balance sheet" in t or ("assets" in t and "liabilities" in t):
        return "🏦 Balance Sheet"
    elif "cash flow" in t:
        return "💵 Cash Flow Statement"
    elif "bank statement" in t or ("debit" in t and "credit" in t and "balance" in t):
        return "🏧 Bank Statement"
    elif "tax" in t and ("return" in t or "itr" in t):
        return "🧾 Tax Return"
    elif "audit" in t:
        return "🔍 Audit Report"
    elif "budget" in t:
        return "📋 Budget Report"
    elif "invoice" in t:
        return "🧾 Invoice Summary"
    return "📄 Financial Document"


def build_charts(analysis_text, currency_symbol):
    sections = parse_sections(analysis_text)
    clrs     = ["#1a7f64","#0d6efd","#e85d04","#7209b7","#d62828","#2dc653","#f0a500","#58a6ff"]
    charts   = []

    # Extract amounts
    amount_pattern = re.compile(
        r"([A-Za-z\s\(\)]+?)[·\-—:]\s*(?:₹|Rs\.?|\$|€|£)([\d,]+(?:\.\d+)?)",
        re.IGNORECASE)
    labels = []
    values = []
    for sec in sections:
        for match in amount_pattern.finditer(sec["body"]):
            label = re.sub(r'[^\w\s]', '', match.group(1)).strip()
            label = re.sub(r'\s+', ' ', label).strip()
            try:
                val = float(match.group(2).replace(",", ""))
                if val > 0 and 2 < len(label) < 45:
                    labels.append(label[:35])
                    values.append(val)
            except:
                continue

    seen = {}
    for l, v in zip(labels, values):
        key = l.lower()
        if key not in seen or v > seen[key][1]:
            seen[key] = (l, v)
    labels = [v[0] for v in seen.values()]
    values = [v[1] for v in seen.values()]

    # Chart 1 — Key amounts
    if labels and values:
        sorted_pairs = sorted(zip(values, labels), reverse=True)[:8]
        sorted_vals, sorted_labels = zip(*sorted_pairs)
        fig1 = go.Figure(go.Bar(
            x=list(sorted_labels), y=list(sorted_vals),
            marker=dict(color=clrs[:len(sorted_labels)], line=dict(color="#30363d", width=1)),
            text=[f"{currency_symbol}{v:,.0f}" for v in sorted_vals],
            textposition="outside", textfont=dict(color="#e6edf3", size=10)))
        fig1.update_layout(
            title=dict(text=f"Key Amounts from the Document ({currency_symbol})",
                       font=dict(color="#e6edf3", size=14)),
            paper_bgcolor="#161b22", plot_bgcolor="#0d1117",
            font=dict(color="#7d8590", family="DM Sans"),
            xaxis=dict(gridcolor="#21262d", tickangle=-20, tickfont=dict(size=10)),
            yaxis=dict(gridcolor="#21262d", title=f"Amount ({currency_symbol})", tickformat=",.0f"),
            margin=dict(t=60, b=140, l=60, r=20), height=400)
        charts.append(fig1)

    # Chart 2 — Money In vs Out
    income_val = expense_val = profit_val = 0
    try:
        m = re.search(r'(?:total.*?(?:sales|income|earned|came in|selling).*?)(?:Rs\.?|₹|\$|€|£)([\d,]+)', analysis_text, re.IGNORECASE)
        if m: income_val = float(m.group(1).replace(",",""))
        m = re.search(r'(?:total.*?(?:expense|spent|cost|going out|went out).*?)(?:Rs\.?|₹|\$|€|£)([\d,]+)', analysis_text, re.IGNORECASE)
        if m: expense_val = float(m.group(1).replace(",",""))
        m = re.search(r'(?:(?:net\s+)?profit|money left|left after|left over).*?(?:Rs\.?|₹|\$|€|£)([\d,]+)', analysis_text, re.IGNORECASE)
        if m: profit_val = float(m.group(1).replace(",",""))
    except:
        pass

    categories = []; amounts = []; bar_colors = []
    if income_val  > 0: categories.append("Money\nCame In");  amounts.append(income_val);  bar_colors.append("#3fb950")
    if expense_val > 0: categories.append("Money\nWent Out"); amounts.append(expense_val); bar_colors.append("#f85149")
    if profit_val  > 0: categories.append("Money\nLeft Over");amounts.append(profit_val);  bar_colors.append("#58a6ff")

    if categories:
        fig2 = go.Figure(go.Bar(
            x=categories, y=amounts,
            marker=dict(color=bar_colors, line=dict(color="#30363d", width=1)),
            text=[f"{currency_symbol}{v:,.0f}" for v in amounts],
            textposition="outside", textfont=dict(color="#e6edf3", size=12), width=0.5))
        fig2.update_layout(
            title=dict(text="Simple Money Summary", font=dict(color="#e6edf3", size=14)),
            paper_bgcolor="#161b22", plot_bgcolor="#0d1117",
            font=dict(color="#7d8590", family="DM Sans"),
            xaxis=dict(gridcolor="#21262d", tickfont=dict(size=12)),
            yaxis=dict(gridcolor="#21262d", title=f"Amount ({currency_symbol})", tickformat=",.0f"),
            margin=dict(t=60, b=80, l=60, r=20), height=400)
        charts.append(fig2)

    # Chart 3 — Good vs Warning
    tl  = analysis_text.lower()
    pos = sum(tl.count(w) for w in KEYWORD_CATEGORIES["positive"])
    neg = sum(tl.count(w) for w in KEYWORD_CATEGORIES["negative"])
    fig3 = go.Figure(go.Pie(
        labels=["Good Signs", "Warning Signs"],
        values=[max(pos,1), max(neg,1)],
        marker=dict(colors=["#3fb950","#f85149"], line=dict(color="#0d1117", width=3)),
        hole=0.65, textinfo="label+percent", textfont=dict(color="#e6edf3", size=12)))
    fig3.add_annotation(text="👍" if pos >= neg else "⚠️",
                        x=0.5, y=0.5, font=dict(size=32), showarrow=False)
    fig3.update_layout(
        title=dict(text="Good Signs vs Warning Signs", font=dict(color="#e6edf3", size=14)),
        paper_bgcolor="#161b22", font=dict(color="#7d8590"),
        margin=dict(t=60, b=20, l=20, r=20), height=400,
        showlegend=True, legend=dict(font=dict(color="#e6edf3", size=11), bgcolor="#161b22"))
    charts.append(fig3)
    return charts


def render_results(analysis_text, filename, text_len, elapsed):
    currency_symbol, currency_name = detect_currency(analysis_text)
    doc_type   = detect_doc_type(analysis_text)
    word_count = len(analysis_text.split())
    sections   = parse_sections(analysis_text)

    st.markdown(f"""
    <div class="result-banner">
        <div>
            <div style="font-size:0.75rem;font-family:'JetBrains Mono',monospace;
                        color:#3fb950;text-transform:uppercase;letter-spacing:0.1em;
                        margin-bottom:0.3rem">Analysis Complete</div>
            <div style="font-family:'DM Serif Display',serif;font-size:1.3rem;color:#e6edf3;">
                {filename}
            </div>
        </div>
        <div style="text-align:right;font-size:0.85rem;color:#7d8590;line-height:1.8;">
            ⏱ {elapsed:.1f}s &nbsp;·&nbsp; 🔤 {text_len:,} chars &nbsp;·&nbsp;
            💬 {word_count:,} words &nbsp;·&nbsp; 💱 {currency_name}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f'<div class="doc-type-badge">{doc_type}</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div class="meta-row">
        <div class="meta-chip">📄 <span>{filename}</span></div>
        <div class="meta-chip">💱 Currency: <span>{currency_symbol} {currency_name}</span></div>
        <div class="meta-chip">🤖 <span>LLaMA 3.3 70B · Groq</span></div>
        <div class="meta-chip">⏱ Time: <span>{elapsed:.1f}s</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Introduction + Snapshot
    intro_sec    = next((s for s in sections if "introduction" in s["title"].lower()), None)
    snapshot_sec = next((s for s in sections if "snapshot"     in s["title"].lower()), None)

    if intro_sec or snapshot_sec:
        c1, c2 = st.columns(2, gap="large")
        if intro_sec:
            with c1:
                st.markdown('<div class="section-label">🏢 About this Document</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="analysis-card">
                    <div class="card-body">{intro_sec["body"].replace(chr(10), "<br>")}</div>
                </div>""", unsafe_allow_html=True)
        if snapshot_sec:
            with c2:
                st.markdown('<div class="section-label">⚡ Quick Numbers</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="analysis-card">
                    <div class="card-body" style="font-size:1rem;line-height:2.2;">
                        {snapshot_sec["body"].replace(chr(10), "<br>")}
                    </div>
                </div>""", unsafe_allow_html=True)

    # Charts
    st.markdown('<div class="section-label">📊 Visual Charts</div>', unsafe_allow_html=True)
    charts = build_charts(analysis_text, currency_symbol)
    if len(charts) >= 2:
        c1, c2 = st.columns(2)
        with c1: st.plotly_chart(charts[0], use_container_width=True, config={"displayModeBar": False})
        with c2: st.plotly_chart(charts[1], use_container_width=True, config={"displayModeBar": False})
        if len(charts) >= 3:
            st.plotly_chart(charts[2], use_container_width=True, config={"displayModeBar": False})
    elif len(charts) == 1:
        st.plotly_chart(charts[0], use_container_width=True, config={"displayModeBar": False})

    # Detailed breakdown
    skip      = ["introduction", "snapshot"]
    remaining = [s for s in sections if not any(sk in s["title"].lower() for sk in skip)]

    if remaining:
        st.markdown('<div class="section-label">🔍 Detailed Breakdown</div>', unsafe_allow_html=True)

        verdict_sec = next((s for s in remaining if "verdict" in s["title"].lower()), None)
        others      = [s for s in remaining if "verdict" not in s["title"].lower()]

        for sec in others:
            body = sec["body"]
            body = re.sub(r"\*\*(.*?)\*\*", r"<strong style='color:#e6edf3'>\1</strong>", body)
            body = re.sub(r"^\s*[-•]\s+(.+)$",
                          r"<li style='margin-bottom:0.4rem;color:#c9d1d9'>\1</li>",
                          body, flags=re.MULTILINE)
            body = re.sub(r"(<li.*?</li>\n?)+",
                          r"<ul style='padding-left:1.4rem;margin:0.6rem 0'>\g<0></ul>",
                          body, flags=re.DOTALL)
            body = re.sub(r"\|(.+?)\|(.+?)\|(.+?)\|",
                          r"<div style='display:flex;gap:1rem;padding:0.3rem 0;"
                          r"border-bottom:1px solid #21262d'>"
                          r"<span style='flex:1;color:#7d8590'>\1</span>"
                          r"<span style='flex:1;color:#e6edf3'>\2</span>"
                          r"<span style='flex:0.5'>\3</span></div>", body)
            body = body.replace("\n\n", "<br>").replace("\n", " ")
            st.markdown(f"""
            <div class="analysis-card">
                <div class="card-header">
                    <span class="card-icon">{sec['icon']}</span>
                    <p class="card-title">{sec['title']}</p>
                </div>
                <div class="card-body">{body}</div>
            </div>""", unsafe_allow_html=True)

        if verdict_sec:
            body = verdict_sec["body"].replace("\n", "<br>")
            st.markdown(f"""
            <div class="verdict-box">
                <div style="font-size:1.5rem;margin-bottom:0.6rem">✅</div>
                <div class="verdict-text">{body}</div>
            </div>""", unsafe_allow_html=True)

    # PDF Download
    st.markdown('<div class="section-label">📥 Download Your Report</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#161b22;border:1px solid #21262d;border-radius:12px;
                padding:1.4rem 1.8rem;margin-bottom:1rem;">
        <div style="font-family:'DM Serif Display',serif;font-size:1.1rem;
                    color:#e6edf3;margin-bottom:0.4rem;">
            📄 Download Full Simplified Report as PDF
        </div>
        <div style="font-size:0.88rem;color:#7d8590;">
            Get the complete simplified explanation as a clean easy-to-read PDF.
        </div>
    </div>""", unsafe_allow_html=True)

    if st.button("⬇️ Generate & Download PDF Report"):
        with st.spinner("Generating your PDF..."):
            try:
                resp = requests.post(
                    f"{BACKEND_URL}/download-report",
                    json={"analysis": analysis_text, "filename": filename},
                    timeout=60)
                if resp.status_code == 200:
                    st.download_button(
                        label="📥 Click here to save your PDF",
                        data=resp.content,
                        file_name=f"FinSimplify_{filename}_Simplified.pdf",
                        mime="application/pdf")
                    st.success("✅ PDF ready! Click above to download.")
                else:
                    st.error(f"PDF error: {resp.json().get('detail','Unknown error')}")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    st.markdown("---")
    if st.button("🔄 Analyze Another Document"):
        st.session_state.analysis_done = False
        st.session_state.analysis_data = {}
        st.rerun()

    with st.expander("🔧 View raw AI output"):
        st.code(analysis_text, language="markdown")


# MAIN LAYOUT
st.markdown("""
<div class="hero-wrap">
    <div class="hero-badge">📊</div>
    <div>
        <p class="hero-title">FinSimplify <span>AI</span></p>
        <p class="hero-sub">
            Upload any financial document — P&amp;L, Balance Sheet, Bank Statement,
            Tax Return, Excel and more.<br>
            Get a <strong style="color:#e6edf3">simple plain English explanation</strong>
            with charts and PDF export. 
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📂  Upload Document", "📊  Analysis Results"])

with tab1:
    col_left, _ = st.columns([2, 1], gap="large")

    with col_left:
        uploaded_file = st.file_uploader(
            "Drop any financial PDF or Excel file here",
            type=["pdf", "xlsx", "xls"],
            label_visibility="collapsed")

        if uploaded_file:
            st.markdown(f"""
            <div style="background:#1a2332;border:1px solid #1a7f64;border-radius:10px;
                        padding:0.8rem 1.2rem;margin:0.8rem 0;font-size:0.88rem;color:#3fb950;">
                ✓ &nbsp;<strong>{uploaded_file.name}</strong>
                &nbsp;·&nbsp; {uploaded_file.size/1024:.1f} KB &nbsp;·&nbsp; Ready
            </div>""", unsafe_allow_html=True)

        analyze_btn = st.button(
            "⚡ Analyze & Simplify Document",
            disabled=(uploaded_file is None))

        if st.session_state.analysis_done:
            st.markdown("""
            <div style="background:#1a2d1a;border:1px solid #3fb950;border-radius:10px;
                        padding:0.8rem 1.2rem;margin-top:1rem;font-size:0.88rem;color:#3fb950;">
                ✅ Analysis ready — switch to <strong>📊 Analysis Results</strong> tab
            </div>""", unsafe_allow_html=True)

    if analyze_btn and uploaded_file:
        with st.spinner("AI is reading and simplifying your document…"):
            try:
                start    = time.time()
                response = requests.post(
                    f"{BACKEND_URL}/analyze",
                    files={"file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type or "application/octet-stream"
                    )},
                    timeout=120)
                elapsed = time.time() - start

                if response.status_code == 200:
                    try:
                        data = response.json()
                    except Exception:
                        st.error("❌ Could not read backend response. Please restart the backend and try again.")
                        st.stop()

                    if not isinstance(data, dict):
                        st.error("❌ Unexpected response format from backend.")
                    elif "analysis" not in data:
                        st.error(f"❌ Backend response missing analysis field. Got: {list(data.keys())}")
                    elif not data["analysis"] or len(data["analysis"].strip()) == 0:
                        st.error("❌ AI returned empty analysis. Please try again.")
                    else:
                        st.session_state.analysis_done = True
                        st.session_state.analysis_data = {
                            "analysis": data["analysis"],
                            "filename": data.get("filename", uploaded_file.name),
                            "text_len": data.get("extracted_text_length", 0),
                            "elapsed":  elapsed,
                        }
                        st.success("✅ Done! Switch to **📊 Analysis Results** tab.")

                elif response.status_code == 429:
                    st.error("⏳ Groq API rate limit reached. Please wait 1 minute and try again.")
                elif response.status_code == 422:
                    st.error("⚠️ Could not read text from file. Make sure it is not a scanned image PDF.")
                elif response.status_code == 400:
                    st.error(f"❌ {response.json().get('detail', 'Bad request')}")
                else:
                    try:
                        detail = response.json().get("detail", "Unknown error")
                    except:
                        detail = response.text or "Unknown error"
                    st.error(f"❌ Backend error ({response.status_code}): {detail}")

            except requests.exceptions.ConnectionError:
                st.error("🔌 Cannot reach backend. Make sure it is running:\n\nuvicorn app.main:app --reload")
            except requests.exceptions.Timeout:
                st.error("⏱️ Request timed out. Try a smaller document.")
            except Exception as e:
                st.error(f"❌ Unexpected error: {str(e)}")

with tab2:
    if not st.session_state.analysis_done:
        st.markdown("""
        <div style="text-align:center;padding:5rem 0;">
            <div style="font-size:3.5rem;margin-bottom:1.2rem">📂</div>
            <div style="font-family:'DM Serif Display',serif;font-size:1.6rem;
                        color:#30363d;margin-bottom:0.6rem">No analysis yet</div>
            <div style="font-size:0.95rem;color:#484f58;">
                Go to <strong style="color:#7d8590">📂 Upload Document</strong>,
                upload a file and click Analyze.
            </div>
        </div>""", unsafe_allow_html=True)
    else:
        d = st.session_state.analysis_data
        render_results(d["analysis"], d["filename"], d["text_len"], d["elapsed"])
