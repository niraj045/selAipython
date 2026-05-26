from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models.dtos import AiAnalysisRequest, AiAnalysisResponse, HealthResponse
from services.dom_service import DomService
from services.llm_service import LlmService
from config import Config
from dotenv import load_dotenv
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

load_dotenv()

app = FastAPI(
    title="SelAI Python AI Engine",
    description="Generates Selenium test cases from URLs using LLMs",
    version="2.0.0",
)

# Allow the React frontend (port 5173) and Java API gateway (port 8080)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

dom_service = DomService()
llm_service = LlmService()

logger.info("SelAI AI Engine started. Providers: %s", llm_service.provider_status())


@app.post("/api/generate-tests", response_model=AiAnalysisResponse)
async def generate_tests(request: AiAnalysisRequest):
    logger.info("Received test generation request for: %s", request.url)

    clean_html = await dom_service.fetch_clean_html(
        request.url,
        timeout_ms=Config.PAGE_TIMEOUT,
        max_length=Config.MAX_HTML_LENGTH,
    )

    if not clean_html:
        raise HTTPException(
            status_code=400,
            detail=f"Could not fetch webpage: {request.url}. The page may be unreachable or block headless browsers."
        )

    generated_test = await llm_service.generate_test_case(request.url, clean_html, request.userPrompt)

    logger.info("Test generation completed for: %s (%d steps)", request.url, len(generated_test.steps))
    return AiAnalysisResponse(tests=[generated_test])


@app.get("/api/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        providers=llm_service.provider_status(),
        version="2.0.0",
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=Config.HOST, port=Config.PORT)
