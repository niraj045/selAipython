# 🚀 Quick Start Guide

Get the Python AI Engine running in 5 minutes!

## Step 1: Setup

```bash
cd ai-engine
chmod +x setup.sh
./setup.sh
```

## Step 2: Configure API Key

Edit `.env` file and add your OpenAI API key:

```bash
nano .env
```

Add:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

Get your API key from: https://platform.openai.com/api-keys

## Step 3: Start the Server

```bash
source venv/bin/activate
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:5000
```

## Step 4: Test It!

Open a new terminal and test:

```bash
# Health check
curl http://localhost:5000/api/health

# Generate tests
curl -X POST http://localhost:5000/api/generate-tests \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.google.com",
    "context": {
      "browser": "chrome",
      "testType": "functional"
    }
  }'
```

## 🎉 You're Done!

The AI Engine is now ready to:
- Fetch web pages using Playwright
- Analyze HTML content
- Generate test steps using GPT-4
- Return structured JSON to your Java backend

## Next Steps

1. **Integrate with Java**: Update your Java backend to call `http://localhost:5000/api/generate-tests`
2. **Test Different URLs**: Try login pages, forms, search pages
3. **Monitor Costs**: Check your OpenAI usage dashboard
4. **Optimize**: Adjust `MAX_HTML_LENGTH` in config.py if needed

## Troubleshooting

**Playwright error?**
```bash
playwright install chromium
```

**Port 5000 in use?**
```bash
# Edit .env
PORT=5001
```

**OpenAI error?**
- Verify API key in `.env`
- Check OpenAI account has credits

## 📚 More Info

- Full documentation: [README.md](README.md)
- Integration guide: [TEST_INTEGRATION.md](TEST_INTEGRATION.md)
- API docs: http://localhost:5000/docs (when running)
