# 🛠️ Development Guide

## For Developers Working on the AI Engine

### Project Overview

This is a production-ready FastAPI service that generates Selenium test cases using AI (OpenAI GPT-4) and web scraping (Playwright).

## 🏗️ Architecture

### Components

1. **API Layer** ([main.py](main.py))
   - FastAPI routes
   - Request/response handling
   - Error management

2. **Service Layer** (services/)
   - `dom_service.py` - Web scraping logic
   - `llm_service.py` - AI integration

3. **Data Layer** (models/)
   - `dtos.py` - Pydantic models for validation

4. **Configuration** ([config.py](config.py))
   - Environment variables
   - Settings management

### Data Flow

```
Request → main.py → dom_service → llm_service → Response
                        ↓              ↓
                   Playwright      OpenAI API
```

## 🔧 Development Setup

### 1. Clone & Setup

```bash
cd ai-engine
./setup.sh
source venv/bin/activate
```

### 2. Install Dev Dependencies (Optional)

```bash
pip install pytest pytest-asyncio httpx black flake8 mypy
```

### 3. Configure IDE

**VS Code settings.json:**
```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/venv/bin/python",
  "python.linting.enabled": true,
  "python.formatting.provider": "black",
  "editor.formatOnSave": true
}
```

## 📝 Code Style

### Formatting

Use Black for formatting:
```bash
black .
```

### Linting

Use Flake8:
```bash
flake8 --max-line-length=100 .
```

### Type Checking

Use MyPy:
```bash
mypy main.py services/ models/
```

## 🧪 Testing

### Manual Testing

```bash
# Start server
python main.py

# In another terminal
curl http://localhost:5000/api/health

curl -X POST http://localhost:5000/api/generate-tests \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com", "context": {"browser": "chrome", "testType": "functional"}}'
```

### Unit Tests (To Be Implemented)

Create `tests/` directory:
```bash
mkdir tests
touch tests/__init__.py
touch tests/test_dom_service.py
touch tests/test_llm_service.py
```

Example test:
```python
import pytest
from services.dom_service import DomService

@pytest.mark.asyncio
async def test_fetch_clean_html():
    service = DomService()
    html = await service.fetch_clean_html("https://example.com")
    assert html is not None
    assert len(html) > 0
```

Run tests:
```bash
pytest tests/
```

## 🔍 Debugging

### Enable Debug Logging

In [main.py](main.py):
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### VS Code Debug Configuration

`.vscode/launch.json`:
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "main:app",
        "--reload",
        "--host", "0.0.0.0",
        "--port", "5000"
      ],
      "jinja": true,
      "justMyCode": true
    }
  ]
}
```

### Debugging Tips

1. **Print Statements**: Use `print()` for quick debugging
2. **Logging**: Use `logging.debug()` for production
3. **Playwright Debug**: Set `headless=False` to see browser
4. **OpenAI Requests**: Log prompts and responses

## 🚀 Making Changes

### Adding a New Test Action

1. Update `models/dtos.py`:
```python
class TestStep(BaseModel):
    action: str  # Add your new action to comments
```

2. Update `services/llm_service.py` prompt:
```python
system_prompt = """
...
"action": "open_url" | "click" | "your_new_action",
...
"""
```

3. Document in README.md

### Modifying HTML Cleaning Logic

Edit `services/dom_service.py`:
```python
# Add more tags to remove
for tag in soup(["script", "style", "svg", "your_tag"]):
    tag.decompose()
```

### Changing OpenAI Model

Edit `.env`:
```bash
OPENAI_MODEL=gpt-3.5-turbo  # Cheaper
# or
OPENAI_MODEL=gpt-4-turbo-preview  # Better quality
```

### Adjusting Timeouts

Edit `config.py`:
```python
PAGE_TIMEOUT = int(os.getenv("PAGE_TIMEOUT", 60000))  # 60 seconds
```

## 📊 Performance Optimization

### 1. Caching HTML

Add Redis cache for frequently tested URLs:
```python
import redis

cache = redis.Redis(host='localhost', port=6379)

async def fetch_clean_html(self, url: str) -> str:
    cached = cache.get(url)
    if cached:
        return cached.decode()
    
    html = await self._fetch_from_web(url)
    cache.setex(url, 3600, html)  # Cache for 1 hour
    return html
```

### 2. Background Processing

Use FastAPI background tasks:
```python
from fastapi import BackgroundTasks

@app.post("/api/generate-tests-async")
async def generate_async(request: AiAnalysisRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_request, request)
    return {"status": "processing", "id": task_id}
```

### 3. Connection Pooling

Use aiohttp for better performance:
```python
import aiohttp

async with aiohttp.ClientSession() as session:
    async with session.get(url) as response:
        html = await response.text()
```

## 🔒 Security Best Practices

### 1. Input Validation

Always validate URLs:
```python
from urllib.parse import urlparse

def is_valid_url(url: str) -> bool:
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False
```

### 2. Rate Limiting

Add rate limiting middleware:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/generate-tests")
@limiter.limit("5/minute")
async def generate_tests(request: Request):
    ...
```

### 3. API Key Authentication

Add authentication:
```python
from fastapi import Header, HTTPException

async def verify_api_key(x_api_key: str = Header()):
    if x_api_key != os.getenv("API_KEY"):
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

@app.post("/api/generate-tests")
async def generate_tests(request: AiAnalysisRequest, api_key: str = Depends(verify_api_key)):
    ...
```

## 📦 Deployment

### Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN playwright install --with-deps chromium

COPY . .

EXPOSE 5000

CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t ai-engine .
docker run -p 5000:5000 --env-file .env ai-engine
```

### systemd Service

Create `/etc/systemd/system/ai-engine.service`:
```ini
[Unit]
Description=AI Test Generation Engine
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/ai-engine
Environment="PATH=/opt/ai-engine/venv/bin"
ExecStart=/opt/ai-engine/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## 🐛 Common Issues

### Issue: Import Errors

**Solution:**
```bash
# Ensure you're in venv
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Playwright Not Found

**Solution:**
```bash
playwright install chromium
```

### Issue: OpenAI Rate Limit

**Solution:**
- Implement exponential backoff
- Use gpt-3.5-turbo instead
- Add caching

## 📚 Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Playwright Python](https://playwright.dev/python/)
- [OpenAI API](https://platform.openai.com/docs)
- [Pydantic](https://docs.pydantic.dev/)

## 🤝 Contributing

1. Create a feature branch
2. Make changes
3. Test thoroughly
4. Update documentation
5. Submit pull request

## 📞 Need Help?

1. Check [README.md](README.md) for general docs
2. Check [QUICKSTART.md](QUICKSTART.md) for setup
3. Check logs for errors
4. Review OpenAI API status
5. Check Playwright documentation

---

Happy coding! 🚀
