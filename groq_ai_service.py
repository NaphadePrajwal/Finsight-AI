import os
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv(dotenv_path=Path(__file__).resolve().parents[2] / ".env")


class GroqAIService:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in backend/.env file")
        self.client = Groq(api_key=api_key)
        self.model  = "llama-3.3-70b-versatile"

    def _build_prompt(self, document_text: str) -> str:
        return f"""
You are a friendly financial document explainer. Your job is to help a completely
normal person with zero finance knowledge understand any financial document.

Read the document and identify:
1. What TYPE of financial document this is
2. Who it belongs to
3. What time period it covers
4. What currency is used - USE THAT SAME CURRENCY throughout

RULES:
- Write like explaining to a friend
- No finance jargon
- Use actual numbers from the document
- Keep it short and simple

YOU MUST respond using EXACTLY these 7 section headings with ## prefix:

## DOCUMENT TYPE
What type of financial document is this.

## DOCUMENT INTRODUCTION
2-3 sentences: who owns it, what it shows, what period.

## QUICK SNAPSHOT
3-4 key numbers from the document. One per line like:
- Total money earned - [amount]
- Total money spent - [amount]
- Money left over - [amount]

## SIMPLE BREAKDOWN
Bullet points of all main items with amounts and simple explanations.

## HEALTH CHECK
Answer these simply:
- Making money? Yes/No - [amount]
- Expenses ok? Yes/No
- Any debt? Yes/No
- Overall: Good/Fair/Needs attention

## THINGS TO WATCH OUT FOR
2-3 bullet points of concerns in plain language.
If no concerns: Nothing major to worry about! Everything looks healthy.

## OVERALL VERDICT
2 sentences max. Plain friendly advice about this document.

Document to analyze:
---
{document_text[:6000]}
---
"""

    async def analyze(self, document_text: str) -> str:
        prompt = self._build_prompt(document_text)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a friendly financial document explainer for normal people. "
                            "Always use ## headings exactly as instructed. "
                            "Keep language simple. Use the currency found in the document."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=2500,
                temperature=0.1,
            )

            if not response:
                raise HTTPException(status_code=500, detail="No response from Groq API.")

            if not response.choices or len(response.choices) == 0:
                raise HTTPException(status_code=500, detail="Groq API returned no choices.")

            content = response.choices[0].message.content

            if not content or len(content.strip()) == 0:
                raise HTTPException(status_code=500, detail="Groq API returned empty content.")

            return content.strip()

        except HTTPException:
            raise
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "quota" in error_msg.lower() or "rate" in error_msg.lower():
                raise HTTPException(
                    status_code=429,
                    detail="Groq API rate limit reached. Please wait a minute and try again."
                )
            raise HTTPException(
                status_code=500,
                detail=f"Groq API error: {error_msg}"
            )
