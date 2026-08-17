from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import router

app = FastAPI(
    title="FinSight AI - Financial Document Analyzer",
    description="Simplify any financial document using Groq LLaMA AI",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
async def root():
    return {
        "message": "FinSight AI - Financial Document Analyzer",
        "status": "running",
        "docs": "/docs"
    }
