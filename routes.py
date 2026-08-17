from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from app.services.groq_ai_service import GroqAIService
from app.utils.file_extractor import FileExtractor
from app.utils.report_generator import ReportGenerator
import io
import traceback

router           = APIRouter()
groq_service     = GroqAIService()
file_extractor   = FileExtractor()
report_generator = ReportGenerator()

ALLOWED_EXTENSIONS = [".pdf", ".xlsx", ".xls"]


@router.post("/analyze")
async def analyze_financial_document(file: UploadFile = File(...)):

    filename_lower = file.filename.lower()

    if not any(filename_lower.endswith(ext) for ext in ALLOWED_EXTENSIONS):
        raise HTTPException(
            status_code=400,
            detail="Only PDF and Excel (.xlsx, .xls) files are supported."
        )

    # Step 1: Read file
    try:
        file_bytes = await file.read()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read file: {str(e)}")

    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Step 2: Extract text
    try:
        extracted_text = file_extractor.extract(file_bytes, file.filename)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Text extraction failed: {str(e)}")

    if not extracted_text or len(extracted_text.strip()) < 30:
        raise HTTPException(
            status_code=422,
            detail="Could not extract text from file. Make sure it is not a scanned image."
        )

    # Step 3: Call Groq AI
    analysis = None
    try:
        analysis = await groq_service.analyze(extracted_text)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {str(e)}")

    # Step 4: Validate response
    if analysis is None or len(str(analysis).strip()) == 0:
        raise HTTPException(
            status_code=500,
            detail="AI returned empty response. Please try again."
        )

    # Step 5: Return result — always as JSON with analysis key
    return JSONResponse(content={
        "filename":              file.filename,
        "extracted_text_length": len(extracted_text),
        "analysis":              str(analysis)
    })


@router.post("/download-report")
async def download_report(payload: dict):
    analysis = payload.get("analysis", "")
    filename = payload.get("filename", "document")

    if not analysis:
        raise HTTPException(status_code=400, detail="No analysis text provided.")

    try:
        pdf_bytes = report_generator.generate_pdf(analysis, filename)
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    f"attachment; filename=FinSight_{filename}.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation error: {str(e)}")


@router.get("/health")
async def health_check():
    return {"status": "ok", "message": "FinSight AI backend is running"}
