# 🤖 LLM Alternatives Guide

When you run out of OpenAI credits, here are several alternatives you can use:

## 🆓 Free Options

### 1. **Google Gemini (Free Tier)**
Google's free tier with generous limits!

**Pros:**
- ✅ Free tier: 15 requests/minute, 1500 requests/day
- ✅ Good quality models
- ✅ Easy to set up

**Cons:**
- ❌ Rate limits on free tier
- ❌ Requires Google account

**Setup:**
1. Get API key: https://aistudio.google.com/app/apikey
2. Add to `.env`: `GOOGLE_API_KEY=your-key-here`

---

### 2. **Hugging Face Inference API (Free Tier)**
Access to many open-source models!

**Pros:**
- ✅ Free tier available
- ✅ Many model options
- ✅ Open-source models

**Cons:**
- ❌ Rate limits
- ❌ Some models may be slower

**Setup:**
1. Get token: https://huggingface.co/settings/tokens
2. Add to `.env`: `HUGGINGFACE_API_KEY=your-token-here`

---

## 💰 Paid but Cheaper Options

### 3. **Anthropic Claude**
High-quality alternative to GPT-4

**Pros:**
- ✅ Excellent quality
- ✅ Good for medical/healthcare use cases
- ✅ Competitive pricing

**Cons:**
- ❌ Requires payment method
- ❌ More expensive than free options

**Setup:**
1. Get API key: https://console.anthropic.com/
2. Add to `.env`: `ANTHROPIC_API_KEY=your-key-here`

---

### 4. **Google Gemini Pro (Paid)**
More powerful than free tier

**Pros:**
- ✅ Higher rate limits
- ✅ Better performance
- ✅ Competitive pricing

**Cons:**
- ❌ Requires billing

---

## 🔧 How to Switch

### Option 1: Using Configuration (Recommended)

The project now supports multiple LLM providers. Just update your `.env` file:

```env
# For Google Gemini (free tier)
LLM_PROVIDER=google
GOOGLE_API_KEY=your-key-here
LLM_MODEL=gemini-pro

# For Hugging Face
LLM_PROVIDER=huggingface
HUGGINGFACE_API_KEY=your-token-here
LLM_MODEL=meta-llama/Llama-2-7b-chat-hf

# For Anthropic Claude
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-key-here
LLM_MODEL=claude-3-haiku-20240307

# Default: OpenAI (if you have credits)
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key-here
LLM_MODEL=gpt-4o-mini
```

### Option 2: Manual Code Changes

See `src/llm/llm_factory.py` for how to create LLM instances for different providers.

---

## 📊 Comparison Table

| Provider | Cost | Quality | Speed | Setup Difficulty |
|----------|------|---------|-------|------------------|
| **Gemini Free** | 🆓 Free | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Easy |
| **Hugging Face** | 🆓 Free | ⭐⭐⭐ | ⭐⭐⭐ | Easy |
| **OpenAI** | 💰 Paid | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Easy |
| **Claude** | 💰 Paid | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Easy |

---

## 🚀 Quick Start with Google Gemini (Free Tier)

1. **Get API key:**
   - Visit: https://aistudio.google.com/app/apikey
   - Create a new API key

2. **Update `.env`:**
   ```env
   LLM_PROVIDER=google
   GOOGLE_API_KEY=your-key-here
   LLM_MODEL=gemini-pro
   ```

3. **Install dependencies:**
   ```bash
   pip install langchain-google-genai
   ```

4. **Run the project:**
   ```bash
   python main.py
   ```

---

## ⚠️ Important Notes

### Embeddings Still Need OpenAI (or Alternative)

The vector database (RAG) uses embeddings. You have options:

1. **Use OpenAI embeddings** (if you have some credits left)
2. **Use free alternatives:**
   - Google Gemini embeddings (same API key as LLM)
   - Hugging Face embeddings (free tier)
   - Sentence transformers (completely free, local)

### Cost Optimization Tips

1. **Use smaller models** for simple tasks
2. **Cache responses** when possible
3. **Use Google Gemini free tier** for development
4. **Switch to paid only** for production

---

## 🔄 Switching Between Providers

The project uses a factory pattern, so switching is easy:

1. Update `.env` with new provider settings
2. Restart the application
3. That's it! No code changes needed.

---

## 📝 Example `.env` Configurations

### For Development (Free):
```env
LLM_PROVIDER=google
GOOGLE_API_KEY=your-key-here
LLM_MODEL=gemini-pro

# Use Google embeddings too (same API key)
EMBEDDING_PROVIDER=google
EMBEDDING_MODEL=models/text-embedding-004
```

### For Production (Paid):
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini

EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
```

### For Free Tier (Google - Complete Free):
```env
LLM_PROVIDER=google
GOOGLE_API_KEY=your-key-here
LLM_MODEL=gemini-pro

EMBEDDING_PROVIDER=google  # Use same API key
EMBEDDING_MODEL=models/text-embedding-004
```

---

## 🆘 Troubleshooting

### Google Gemini Issues
- **Quota exceeded:** Wait or upgrade to paid tier
- **API key invalid:** Regenerate at https://aistudio.google.com/app/apikey

### General Issues
- Check that the provider package is installed
- Verify API keys are correct in `.env`
- Check rate limits for free tiers

---

**Need help?** Check the implementation in `src/llm/llm_factory.py` for examples of how different providers are configured.

