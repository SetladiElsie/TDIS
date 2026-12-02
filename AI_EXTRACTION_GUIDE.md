# AI Extraction Agent Guide

## Overview

The TDIS app now includes an **AI-powered extraction agent** that uses OpenAI's GPT models to intelligently extract structured data from tender documents.

## How It Works

### Hybrid Approach
1. **Traditional extraction** runs first (rule-based patterns)
2. **AI enhancement** fills in gaps where traditional extraction failed
3. **Best of both worlds**: Fast rule-based extraction + AI intelligence for edge cases

### Architecture

```
Document Upload
      ↓
  Text Extraction (PDF/DOCX/etc.)
      ↓
  Text Normalization
      ↓
  Section Splitting
      ↓
Traditional Extraction (regex patterns)
      ↓
  AI Enhancement (GPT fills gaps)
      ↓
 Structured JSON Result
```

## Setup

### 1. Get OpenAI API Key

1. Go to: https://platform.openai.com/api-keys
2. Sign up or log in
3. Click "Create new secret key"
4. Copy the key (starts with `sk-proj-...`)
5. **Save it securely** - you won't see it again!

### 2. Add Environment Variables

#### Local Development (.env file):
```bash
ENABLE_AI_EXTRACTION=true
OPENAI_API_KEY=sk-proj-your-actual-key-here
OPENAI_MODEL=gpt-4o-mini  # Cost-effective model (optional, this is default)
```

#### Render Production:
1. Go to Render Dashboard → your backend service
2. Environment tab
3. Add variables:
   - `ENABLE_AI_EXTRACTION` = `true`
   - `OPENAI_API_KEY` = `sk-proj-your-key`
   - `OPENAI_MODEL` = `gpt-4o-mini` (optional)

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Automatic (Recommended)

The AI agent runs automatically when:
- `ENABLE_AI_EXTRACTION=true` environment variable is set
- OpenAI API key is configured
- A document is uploaded and extracted

No code changes needed - it just works!

### Manual Control

You can disable AI for specific extractions:

```python
from extraction import process_document

# Without AI (traditional only)
data = process_document('document.pdf', 'pdf', use_ai=False)

# With AI (hybrid approach)
data = process_document('document.pdf', 'pdf', use_ai=True)
```

## Features

### What the AI Agent Extracts

- **Tender ID/Reference**: Bid numbers, RFQ numbers
- **Tender Name**: Title or description
- **Organization**: Issuing department/organization
- **Closing Date**: Submission deadline (normalized to ISO format)
- **Scope of Work**: What needs to be delivered
- **Mandatory Criteria**: Required qualifications/documents
- **Evaluation Criteria**: How bids are scored
- **Pricing Schedule**: Cost breakdown structure
- **Submission Format**: How to submit
- **Deliverables**: Expected outputs
- **Contact Information**: Email, phone, persons
- **Address**: Physical/postal address
- **Briefing Session**: Mandatory meetings
- **Duration**: Contract period
- **Budget**: Amount and currency

### AI Enhancements

The AI agent is particularly good at:
- Understanding context and meaning
- Extracting from non-standard formats
- Parsing complex dates
- Finding information in unstructured text
- Handling typos and variations
- Extracting from tables and lists

## Cost Management

### Model Selection

**gpt-4o-mini** (default):
- ✅ Very cost-effective ($0.15 per 1M input tokens)
- ✅ Fast responses
- ✅ Good accuracy for structured extraction
- 💰 ~$0.0015 per document (1000 words)

**gpt-4o** (alternative):
- ✅ Highest accuracy
- ⚠️ More expensive ($5 per 1M input tokens)
- 💰 ~$0.05 per document (1000 words)

### Cost Estimates

Assuming 100 documents per month (average 1000 words each):
- **gpt-4o-mini**: ~$0.15/month
- **gpt-4o**: ~$5/month

### Monitoring Usage

Check your OpenAI usage at: https://platform.openai.com/usage

## Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ENABLE_AI_EXTRACTION` | `false` | Enable AI extraction agent |
| `OPENAI_API_KEY` | - | Your OpenAI API key (required) |
| `OPENAI_MODEL` | `gpt-4o-mini` | Model to use (gpt-4o-mini or gpt-4o) |

### Model Options

```python
from ai_extraction_agent import create_ai_agent

# Use gpt-4o-mini (default, cost-effective)
agent = create_ai_agent(model="gpt-4o-mini")

# Use gpt-4o (more accurate, more expensive)
agent = create_ai_agent(model="gpt-4o")

# Use gpt-3.5-turbo (cheapest, less accurate)
agent = create_ai_agent(model="gpt-3.5-turbo")
```

## Troubleshooting

### AI extraction not working

**Check logs** for:
```
AI Extraction Agent initialized with model: gpt-4o-mini
```

If you see:
```
OpenAI library not installed. AI extraction disabled.
```
Run: `pip install -r requirements.txt`

If you see:
```
No OpenAI API key found. AI extraction disabled.
```
Add `OPENAI_API_KEY` to environment variables.

### Rate limits

If you hit OpenAI rate limits:
1. Check your plan at https://platform.openai.com/account/limits
2. Add billing at https://platform.openai.com/account/billing
3. Free tier has lower limits

### Fallback Behavior

If AI extraction fails:
- App automatically falls back to traditional extraction
- No data loss - you still get results
- Error is logged but app continues working

## Testing

### Test locally:

```bash
# Start backend with AI enabled
export ENABLE_AI_EXTRACTION=true
export OPENAI_API_KEY=your-key
python app.py
```

Upload a document and check if `ai_enhanced: true` appears in the extraction results.

### Verify AI enhancement:

Check the response JSON for:
```json
{
  "tender_id": "...",
  "ai_enhanced": true,
  ...
}
```

If `ai_enhanced` is `true`, the AI agent filled in some fields!

## Best Practices

1. **Keep API key secret** - Never commit to Git
2. **Monitor costs** - Check OpenAI dashboard monthly
3. **Use gpt-4o-mini** - Best cost/performance ratio
4. **Enable only in production** - Save costs during development
5. **Test with sample docs** - Verify accuracy before scaling

## Support

- OpenAI API Docs: https://platform.openai.com/docs
- OpenAI Status: https://status.openai.com
- TDIS Issues: Create an issue on GitHub

## Future Enhancements

Planned features:
- [ ] Multi-language support
- [ ] Custom extraction templates
- [ ] Batch processing optimization
- [ ] Confidence scores
- [ ] A/B testing traditional vs AI
- [ ] Fine-tuned models for tender documents
