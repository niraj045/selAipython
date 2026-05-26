import json
import os
import asyncio
import logging
from typing import Optional
from openai import AsyncOpenAI
from groq import Groq
from models.dtos import TestCase, TestStep
from config import Config

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a senior QA Automation Engineer with deep expertise in Selenium WebDriver.

Analyze the provided HTML and generate a comprehensive, realistic Selenium test case JSON.

OUTPUT must be ONLY raw JSON (no markdown, no backticks) matching this exact structure:
{
    "name": "Descriptive Test Name",
    "description": "What this test validates",
    "steps": [
        {
            "action": "open_url",
            "url": "https://example.com",
            "selector": null,
            "value": null,
            "expectedText": null,
            "description": "Navigate to the page"
        },
        {
            "action": "assert_text",
            "selector": "h1",
            "expectedText": "Expected heading",
            "url": null,
            "value": null,
            "description": "Verify page loaded"
        }
    ]
}

Supported actions: open_url | click | type | submit | assert_text | assert_element_present | scroll | select_dropdown | clear | wait

Rules:
1. ALWAYS start with action "open_url" using the exact provided URL.
2. Use stable CSS selectors: prefer #id > [name=x] > .class > tag > body.
3. Generate 5-10 meaningful steps that test real functionality (login, search, navigation, form submit, etc).
4. For forms: type into inputs, then click submit or press enter.
5. For navigation: click links and verify navigation using assert_element_present (NOT assert_text).
6. Every step must have a "description" explaining what it does.
7. Return ONLY the raw JSON object, absolutely no other text.
8. CRITICAL for assert_text: only use it when the EXACT text string is clearly visible in the provided HTML. Copy the text character-for-character from the HTML. If unsure of exact text, use assert_element_present instead.
9. NEVER guess or paraphrase text in expectedText — it must be a verbatim substring from the HTML.
10. If the user gives instructions, focus all steps on verifying what they described — skip unrelated page elements.
11. NEVER click elements that are near the top of the page (y-position close to 0) if there is a fixed/sticky header or navbar in the HTML — those elements are likely obscured by the header. Instead, use assert_element_present to verify them.
12. Prefer assert_element_present over click for verifying page content. Only click elements when the test specifically requires triggering an action (navigation, form submit, dropdown open).
"""

def _parse_test_case(content: str) -> Optional[TestCase]:
    """Parse LLM response content into a TestCase, handling common formatting issues."""
    content = content.strip()
    # Strip markdown code fences
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    elif "```" in content:
        content = content.split("```")[1].split("```")[0].strip()
    # Extract JSON object
    if "{" in content:
        start = content.find("{")
        end = content.rfind("}") + 1
        content = content[start:end]
    data = json.loads(content)
    return TestCase(**data)


class LlmService:
    def __init__(self):
        self.openai_client = None
        self.groq_client = None

        if Config.OPENAI_API_KEY:
            self.openai_client = AsyncOpenAI(api_key=Config.OPENAI_API_KEY)
            logger.info("OpenAI client initialized")

        if Config.GROQ_API_KEY:
            self.groq_client = Groq(api_key=Config.GROQ_API_KEY)
            logger.info("Groq client initialized")

    def provider_status(self) -> dict:
        return {
            "openai": "available" if self.openai_client else "no_key",
            "groq": "available" if self.groq_client else "no_key",
        }

    async def _try_openai(self, url: str, html_content: str, user_prompt: str = None) -> Optional[TestCase]:
        if not self.openai_client:
            return None
        try:
            logger.info("Trying OpenAI GPT-4...")
            user_content = f"URL: {url}\n\nHTML:\n{html_content}"
            if user_prompt:
                user_content = f"URL: {url}\n\nUSER INSTRUCTIONS: {user_prompt}\n\nHTML:\n{html_content}"
            response = await self.openai_client.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_content}
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
                timeout=40.0
            )
            result = _parse_test_case(response.choices[0].message.content)
            logger.info("OpenAI generation successful")
            return result
        except Exception as e:
            logger.error(f"OpenAI failed: {str(e)[:200]}")
            return None

    async def _try_groq(self, url: str, html_content: str, user_prompt: str = None) -> Optional[TestCase]:
        if not self.groq_client:
            return None
        try:
            logger.info("Trying Groq Llama 3.1 70B...")
            user_content = f"URL: {url}\n\nHTML:\n{html_content}"
            if user_prompt:
                user_content = f"URL: {url}\n\nUSER INSTRUCTIONS: {user_prompt}\n\nHTML:\n{html_content}"
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.groq_client.chat.completions.create(
                    model=Config.GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_content}
                    ],
                    temperature=0.2,
                    max_tokens=4096,
                    response_format={"type": "json_object"}
                )
            )
            result = _parse_test_case(response.choices[0].message.content)
            logger.info("Groq generation successful")
            return result
        except Exception as e:
            logger.error(f"Groq failed: {str(e)[:200]}")
            return None

    async def generate_test_case(self, url: str, html_content: str, user_prompt: str = None) -> TestCase:
        """Generate a test case with multi-model fallback."""

        # Try primary provider first
        if Config.PRIMARY_PROVIDER == "groq":
            result = await self._try_groq(url, html_content, user_prompt)
            if result:
                return result
            if Config.ENABLE_FALLBACK:
                logger.warning("Groq failed, falling back to OpenAI...")
                result = await self._try_openai(url, html_content, user_prompt)
                if result:
                    return result
        else:
            # Default: OpenAI first
            result = await self._try_openai(url, html_content, user_prompt)
            if result:
                return result
            if Config.ENABLE_FALLBACK:
                logger.warning("OpenAI failed, falling back to Groq...")
                result = await self._try_groq(url, html_content, user_prompt)
                if result:
                    return result

        logger.error("All LLM providers failed — returning stub")
        return TestCase(
            name="Test Generation Failed",
            description="All AI providers failed. Check your API keys in the .env file.",
            steps=[
                TestStep(
                    action="open_url",
                    url=url,
                    description="Navigate to the target URL"
                )
            ]
        )
