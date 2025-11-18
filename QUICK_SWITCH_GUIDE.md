# 🔄 Quick Switch Guide - Alternative LLMs

## 🆓 Free Options (No Credits Needed)

### Option 1: Google Gemini (Free Tier)

**Best for:** Production use with free tier limits

1. **Get API key:**
   - Visit: https://aistudio.google.com/app/apikey
   - Create a new API key

2. **Install Python package:**
   ```bash
   pip install langchain-google-genai
   ```

3. **Update `.env`:**
   ```env
   LLM_PROVIDER=google
   GOOGLE_API_KEY=your-key-here
   LLM_MODEL=gemini-pro
   
   # Still need embeddings (minimal OpenAI usage)
   EMBEDDING_PROVIDER=openai
   OPENAI_API_KEY=sk-...  # Just for embeddings
   ```

4. **Run:**
   ```bash
   python scripts/setup_knowledge_base.py
   python main.py
   ```

---

## 💰 Paid but Cheaper Options

### Option 2: Anthropic Claude

1. **Get API key:** https://console.anthropic.com/
2. **Install:** `pip install langchain-anthropic`
3. **Update `.env`:**
   ```env
   LLM_PROVIDER=anthropic
   ANTHROPIC_API_KEY=your-key-here
   LLM_MODEL=claude-3-haiku-20240307
   ```

---

## 📋 Complete `.env` Examples

### For Production (Google Gemini - Free Tier):
```env
LLM_PROVIDER=google
GOOGLE_API_KEY=your-google-api-key
LLM_MODEL=gemini-pro

EMBEDDING_PROVIDER=openai
OPENAI_API_KEY=sk-...  # Minimal usage for embeddings only
EMBEDDING_MODEL=text-embedding-3-small
```

### For Production (OpenAI - When you have credits):
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini

EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
```

---

## 🚀 Quick Test

After switching providers, test it:

```bash
python -c "from src.llm import create_llm; llm = create_llm(); print('LLM Provider:', llm.__class__.__name__)"
```

---

## ⚠️ Important Notes

1. **Embeddings:** Even with free LLMs, you might need embeddings. Options:
   - Use Google Gemini for embeddings (same API key)
   - Use minimal OpenAI credits just for embeddings
   - Use Hugging Face embeddings (free)

2. **Model Quality:** 
   - Google Gemini free tier is excellent quality
   - OpenAI provides best quality (when you have credits)
   - Anthropic Claude offers excellent quality for medical use cases

3. **Performance:**
   - Google Gemini: Fast, good quality
   - OpenAI: Fastest, best quality (when you have credits)
   - Anthropic Claude: Excellent quality, competitive pricing

---

## 🆘 Troubleshooting

**"Module not found" error:**
- Install the provider package: `pip install langchain-google-genai` (or appropriate package)

**Google API quota exceeded:**
- Free tier: 15 requests/minute, 1500/day
- Wait or upgrade to paid tier

**OpenAI API issues:**
- Verify API key is correct
- Check account billing and quota limits

---

**See `LLM_ALTERNATIVES.md` for more detailed information!**

