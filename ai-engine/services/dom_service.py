from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class DomService:
    async def fetch_clean_html(self, url: str, timeout_ms: int = 30000, max_length: int = 15000) -> str:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={"width": 1280, "height": 800},
                user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
            )
            page = await context.new_page()

            try:
                logger.info(f"Fetching URL: {url}")
                await page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")

                # Give dynamic content a moment to settle
                try:
                    await page.wait_for_load_state("networkidle", timeout=5000)
                except Exception:
                    pass

                content = await page.content()
                soup = BeautifulSoup(content, "html.parser")

                # Remove noise tags
                for tag in soup(["script", "style", "svg", "noscript", "iframe", "head", "meta", "link"]):
                    tag.decompose()

                # Keep only meaningful attributes for selector generation
                allowed_attrs = {
                    "id", "name", "class", "type", "placeholder", "href",
                    "action", "role", "aria-label", "value", "for", "data-testid"
                }
                for tag in soup.find_all(True):
                    attrs_to_remove = [k for k in list(tag.attrs.keys()) if k not in allowed_attrs]
                    for attr in attrs_to_remove:
                        del tag[attr]

                body = soup.find("body")
                clean_html = str(body)[:max_length] if body else str(soup)[:max_length]

                logger.info(f"Fetched {len(clean_html)} chars from {url}")
                return clean_html

            except Exception as e:
                logger.error(f"Error fetching DOM for {url}: {e}")
                return ""
            finally:
                await browser.close()
