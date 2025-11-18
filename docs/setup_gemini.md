# 🚀 Quick Setup: Google Gemini (Free Tier)

## Step 1: Get Google Gemini API Key

1. **Visit:** https://aistudio.google.com/app/apikey
2. **Sign in** with your Google account
3. **Click "Create API Key"**
4. **Copy the API key** (starts with `AIza...`)

## Step 2: Install Required Package

```bash
pip install langchain-google-genai
```

## Step 3: Update Your .env File

Add these lines to your `.env` file:

```env
# Google Gemini API Key (get from https://aistudio.google.com/app/apikey)
GOOGLE_API_KEY=AIza-your-api-key-here

# Use Google Gemini for LLM
LLM_PROVIDER=google
LLM_MODEL=gemini-pro

# Use Google Gemini for embeddings too (same API key, completely free!)
EMBEDDING_PROVIDER=google
EMBEDDING_MODEL=models/text-embedding-004
```

**OR** if you want to use OpenAI for embeddings (optional):

```env
# Google Gemini for LLM
GOOGLE_API_KEY=AIza-your-api-key-here
LLM_PROVIDER=google
LLM_MODEL=gemini-pro

# Use OpenAI for embeddings (requires OpenAI API key)
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
OPENAI_API_KEY=sk-...
```

## Step 4: Run Setup

```bash
python scripts/setup_knowledge_base.py
```

## Free Tier Limits

- **15 requests per minute**
- **1,500 requests per day**
- Perfect for development and testing!

## Benefits of Gemini

✅ **No installation needed** - Just API key  
✅ **Fast and reliable** - Google's infrastructure  
✅ **Good quality** - Comparable to GPT-4  
✅ **Free tier** - Generous limits  
✅ **Easy setup** - Just add API key  

