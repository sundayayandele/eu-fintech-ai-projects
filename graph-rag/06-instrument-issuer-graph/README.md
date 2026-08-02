# 📈 MiFID II Instrument & Issuer Knowledge Graph

**Regulation:** MiFID II · MAR (Market Abuse Regulation) · SFDR Article 6/8/9 · ISIN/LEI  
**Paradigm:** 🕸️ Graph RAG (Knowledge Graph + LLM)  
**Engines:** OpenAI GPT-4o · Anthropic Claude · Ollama (local/free)

---

## What This Project Does

Maps financial instruments to their issuers, trading venues, rating agencies, and holding funds. Enables queries like 'Show all bonds we hold that are issued by sub-investment-grade EU banks and traded on Euronext.'

### Why Graph RAG (Not Standard RAG)?

A bond (ISIN) connects to: issuer (LEI), trading venue (MIC), rating agency, clearing house, and holding funds. Graph traversal answers complex cross-entity MiFID II queries instantly.

---

## Step-by-Step Guide

### Prerequisites
- Python 3.10+
- An API key: [OpenAI](https://platform.openai.com/api-keys) or [Anthropic](https://console.anthropic.com) — OR free local [Ollama](https://ollama.ai)

### Step-by-Step Setup

**Step 1: Install**
```bash
pip install -r requirements.txt
```

**Step 2: Analyse an instrument**
```bash
python main.py --instrument 'BNP Paribas 5Y Bond'
```

**Step 3: Screen for credit quality**
```bash
python main.py --query 'Show sub-investment-grade issuers'
```

**Step 4: Interactive session**
```bash
python main.py --interactive
```


---

## Commands

```bash
python main.py --instrument "BNP Paribas 5Y Bond"  # Full MiFID II profile: issuer, venue, rating, SFDR classification
python main.py --query "Which instruments are rated below BBB?"  # Credit quality screening
python main.py --interactive  # Instrument explorer
```

---

## Sample Queries

- Which instruments in our portfolio are issued by sub-investment-grade entities?
- What is the MiFID II product governance classification for each instrument?
- Which funds hold instruments from the same issuer (concentration)?
- Which instruments are cleared through CCP (EMIR obligation)?

---

## Knowledge Graph Data Format

Each project automatically builds a sample graph on first run.  
To use your own data, create a JSON file in `data/sample_data/`:

```json
{
  "entities": [
    {
      "name": "BNP Paribas 5Y Bond",
      "type": "Instrument",
      "isin": "FR0014001X45",
      "maturity": "2029",
      "coupon_pct": 3.75
    },
    {
      "name": "BNP Paribas",
      "type": "Issuer",
      "country": "FR",
      "rating_sp": "A+",
      "lei": "R0MUWSFPU8MPRO8K5P83"
    },
    {
      "name": "Euronext Paris",
      "type": "Market",
      "mic": "XPAR"
    }
  ],
  "relationships": [
    {
      "source": "BNP Paribas 5Y Bond",
      "target": "BNP Paribas",
      "type": "ISSUED_BY"
    },
    {
      "source": "BNP Paribas 5Y Bond",
      "target": "Euronext Paris",
      "type": "TRADED_ON"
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
