# 🚀 Multi-Model Quick Reference

## 🔑 API Keys Needed

| Provider | Get Key From | Free Tier |
|----------|--------------|-----------|
| **OpenAI** | https://platform.openai.com/api-keys | $5 credit |
| **Groq** | https://console.groq.com/keys | ✅ Yes (14.5K tokens/min) |
| **Hugging Face** | https://huggingface.co/settings/tokens | ✅ Yes |

## ⚙️ Quick Setup

```bash
# 1. Install dependencies
pip install groq huggingface-hub

# 2. Add to .env
GROQ_API_KEY=gsk_your_key_here
HUGGINGFACE_API_KEY=hf_your_token_here

# 3. Restart server
./start.sh
```

## 📊 Fallback Flow

```
Request → OpenAI GPT-4
           ↓ (if fails)
         Groq Llama 70B
           ↓ (if fails)
         Hugging Face Mixtral
```

## 🎯 Configuration Presets

### Cost-Optimized (Recommended for Development)
```bash
ENABLE_FALLBACK=true
PRIMARY_PROVIDER=groq
```

### Quality-First (Production)
```bash
ENABLE_FALLBACK=true
PRIMARY_PROVIDER=openai
```

### Single Provider (No Fallback)
```bash
ENABLE_FALLBACK=false
PRIMARY_PROVIDER=openai
```

## 💰 Cost Comparison

| Setup | Monthly Cost (100 req/day) | Reliability |
|-------|---------------------------|-------------|
| OpenAI only | $30-90 | ⭐⭐⭐ |
| Multi-model | $24-72 | ⭐⭐⭐⭐⭐ |
| Groq primary | $2-5 | ⭐⭐⭐⭐ |

## 📝 Log Messages

| Message | Meaning |
|---------|---------|
| `✅ OpenAI client initialized` | OpenAI ready |
| `✅ Groq client initialized` | Groq ready |
| `✅ Hugging Face client initialized` | HF ready |
| `🤖 Trying OpenAI GPT-4...` | Attempting OpenAI |
| `✅ OpenAI generation successful` | OpenAI worked! |
| `❌ OpenAI failed: Rate limit exceeded` | OpenAI hit limit |
| `⚠️ OpenAI failed, falling back to Groq...` | Switching to Groq |
| `🚀 Trying Groq Llama 70B Versatile...` | Attempting Groq |
| `✅ Groq generation successful` | Groq worked! |
| `❌ All LLM providers failed` | Everything failed |

## 🧪 Quick Test

```bash
# Test endpoint
curl -X POST http://localhost:5000/api/generate-tests \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.google.com",
    "context": {"browser": "chrome"}
  }'

# Watch logs to see which provider handles it
```

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| "OpenAI client not available" | Add `OPENAI_API_KEY` to `.env` |
| "Groq failed: Authentication error" | Get key from console.groq.com |
| "All providers failed" | Check all API keys are valid |
| Slow response | Set `PRIMARY_PROVIDER=groq` |
| Rate limit errors | Fallback handles automatically! |

## 📚 Full Documentation

- [MULTI_MODEL_SETUP.md](MULTI_MODEL_SETUP.md) - Complete setup guide
- [README.md](README.md) - Main documentation
- [DEVELOPMENT.md](DEVELOPMENT.md) - Developer guide

## ✅ Checklist

- [ ] Got Groq API key
- [ ] Got Hugging Face token  
- [ ] Updated `.env` file
- [ ] Installed dependencies: `pip install groq huggingface-hub`
- [ ] Restarted server: `./start.sh`
- [ ] Tested endpoint
- [ ] Checked logs

---

**Setup time: 5 minutes** | **Cost savings: Up to 90%** | **Reliability: 3x better**
