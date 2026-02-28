# AI Model Configuration

The Resume Improver supports multiple AI providers for better quality suggestions.

## Supported AI Providers

### 1. FLAN-T5 (Default - Free)
- **Model:** google/flan-t5-base
- **Cost:** Free (runs locally)
- **Quality:** Good
- **Speed:** Moderate (first load is slow)
- **Setup:** No configuration needed

### 2. OpenAI GPT (Recommended)
- **Model:** gpt-4o-mini
- **Cost:** ~$0.15 per 1M input tokens
- **Quality:** Excellent
- **Speed:** Fast
- **Setup:**
  ```bash
  export OPENAI_API_KEY="sk-..."
  export AI_PROVIDER="openai"
  ```

### 3. AWS Bedrock Claude
- **Model:** Claude 3 Haiku
- **Cost:** ~$0.25 per 1M input tokens
- **Quality:** Excellent
- **Speed:** Fast
- **Setup:**
  ```bash
  export AI_PROVIDER="claude"
  export AWS_REGION="us-east-1"
  # Configure AWS credentials via ~/.aws/credentials or environment
  ```

## Configuration

### Using Environment Variables

Create a `.env` file:
```bash
cp .env.example .env
```

Edit `.env`:
```bash
# Choose provider
AI_PROVIDER=openai  # or flan-t5, claude

# OpenAI (if using)
OPENAI_API_KEY=sk-your-key-here

# AWS (if using Claude)
AWS_REGION=us-east-1
```

### Install Dependencies

```bash
# For OpenAI
pip install openai

# For AWS Bedrock
pip install boto3
```

Or install all:
```bash
pip install -r requirements.txt
```

## Usage

The API automatically uses the configured provider. No code changes needed!

```bash
# Start with default (FLAN-T5)
uvicorn main:app --reload

# Start with OpenAI
AI_PROVIDER=openai OPENAI_API_KEY=sk-... uvicorn main:app --reload

# Start with Claude
AI_PROVIDER=claude uvicorn main:app --reload
```

## Comparison

| Feature | FLAN-T5 | OpenAI GPT | Claude |
|---------|---------|------------|--------|
| Cost | Free | $0.15/1M | $0.25/1M |
| Quality | Good | Excellent | Excellent |
| Speed | Moderate | Fast | Fast |
| Setup | None | API Key | AWS Config |
| Privacy | Local | Cloud | Cloud |

## Recommendations

- **Development/Testing:** Use FLAN-T5 (free)
- **Production:** Use OpenAI GPT-4o-mini (best value)
- **AWS Users:** Use Claude (integrated with AWS)
