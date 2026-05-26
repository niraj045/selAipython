from pydantic import BaseModel, Field
from typing import List, Optional

class Context(BaseModel):
    browser: Optional[str] = "chrome"
    testType: Optional[str] = "functional"

class AiAnalysisRequest(BaseModel):
    url: str
    context: Optional[Context] = Field(default_factory=Context)
    userPrompt: Optional[str] = None

class TestStep(BaseModel):
    action: str
    selector: Optional[str] = None
    value: Optional[str] = None
    url: Optional[str] = None
    expectedText: Optional[str] = None
    description: Optional[str] = None

class TestCase(BaseModel):
    name: str
    description: str
    steps: List[TestStep]

class AiAnalysisResponse(BaseModel):
    tests: List[TestCase]

class HealthResponse(BaseModel):
    status: str
    providers: dict
    version: str = "2.0.0"
