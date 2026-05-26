# 🔄 Multi-Model AI Setup Guide

## 🎯 Overview

Your AI Engine now supports **3 AI providers** with automatic fallback:

```
1st: OpenAI GPT-4         (Best quality, premium)
     ↓ (if fails or rate limit)
2nd: Groq Llama 70B       (Fast, free tier available)
     ↓ (if fails or rate limit)
3rd: Hugging Face Mixtral (Open source, reliable)
```

---

## 🚀 Quick Setup

### Step 1: Install New Dependencies

```bash
cd ai-engine
pip install -r requirements.txt
```

This installs:
- `groq` - Groq API client
- `huggingface-hub` - Hugging Face API client

### Step 2: Get API Keys

#### 🔵 OpenAI (Already configured)
- ✅ You already have: `OPENAI_API_KEY`

#### 🟢 Groq (Fast & Free Tier)
1. Visit: https://console.groq.com
2. Sign up (free)
3. Go to: https://console.groq.com/keys
4. Create new API key
5. Copy and add to `.env`: `GROQ_API_KEY=gsk_...`

**Groq Features:**
- ⚡ Super fast inference (< 2 seconds)
- 🆓 Generous free tier
- 🦙 Llama 3.1 70B Versatile model
- 📊 14,500 tokens per minute (free tier)

#### 🟠 Hugging Face (Open Source)
1. Visit: https://huggingface.co
2. Sign up (free)
3. Go to: https://huggingface.co/settings/tokens
4. Create new token (with "Read" access)
5. Copy and add to `.env`: `HUGGINGFACE_API_KEY=hf_...`

**Hugging Face Features:**
- 🆓 Free Inference API
- 🤗 Open source models
- 🚀 Mixtral 8x7B model
- 🌐 Community-driven

### Step 3: Update `.env` File

Your `.env` is already updated with:
```bash
# OpenAI (Primary)
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-4-turbo-preview

# Groq (Fallback #1)
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-70b-versatile

# Hugging Face (Fallback #2)
HUGGINGFACE_API_KEY=your_huggingface_api_key_here
HUGGINGFACE_MODEL=mistralai/Mixtral-8x7B-Instruct-v0.1

# Fallback Configuration
ENABLE_FALLBACK=true
PRIMARY_PROVIDER=openai
```

**Replace the placeholder keys with your actual API keys!**

---

## ⚙️ Configuration Options

### Fallback Modes

#### 1. **Automatic Fallback** (Recommended)
```bash
ENABLE_FALLBACK=true
PRIMARY_PROVIDER=openai
```
- Tries OpenAI → Groq → Hugging Face
- Best reliability
- Handles rate limits automatically

#### 2. **Single Provider** (No Fallback)
```bash
ENABLE_FALLBACK=false
PRIMARY_PROVIDER=openai  # or groq or huggingface
```
- Uses only one provider
- Fails if that provider is unavailable

#### 3. **Cost-Optimized** (Start with Groq)
```bash
ENABLE_FALLBACK=true
PRIMARY_PROVIDER=groq
```
- Tries Groq first (free/cheap)
- Falls back to OpenAI for complex cases

---

## 🔍 How Fallback Works

### Example Flow:

```
User Request → "Generate test for google.com"
    ↓
🤖 Try OpenAI GPT-4
    ├─ ✅ Success → Return test case
    ├─ ❌ API Error (500)
    ├─ ❌ Rate Limit (429)
    └─ ❌ Invalid Key (401)
        ↓
⚠️ Fallback to Groq Llama 70B
    ├─ ✅ Success → Return test case
    ├─ ❌ API Error
    └─ ❌ Rate Limit
        ↓
⚠️ Fallback to Hugging Face Mixtral
    ├─ ✅ Success → Return test case
    └─ ❌ All Failed → Return error message
```

### Logging Output:
```
INFO - ✅ OpenAI client initialized
INFO - ✅ Groq client initialized
INFO - ✅ Hugging Face client initialized
INFO - 🔄 Multi-model fallback enabled
INFO - 🤖 Trying OpenAI GPT-4...
ERROR - ❌ OpenAI failed: Rate limit exceeded
WARNING - ⚠️ OpenAI failed, falling back to Groq...
INFO - 🚀 Trying Groq Llama 70B Versatile...
INFO - ✅ Groq generation successful
```

---

## 🧪 Testing Multi-Model Setup

### 1. Test with All Providers Available
```bash
# Start the server
./start.sh

# In another terminal, test the endpoint
curl -X POST http://localhost:5000/api/generate-tests \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.google.com",
    "context": {"browser": "chrome"}
  }'
```

**Expected:** OpenAI should handle the request

### 2. Test Fallback (Simulate OpenAI Failure)
Temporarily set invalid OpenAI key:
```bash
# In .env
OPENAI_API_KEY=invalid_key_for_testing
```

Restart and test again - Groq should take over!

### 3. Check Logs
```bash
tail -f logs/ai-engine.log  # If file logging enabled
# OR watch terminal output
```

---

## 💰 Cost Comparison

| Provider | Model | Cost per 1M Tokens | Speed | Quality |
|----------|-------|-------------------|-------|---------|
| **OpenAI** | GPT-4 Turbo | $10 (input) | Medium | ⭐⭐⭐⭐⭐ |
| **Groq** | Llama 3.1 70B | Free tier: 14.5K/min | ⚡ Fast | ⭐⭐⭐⭐ |
| **Hugging Face** | Mixtral 8x7B | Free tier available | Medium | ⭐⭐⭐⭐ |

### Estimated Monthly Costs (100 requests/day):

**Scenario 1: OpenAI Only**
- 100 requests × 30 days = 3,000 requests
- ~$30-90/month

**Scenario 2: Multi-Model with Fallback**
- 80% OpenAI (2,400 requests) = $24-72
- 15% Groq (450 requests) = $0 (free tier)
- 5% Hugging Face (150 requests) = $0 (free tier)
- **Total: $24-72/month** + better reliability

**Scenario 3: Groq Primary (Cost-Optimized)**
- 95% Groq (2,850 requests) = $0
- 5% OpenAI fallback (150 requests) = $1.50-4.50
- **Total: ~$2-5/month**

---

## 🎯 Model Selection Guide

### When to use OpenAI GPT-4:
✅ Complex websites with heavy JavaScript
✅ Best quality test cases needed
✅ Budget is not a constraint
✅ Production-critical test generation

### When to use Groq Llama 70B:
✅ Fast iteration during development
✅ Simple to moderate websites
✅ Cost optimization needed
✅ Need quick responses (< 2s)

### When to use Hugging Face:
✅ Open source preference
✅ Privacy concerns (can self-host)
✅ Moderate complexity websites
✅ Budget constraints

---

## 🔧 Advanced Configuration

### Custom Model Selection
```bash
# Use GPT-3.5 for cost savings
OPENAI_MODEL=gpt-3.5-turbo

# Use different Groq model
GROQ_MODEL=mixtral-8x7b-32768  # Alternative

# Use different HF model
HUGGINGFACE_MODEL=meta-llama/Meta-Llama-3-70B-Instruct
```

### Available Groq Models:
- `llama-3.1-70b-versatile` (Best balance)
- `llama-3.1-8b-instant` (Fastest)
- `mixtral-8x7b-32768` (Good quality)

### Available Hugging Face Models:
- `mistralai/Mixtral-8x7B-Instruct-v0.1` (Recommended)
- `meta-llama/Meta-Llama-3-70B-Instruct`
- `google/gemma-7b-it`

---

## 🐛 Troubleshooting

### Problem: "OpenAI client not available"
**Solution:** Check `OPENAI_API_KEY` in `.env`

### Problem: "Groq failed: Authentication error"
**Solution:** 
1. Get API key from https://console.groq.com/keys
2. Add to `.env`: `GROQ_API_KEY=gsk_...`
3. Restart server

### Problem: "All LLM providers failed"
**Check:**
1. All API keys are valid
2. Internet connection is working
3. No rate limits exceeded
4. Provider status pages:
   - OpenAI: https://status.openai.com
   - Groq: https://status.groq.com
   - Hugging Face: https://status.huggingface.co

### Problem: Response is slow
**Solutions:**
1. Set `PRIMARY_PROVIDER=groq` for speed
2. Use smaller models: `gpt-3.5-turbo` or `llama-3.1-8b-instant`
3. Reduce `MAX_HTML_LENGTH` in `.env`

### Problem: Rate limit errors
**Solution:** Multi-model fallback automatically handles this!
- OpenAI rate limit → Groq takes over
- Groq rate limit → Hugging Face takes over

---

## 📊 Monitoring & Logging

### Check Which Provider Handled Request:
```bash
# Terminal output shows:
INFO - 🤖 Trying OpenAI GPT-4...
INFO - ✅ OpenAI generation successful
```

### Enable File Logging:
Edit `main.py`:
```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai-engine.log'),
        logging.StreamHandler()
    ]
)
```

---

## 🎯 Best Practices

### ✅ Do:
1. **Keep all 3 API keys configured** for maximum reliability
2. **Monitor logs** to see which provider is being used
3. **Start with Groq as primary** for cost savings
4. **Use OpenAI for production** where quality matters
5. **Test fallback** by simulating failures

### ❌ Don't:
1. **Don't commit API keys** to git
2. **Don't disable fallback** unless necessary
3. **Don't ignore rate limits** - fallback handles them
4. **Don't use same key** across multiple environments

---

## 🚀 Next Steps

### 1. Get Your API Keys (5 minutes)
- [x] OpenAI - Already have
- [ ] Groq - https://console.groq.com/keys
- [ ] Hugging Face - https://huggingface.co/settings/tokens

### 2. Update `.env` File
Replace placeholders with real keys

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Test the Setup
```bash
./start.sh
# Test with curl or Postman
```

### 5. Monitor Usage
Check which providers are handling requests in logs

---

## 📞 Support

### Documentation:
- 📖 [README.md](README.md) - Main documentation
- 📖 [QUICKSTART.md](QUICKSTART.md) - Quick setup
- 📖 [DEVELOPMENT.md](DEVELOPMENT.md) - Developer guide

### API Key Help:
- 🔵 OpenAI: https://platform.openai.com/api-keys
- 🟢 Groq: https://console.groq.com/keys
- 🟠 Hugging Face: https://huggingface.co/settings/tokens

---

## ✅ Verification Checklist

- [ ] Installed `groq` and `huggingface-hub` packages
- [ ] Got Groq API key from console.groq.com
- [ ] Got Hugging Face token from huggingface.co
- [ ] Updated `.env` with all 3 API keys
- [ ] Set `ENABLE_FALLBACK=true`
- [ ] Tested server startup (`./start.sh`)
- [ ] Verified health endpoint works
- [ ] Tested test generation endpoint
- [ ] Checked logs for provider usage
- [ ] Tested fallback by disabling OpenAI

---

**🎉 Your AI Engine now has enterprise-grade reliability with multi-model fallback!**

Estimated setup time: **10 minutes**
Cost savings: **Up to 90%** with Groq primary
Reliability: **3x better** with fallback

Start now: Update your API keys in `.env` and run `./start.sh` 🚀
