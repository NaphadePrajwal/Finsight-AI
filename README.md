# 📊 FinSight AI — Financial Document Simplifier

Upload any financial document and get a simple plain English explanation
with charts and PDF export. Powered by LLaMA 3.3 70B via Groq.

## Supported File Types
- PDF (.pdf)
- Excel (.xlsx, .xls)

## Supported Document Types
- Profit & Loss Statement
- Balance Sheet
- Cash Flow Statement
- Bank Statement
- Tax Return / ITR
- Audit Report
- Budget Report
- Invoice Summary

## Setup

### 1. Install dependencies
```
cd financial_ai_gemini/backend
pip install -r requirements.txt
```

### 2. Add your Groq API key
Edit `backend/.env`:
```
GROQ_API_KEY=your_groq_key_here
```
Get free key at: https://console.groq.com

### 3. Run Backend (Terminal 1)
```
cd financial_ai_gemini/backend
uvicorn app.main:app --reload
```

### 4. Run Frontend (Terminal 2)
```
cd financial_ai_gemini
streamlit run frontend/streamlit_app.py
```

Open http://localhost:8501 in your browser.
