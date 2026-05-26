# Python AI Engine

FastAPI service that generates automated test steps for Selenium.

## 🆕 Multi-Model AI Support (v2.0)

Now supports **3 AI providers** with automatic fallback:
- **OpenAI GPT-4** (Best quality)
- **Groq Llama 70B** (Fast & free tier)
- **Hugging Face Mixtral** (Open source)

👉 See [MULTI_MODEL_SETUP.md](MULTI_MODEL_SETUP.md) for complete setup guide!

---

## Setup

### Quick Start (Linux/Mac)
```bash
chmod +x setup.sh
./setup.sh
```

### Manual Setup
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

## Running the Server

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Start the server
python main.py
```

The server will start on **http://localhost:5000**

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:5000/docs
- ReDoc: http://localhost:5000/redoc

## API Endpoint

### POST /api/generate-tests

**Request:**
```json
{
  "url": "https://example.com",
  "context": {
    "browser": "chrome",
    "testType": "smoke"
  }
}
```

**Response:**
```json
{
  "tests": [
    {
      "name": "AI Generated Smoke Test",
      "description": "Basic interaction check for https://example.com",
      "steps": [
        {
          "action": "open_url",
          "url": "https://example.com"
        },
        {
          "action": "type",
          "selector": "input[name='q']",
          "value": "Selenium Testing"
        },
        {
          "action": "click",
          "selector": "input[name='btnK']"
        },
        {
          "action": "assert_text",
          "selector": "body",
          "expectedText": "Selenium"
        }
      ]
    }
  ]
}
```

## Next Steps

The current implementation returns mock data. To implement real AI-powered test generation:

1. **Fetch HTML**: Use `requests` or `playwright` to fetch the target URL
2. **Extract Elements**: Parse HTML with BeautifulSoup to identify interactive elements
3. **Generate Tests**: Send the HTML structure to OpenAI API to generate test steps
4. **Return Response**: Format the AI response into the expected JSON structure

## Project Structure

```
ai-engine/
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
├── setup.sh            # Setup script
├── README.md           # This file
└── venv/               # Virtual environment (created during setup)
```

## Configuration

The server runs on port **5000** by default, matching the Java Orchestrator's configuration:
```
ai.engine.base-url: http://localhost:5000
```
