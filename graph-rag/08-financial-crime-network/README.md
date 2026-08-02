# 🚨 Financial Crime Transaction Network

**Regulation:** AMLD6 · FATF 40 Recommendations · AMLA Regulation · Wolfsberg Principles  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Detects money laundering patterns (smurfing, layering, circular flows, trade-based laundering) as structural graph patterns in transaction networks. Powers SAR (Suspicious Activity Report) generation with full evidence chains.

### Why Graph RAG (Not Standard RAG)?

A single transaction of €9,800 looks normal. Graph RAG sees it as part of a pattern: 10 such deposits (smurfing) → transfer to Malta account → transferred to BVI → returned in cleaned form (layering/integration). The AML ring is only visible as a GRAPH pattern.

---

## Step-by-Step Guide

### Prerequisites
- Python 3.10+
- An API key: [OpenAI](https://platform.openai.com/api-keys) or [Anthropic](https://console.anthropic.com) — OR free local [Ollama](https://ollama.ai)

### Step-by-Step Setup

**Step 1: Install — use Ollama for real transaction data (GDPR)**
```bash
pip install -r requirements.txt && ollama pull mistral
```

**Step 2: Run investigation**
```bash
python main.py --investigate 'Account DE-7890' --llm ollama
```

**Step 3: Detect smurfing patterns**
```bash
python main.py --pattern smurfing
```

**Step 4: Detect layering**
```bash
python main.py --pattern layering
```

**Step 5: Interactive investigation**
```bash
python main.py --interactive
```

**Step 6: Add real transaction data**
```bash
Edit data/sample_data/ (use anonymised data only!)
```


---

## Commands

```bash
python main.py --investigate "Account DE-7890"  # Full money laundering investigation narrative
python main.py --pattern smurfing  # Detect structured transaction patterns below thresholds
python main.py --pattern layering  # Detect circular fund flows across jurisdictions
python main.py --interactive  # Live AML investigation session
```

---

## Sample Queries

- Which accounts show structuring patterns (transactions just below €10,000)?
- Are there circular fund flows between any accounts (layering indicator)?
- Which accounts should have SARs filed immediately?
- Map the complete fund flow from source to integration for Account DE-7890.

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "Account DE-7890",
      "type": "Account",
      "holder": "RestaurantCo GmbH",
      "flagged": true
    },
    {
      "name": "Account MT-2345",
      "type": "Account",
      "bank": "Malta Bank",
      "high_risk": true
    },
    {
      "name": "Account BVI-5678",
      "type": "Account",
      "jurisdiction": "BVI",
      "high_risk": true
    }
  ],
  "relationships": [
    {
      "source": "Account DE-7890",
      "target": "Account MT-2345",
      "type": "SENT_FUNDS",
      "amount_eur": 9800,
      "just_below_threshold": true
    },
    {
      "source": "Account MT-2345",
      "target": "Account BVI-5678",
      "type": "SENT_FUNDS",
      "amount_eur": 19000,
      "layering": true
    },
    {
      "source": "Account BVI-5678",
      "target": "Account MT-2345",
      "type": "SENT_FUNDS",
      "amount_eur": 5000,
      "circular_flow": true
    }
  ]
}
```

### Node Attributes That Trigger Risk Flags (auto-detected)
| Attribute | Meaning |
|-----------|---------|
| `"sanctioned": true` | Entity is on EU/OFAC sanctions list |
| `"pep": true` | Politically Exposed Person |
| `"high_risk": true` | High-risk jurisdiction or sector |
| `"flagged": true` | Under active compliance investigation |

---

## Using with Different LLM Providers

```bash
# OpenAI GPT-4o (cloud, best quality)
python main.py --llm openai --model gpt-4o

# Anthropic Claude (cloud, excellent for analysis)
python main.py --llm anthropic --model claude-sonnet-4-20250514

# Ollama Mistral (local, free, GDPR-safe — recommended for sensitive data)
ollama pull mistral
python main.py --llm ollama --model mistral

# Ollama Llama3.1 (local, better quality, needs 16GB RAM)
ollama pull llama3.1
python main.py --llm ollama --model llama3.1
```

> **GDPR Note:** For any data containing personal information, customer data, or commercially sensitive financial data, always use Ollama (self-hosted). Data never leaves your servers.

---

## GitHub Actions

This project includes a ready-to-use GitHub Actions workflow.  
See `.github/workflows/graph-rag-XX-*.yml`.

**To run in GitHub Actions:**
1. Fork the repository
2. Add `OPENAI_API_KEY` to Settings → Secrets → Actions
3. Go to Actions tab → Select this workflow → Run workflow → Enter your query

---

## Troubleshooting

| Error | Solution |
|-------|---------|
| `Entity 'X' not found` | Names are case-insensitive. Try a shorter partial name. |
| `Import networkx failed` | Run: `pip install networkx` |
| `OpenAI API error` | Check `OPENAI_API_KEY` is set correctly |
| `Ollama connection refused` | Run: `ollama serve` in a separate terminal |
| Graph is empty | Check your JSON follows the entities/relationships format above |
